#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Benchmark end-to-end real de la **Mesa de 3 Expertos** dentro de ``NCLMicroEngine``:
1. ``a0+_sgl`` (JSON puro, ``silver_weight=0.10``)
2. ``all-MiniLM-L6-v2 INT8`` + ``Mahalanobis OAS`` + ``Beta Calibration`` (22.4 MB)
3. ``Model2Vec`` + ``LogReg`` (``silver_weight=0.10``)
Fusionados con ``Dempster-Shafer strict`` (conflicto explícito ``K``).

Además, exporta localmente los casos escalados/ambiguos a
``datos/cola_revision_gold.jsonl`` (gitignored) para futura revisión humana.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, matthews_corrcoef
from sklearn.preprocessing import StandardScaler

BE_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BE_REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_a0_plus import HybridTFIDFLinguisticModel  # noqa: E402
from eval_a2_model2vec import LocalModel2VecEncoder, find_cached_potion_dir  # noqa: E402
from eval_cached_onnx import ONNXMiniLMEncoder, _find_snapshot  # noqa: E402
from eval_semantic_v02 import load_split  # noqa: E402

from ncl.bayesian import apply_beta_calibration, fit_beta_calibration, fit_temperature_scaling  # noqa: E402
from ncl.core import NCLMicroEngine, enqueue_review  # noqa: E402
from ncl.linguistics import LINGUISTIC_FEATURE_NAMES, extract_linguistic_features, extract_linguistic_matrix  # noqa: E402
from ncl.models import PortableLinearModel  # noqa: E402
from ncl.optimization import RegularizedMahalanobisClassifier, sparse_group_lasso_weights  # noqa: E402

V03_DATA_DIR = BE_REPO_ROOT / "data" / "processed" / "semantic_v0.3"
V03_EMB_NPZ = BE_REPO_ROOT / "datos" / "embeddings_v03.npz"
REVIEW_QUEUE_PATH = BE_REPO_ROOT / "datos" / "cola_revision_gold.jsonl"
OUT_DIR = BE_REPO_ROOT / "experiments" / "BOARD_E2E"


def main() -> int:
    splits = {sp: load_split(V03_DATA_DIR, sp) for sp in ("train", "val", "test", "transfer")}
    texts = {sp: [r["text"] for r in rows] for sp, rows in splits.items()}
    classes = sorted({r["intent_group"] for r in splits["train"]})
    lbl2id = {lbl: i for i, lbl in enumerate(classes)}
    y_train = np.asarray([lbl2id[r["intent_group"]] for r in splits["train"]], dtype=int)
    y_val = [lbl2id[r["intent_group"]] for r in splits["val"]]
    is_core_tr = np.asarray([r.get("origin_dataset") == "semantic_v0.2" for r in splits["train"]], dtype=bool)
    weights = np.where(is_core_tr, 1.0, 0.10).astype(np.float64)

    # --- Entrenar/cargar los 3 expertos ---
    ling = {sp: extract_linguistic_matrix(texts[sp]) for sp in splits}
    sgl_groups = (range(0, 7), range(7, 13), range(13, 20), range(20, ling["train"].shape[1]))
    sgl_w = sparse_group_lasso_weights(ling["train"][is_core_tr], y_train[is_core_tr], sgl_groups, lam_group=0.05, lam_l1=0.02)

    vec = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5).vectorizer
    x_tr_sgl = hstack([vec.fit_transform(texts["train"]), csr_matrix(ling["train"] * (sgl_w * 0.8))]).tocsr()
    clf_sgl = LogisticRegression(max_iter=1000, C=2.0, class_weight="balanced", random_state=42).fit(x_tr_sgl, y_train, sample_weight=weights)
    t_sgl = fit_temperature_scaling(
        clf_sgl.predict_proba(hstack([vec.transform(texts["val"]), csr_matrix(ling["val"] * (sgl_w * 0.8))]).tocsr()),
        y_val,
    )
    vec_names = [str(n) for n in vec.get_feature_names_out()]
    feat_names = vec_names + [f"ling:{n}" for n in LINGUISTIC_FEATURE_NAMES]
    linear_model = PortableLinearModel(
        classes=classes,
        feature_names=feat_names,
        coef=clf_sgl.coef_,
        intercept=clf_sgl.intercept_,
        vocabulary={n: i for i, n in enumerate(vec_names)},
        temperature=float(t_sgl),
    )

    cached = np.load(V03_EMB_NPZ)
    mlm_tr, mlm_va = cached["mlm_train"], cached["mlm_val"]
    m2v_tr = cached["m2v_train"]

    sc_mlm = StandardScaler().fit(mlm_tr[is_core_tr])
    mhl = RegularizedMahalanobisClassifier(mode="oas").fit(sc_mlm.transform(mlm_tr[is_core_tr]), y_train[is_core_tr])
    bp_mhl = fit_beta_calibration(mhl.predict_proba(sc_mlm.transform(mlm_va)), y_val)

    sc_m2v = StandardScaler().fit(m2v_tr[is_core_tr])
    lr_m2v = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(
        sc_m2v.transform(m2v_tr), y_train, sample_weight=weights
    )

    # Cargar encoders reales para medir latencia end-to-end genuina
    t_load = time.perf_counter()
    enc_mlm = ONNXMiniLMEncoder(
        _find_snapshot("models--sentence-transformers--all-MiniLM-L6-v2", ("onnx/model_quint8_avx2.onnx", "tokenizer.json"))
    )
    enc_m2v = LocalModel2VecEncoder(find_cached_potion_dir())
    cold_load_ms = (time.perf_counter() - t_load) * 1000.0

    def _featurize_a0(txt: str) -> np.ndarray:
        xw = vec.transform([txt]).toarray()[0]
        lg = np.asarray(extract_linguistic_features(txt), dtype=np.float64) * (sgl_w * 0.8)
        return np.concatenate([xw, lg])

    def _expert_mlm_mahal(txt: str) -> np.ndarray:
        emb = enc_mlm.encode([txt])
        return apply_beta_calibration(mhl.predict_proba(sc_mlm.transform(emb)), bp_mhl)[0]

    def _expert_m2v(txt: str) -> np.ndarray:
        emb = enc_m2v.encode([txt])
        return lr_m2v.predict_proba(sc_m2v.transform(emb))[0]

    engine = NCLMicroEngine(
        linear_model=linear_model,
        featurizer=_featurize_a0,
        extra_experts=[_expert_mlm_mahal, _expert_m2v],
        accept_threshold=0.90,
        ambiguity_margin=0.40,
        max_entropy_norm=0.35,
    )

    # Reiniciar cola local de revisión para esta corrida limpia
    if REVIEW_QUEUE_PATH.exists():
        REVIEW_QUEUE_PATH.unlink()

    # Warmup
    engine.analyze(texts["test"][0])

    split_reports: dict[str, dict[str, float]] = {}
    queued_total = 0
    for sp in ("test", "transfer"):
        y_gold = np.asarray([lbl2id[r["intent_group"]] for r in splits[sp]], dtype=int)
        preds: list[int] = []
        lats: list[float] = []
        accept_n = ask_n = esc_n = silent_err = accept_ok = 0
        for i, txt in enumerate(texts[sp]):
            res = engine.analyze(txt)
            pred_id = lbl2id[res.intent]
            preds.append(pred_id)
            lats.append(res.latency_ms)
            if res.action == "accept":
                accept_n += 1
                if pred_id == int(y_gold[i]):
                    accept_ok += 1
                else:
                    silent_err += 1
            elif res.action == "ask_clarification":
                ask_n += 1
                queued_total += int(enqueue_review(txt, res, REVIEW_QUEUE_PATH))
            else:
                esc_n += 1
                queued_total += int(enqueue_review(txt, res, REVIEW_QUEUE_PATH))
        n = len(y_gold)
        p50, p95, p99 = np.percentile(np.asarray(lats, dtype=float), [50, 95, 99])
        split_reports[sp] = {
            "n": n,
            "acc": round(float(accuracy_score(y_gold, preds)), 4),
            "macro_f1": round(float(f1_score(y_gold, preds, average="macro", zero_division=0)), 4),
            "mcc": round(float(matthews_corrcoef(y_gold, preds)), 4),
            "accept_pct": round(100.0 * accept_n / n, 1),
            "ask_pct": round(100.0 * ask_n / n, 1),
            "escalate_pct": round(100.0 * esc_n / n, 1),
            "silent_errors_n": silent_err,
            "accepted_acc_pct": round(100.0 * accept_ok / max(accept_n, 1), 1),
            "p50_ms": round(float(p50), 2),
            "p95_ms": round(float(p95), 2),
            "p99_ms": round(float(p99), 2),
        }

    summary = {"cold_load_encoders_ms": round(cold_load_ms, 1), "queued_for_human_review": queued_total, "splits": split_reports}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8", newline="\n")

    lines = [
        "# Benchmark end-to-end: Mesa de 3 Expertos (`NCLMicroEngine` + `Dempster strict`)",
        "",
        f"> Arranque en frío (encoders `MiniLM INT8` + `Model2Vec`): **{cold_load_ms:.0f} ms**. Casos enviados a `datos/cola_revision_gold.jsonl` (local): **{queued_total}**.",
        "",
        "| Split | n | Acc | Macro-F1 | MCC | Acepta local | Pide aclarar | Escala LLM | **Errores silenciosos** | **Acc. aceptada** | P50 / P95 / P99 (ms) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for sp, st in split_reports.items():
        lines.append(
            f"| `{sp}` | {st['n']} | {st['acc']:.4f} | **{st['macro_f1']:.4f}** | {st['mcc']:.4f} | "
            f"{st['accept_pct']:.1f}% | {st['ask_pct']:.1f}% | {st['escalate_pct']:.1f}% | "
            f"**{st['silent_errors_n']}** | **{st['accepted_acc_pct']:.1f}%** | "
            f"{st['p50_ms']:.2f} / {st['p95_ms']:.2f} / {st['p99_ms']:.2f} |"
        )
    lines.append("")
    (OUT_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
