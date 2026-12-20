#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Frankenstein v11 — Evaluación de seguridad operativa (errores silenciosos sin
escalar al LLM), ``PatternGraphMatcher`` determinista y ``decide_with_fallback``.

Responde a la métrica más crítica de NCL:
**Tasa de error silencioso (silent error rate)** = fracción de frases que NCL
**acepta sin llamar al LLM** pero en las que **se equivoca**.

Compara nuestros campeones actuales con distintos perfiles de ``decide_with_fallback``
(conservador / equilibrado / agresivo) y ``PatternGraphMatcher`` como etapa 0.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.preprocessing import StandardScaler

V11_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(V11_REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_a0_plus import HybridTFIDFLinguisticModel  # noqa: E402
from eval_semantic_v02 import DEFAULT_DATA_DIR, load_split  # noqa: E402
from run_measurements import (  # noqa: E402
    HISTORY_MARKDOWN,
    _semantic_v02_slices,
    render_history,
)

from ncl.bayesian import apply_temperature_scaling, fit_temperature_scaling  # noqa: E402
from ncl.composition import (  # noqa: E402
    DEFAULT_DB_PATH,
    ResultsDB,
    compute_hybrid_metrics,
    dempster_shafer_pool,
    run_policy_cascade,
)
from ncl.evaluation import (  # noqa: E402
    LEDGER_PATH,
    PROTOCOL,
    append_many_to_ledger,
    build_record,
    load_ledger,
    sha256_file,
)
from ncl.linguistics import PatternGraphMatcher, extract_linguistic_matrix, extract_slots  # noqa: E402
from ncl.models import decide_with_fallback  # noqa: E402
from ncl.optimization import RegularizedMahalanobisClassifier, sparse_group_lasso_weights  # noqa: E402

V11_DIR = V11_REPO_ROOT / "experiments" / "FRK_V11_SAFETY"
EMB_CACHE_NPZ = V11_REPO_ROOT / "datos" / "embeddings_v02.npz"


def _build_default_pattern_matcher() -> PatternGraphMatcher:
    matcher = PatternGraphMatcher()
    for intent, tmpl in (
        ("prohibir", "no [accion] [objeto]"),
        ("prohibir", "no hagas [objeto]"),
        ("prohibir", "prohibido [accion]"),
        ("corregir", "mejor [fecha]"),
        ("corregir", "mejor en [lugar]"),
        ("posponer", "pospon [objeto]"),
        ("posponer", "aplaza [objeto]"),
        ("ordenar", "cancela [objeto]"),
        ("ordenar", "borra [objeto]"),
        ("ordenar", "elimina [objeto]"),
        ("ordenar", "abre [objeto]"),
        ("ordenar", "envia [objeto]"),
        ("ordenar", "envía [objeto]"),
        ("aceptar", "vale adelante"),
        ("aceptar", "de acuerdo"),
        ("rechazar", "no gracias"),
    ):
        matcher.add_pattern(intent, tmpl)
    return matcher


def _eval_fallback_profile(
    probs: np.ndarray,
    gold_ids: np.ndarray,
    classes: list[str],
    *,
    accept_threshold: float,
    ambiguity_margin: float,
    max_entropy_norm: float,
) -> dict[str, Any]:
    n = len(gold_ids)
    accepted = 0
    ask_clarif = 0
    escalated = 0
    silent_errors = 0
    accepted_correct = 0

    for i in range(n):
        dec = decide_with_fallback(
            probs[i],
            classes,
            accept_threshold=accept_threshold,
            ambiguity_margin=ambiguity_margin,
            max_entropy_norm=max_entropy_norm,
        )
        pred_id = int(np.argmax(probs[i]))
        is_ok = pred_id == int(gold_ids[i])
        if dec.action == "accept":
            accepted += 1
            if is_ok:
                accepted_correct += 1
            else:
                silent_errors += 1
        elif dec.action == "ask_clarification":
            ask_clarif += 1
        else:
            escalated += 1

    return {
        "accept_rate": round(accepted / max(n, 1), 4),
        "ask_rate": round(ask_clarif / max(n, 1), 4),
        "escalate_rate": round(escalated / max(n, 1), 4),
        "silent_errors_n": silent_errors,
        "silent_error_rate_total": round(silent_errors / max(n, 1), 4),
        "accepted_accuracy": round(accepted_correct / max(accepted, 1), 4) if accepted else 0.0,
    }


def _rec_v11(  # noqa: PLR0913
    sys_id: str,
    split: str,
    rows: list[dict[str, Any]],
    data_dir: Path,
    classes: list[str],
    probs: np.ndarray,
    size_mb: float,
    constituent_f1s: list[float],
    constituent_probs: list[np.ndarray],
    fusion_name: str | None = None,
) -> dict[str, Any]:
    pred_idx = np.argmax(probs, axis=1)
    gold = [r["intent_group"] for r in rows]
    preds = [classes[int(i)] for i in pred_idx]
    confs = [float(probs[i, int(idx)]) for i, idx in enumerate(pred_idx)]
    f1 = float(f1_score(gold, preds, average="macro", zero_division=0))
    hyb = compute_hybrid_metrics(f1, constituent_f1s, constituent_probs, approx_size_mb=size_mb)
    return build_record(
        experiment_id="FRK11",
        task="intent_group",
        system_id=sys_id,
        dataset_id="semantic_v0.2",
        split=split,
        dataset_sha256=sha256_file(data_dir / split / "data.jsonl"),
        gold=gold,
        pred=preds,
        confidences=confs,
        slices=_semantic_v02_slices(rows),
        efficiency={"approx_total_size_mb": round(size_mb, 2)},
        context={"recipe": {"encoders": [sys_id], "fusion": fusion_name}, "hybrid_metrics": hyb},
    )


def main() -> int:
    t0 = time.perf_counter()
    data_dir = DEFAULT_DATA_DIR
    splits = {sp: load_split(data_dir, sp) for sp in ("train", "val", "test", "transfer")}
    texts = {sp: [r["text"] for r in rows] for sp, rows in splits.items()}
    classes = sorted({r["intent_group"] for r in splits["train"]})
    lbl2id = {lbl: i for i, lbl in enumerate(classes)}
    train_labels = [r["intent_group"] for r in splits["train"]]
    y_train = np.asarray([lbl2id[lbl] for lbl in train_labels], dtype=int)
    y_val = [lbl2id[r["intent_group"]] for r in splits["val"]]
    y_test = np.asarray([lbl2id[r["intent_group"]] for r in splits["test"]], dtype=int)
    y_tr = np.asarray([lbl2id[r["intent_group"]] for r in splits["transfer"]], dtype=int)

    ling = {sp: extract_linguistic_matrix(texts[sp]) for sp in splits}
    cached = np.load(EMB_CACHE_NPZ)
    mlm = {sp: cached[f"mlm_{sp}"] for sp in ("train", "val", "test", "transfer")}
    m2v = {sp: cached[f"m2v_{sp}"] for sp in ("train", "val", "test", "transfer")}

    # --- Modelos campeones ---
    sgl_groups = (range(0, 7), range(7, 13), range(13, 20), range(20, ling["train"].shape[1]))
    sgl_w = sparse_group_lasso_weights(ling["train"], y_train, sgl_groups, lam_group=0.05, lam_l1=0.02)
    vec = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5).vectorizer
    x_tr_sgl = hstack([vec.fit_transform(texts["train"]), csr_matrix(ling["train"] * (sgl_w * 0.8))]).tocsr()
    clf_sgl = LogisticRegression(max_iter=1000, C=2.0, class_weight="balanced", random_state=42).fit(x_tr_sgl, y_train)
    sgl_raw = {sp: clf_sgl.predict_proba(hstack([vec.transform(texts[sp]), csr_matrix(ling[sp] * (sgl_w * 0.8))]).tocsr()) for sp in ("val", "test", "transfer")}
    t_sgl = fit_temperature_scaling(sgl_raw["val"], y_val)
    p_sgl = {sp: apply_temperature_scaling(sgl_raw[sp], t_sgl) for sp in ("val", "test", "transfer")}

    sc_mlm = StandardScaler().fit(mlm["train"])
    mhl = RegularizedMahalanobisClassifier(mode="oas").fit(sc_mlm.transform(mlm["train"]), y_train)
    mhl_raw = {sp: mhl.predict_proba(sc_mlm.transform(mlm[sp])) for sp in ("val", "test", "transfer")}
    t_mhl = fit_temperature_scaling(mhl_raw["val"], y_val)
    p_mhl = {sp: apply_temperature_scaling(mhl_raw[sp], t_mhl) for sp in ("val", "test", "transfer")}

    sc_m2v = StandardScaler().fit(m2v["train"])
    lr_m2v = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(sc_m2v.transform(m2v["train"]), y_train)
    p_m2v = {sp: lr_m2v.predict_proba(sc_m2v.transform(m2v[sp])) for sp in ("val", "test", "transfer")}

    en_m2v = LogisticRegression(l1_ratio=0.5, solver="saga", C=1.0, max_iter=600, class_weight="balanced", random_state=42).fit(sc_m2v.transform(m2v["train"]), y_train)
    p_m2v_en = {sp: en_m2v.predict_proba(sc_m2v.transform(m2v[sp])) for sp in ("val", "test", "transfer")}

    p_2stage = {
        sp: run_policy_cascade([p_sgl[sp], p_m2v[sp]], policy="entropy", threshold=0.70)[0]
        for sp in ("test", "transfer")
    }
    p_margin_en = {
        sp: run_policy_cascade([p_mhl[sp], p_m2v_en[sp], p_sgl[sp]], policy="margin", threshold=0.50)[0]
        for sp in ("test", "transfer")
    }
    p_demp = {
        sp: dempster_shafer_pool([p_sgl[sp], p_mhl[sp], p_m2v[sp]])[0]
        for sp in ("test", "transfer")
    }

    # --- Etapa 0 determinista: PatternGraphMatcher (estilo Rhasspy/Snips) ---
    matcher = _build_default_pattern_matcher()
    pm_stats: dict[str, Any] = {}
    p_2stage_pm: dict[str, np.ndarray] = {}
    for sp, y_g in (("test", y_test), ("transfer", y_tr)):
        matched = 0
        matched_ok = 0
        slot_hits = 0
        hybrid_p = p_2stage[sp].copy()
        for i, txt in enumerate(texts[sp]):
            if extract_slots(txt):
                slot_hits += 1
            m = matcher.match(txt, allow_fuzzy=True)
            if m is not None and m.intent in lbl2id:
                matched += 1
                cls_id = lbl2id[m.intent]
                if cls_id == int(y_g[i]):
                    matched_ok += 1
                row = np.full(len(classes), 0.01 / max(len(classes) - 1, 1), dtype=float)
                row[cls_id] = 0.99
                hybrid_p[i] = row
        p_2stage_pm[sp] = hybrid_p
        pm_stats[sp] = {
            "n": len(texts[sp]),
            "matched": matched,
            "matched_pct": round(100.0 * matched / max(len(texts[sp]), 1), 2),
            "precision": round(matched_ok / max(matched, 1), 4) if matched else 0.0,
            "slot_coverage_pct": round(100.0 * slot_hits / max(len(texts[sp]), 1), 2),
        }

    # --- Registrar nueva hibridación patrón + 2 etapas en SQLite + ledger ---
    records = [
        _rec_v11("pattern_graph+2stage(a0+_sgl->m2v)@h0.70", "test", splits["test"], data_dir, classes, p_2stage_pm["test"], 127.4, [], [], fusion_name="pattern_2stage"),
        _rec_v11("pattern_graph+2stage(a0+_sgl->m2v)@h0.70", "transfer", splits["transfer"], data_dir, classes, p_2stage_pm["transfer"], 127.4, [], [], fusion_name="pattern_2stage"),
    ]
    with ResultsDB(DEFAULT_DB_PATH) as db:
        db_added = sum(db.upsert_record(r) for r in records)
        db_total = db.count()
    ledger_added = append_many_to_ledger(records, LEDGER_PATH)
    HISTORY_MARKDOWN.write_text(render_history(load_ledger(LEDGER_PATH)), encoding="utf-8", newline="\n")

    # --- Matriz de seguridad (errores silenciosos sin llamar al LLM) ---
    profiles = (
        ("estricto", 0.90, 0.40, 0.35),
        ("equilibrado", 0.75, 0.20, 0.55),
        ("permisivo", 0.60, 0.10, 0.75),
    )
    models = (
        ("2stage:entropy(a0+_sgl->m2v)@h0.70", p_2stage),
        ("pattern_graph+2stage", p_2stage_pm),
        ("margin_seq(mahal->m2v_en->a0+_sgl)@d0.50", p_margin_en),
        ("dempster(a0+_sgl,mahal,m2v)", p_demp),
    )
    safety_rows: list[dict[str, Any]] = []
    for sp, y_g in (("test", y_test), ("transfer", y_tr)):
        for m_name, pmap in models:
            for p_label, a_thr, amb_m, h_max in profiles:
                res = _eval_fallback_profile(
                    pmap[sp], y_g, classes, accept_threshold=a_thr, ambiguity_margin=amb_m, max_entropy_norm=h_max
                )
                safety_rows.append({"split": sp, "model": m_name, "profile": p_label, **res})

    elapsed_s = time.perf_counter() - t0
    V11_DIR.mkdir(parents=True, exist_ok=True)
    (V11_DIR / "summary.json").write_text(
        json.dumps({"protocol": PROTOCOL.version, "elapsed_s": round(elapsed_s, 2), "db_added": db_added, "db_total": db_total, "ledger_added": ledger_added, "pattern_graph": pm_stats, "safety": safety_rows}, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    lines = [
        "# Frankenstein v11 — Seguridad operativa (`silent_error_rate`) y `PatternGraphMatcher`",
        "",
        f"> Tiempo total: **{elapsed_s:.1f} s**. Total SQLite: **{db_total}**.",
        "",
        "## 1. Cobertura de `PatternGraphMatcher` y `extract_slots()`",
        "",
        "| Split | n | Coincidencias grafo | % | Precisión grafo | % frases con ≥1 slot |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for sp, st in pm_stats.items():
        lines.append(f"| `{sp}` | {st['n']} | {st['matched']} | {st['matched_pct']:.1f}% | **{st['precision']:.4f}** | {st['slot_coverage_pct']:.1f}% |")
    lines.extend(["", "## 2. Matriz de seguridad: ¿cuántos errores se escapan SIN llamar al LLM?", "", "| Split | Modelo | Perfil | Acepta local | Pide aclarar | Escala LLM | **Errores silenciosos** | Acc. aceptada |", "|---|---|---|---:|---:|---:|---:|---:|"])
    for sr in safety_rows:
        lines.append(
            f"| `{sr['split']}` | `{sr['model']}` | `{sr['profile']}` | "
            f"{sr['accept_rate']*100:.1f}% | {sr['ask_rate']*100:.1f}% | {sr['escalate_rate']*100:.1f}% | "
            f"**{sr['silent_errors_n']} ({sr['silent_error_rate_total']*100:.1f}%)** | **{sr['accepted_accuracy']*100:.1f}%** |"
        )
    lines.append("")
    (V11_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"FRK_V11 elapsed={elapsed_s:.1f}s db_added={db_added} db_total={db_total} pm_test={pm_stats['test']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
