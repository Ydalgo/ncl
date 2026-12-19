#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Runner combinatorio Frankenstein con almacenamiento retroactivo en SQLite.

1. Importa retroactivamente todo ``experiments/HISTORIAL_MEDICIONES.jsonl`` en
   ``datos/resultados_hibridos.db`` (SQLite local, ignorada por Git).
2. Genera por combinatoria todas las fusiones matemáticamente válidas de
   tamaño ``2..max_k`` entre las piezas base disponibles offline (``TF-IDF``,
   ``TF-IDF+ling26``, ``TF-IDF+ling26_mi``, ``MiniLM ONNX INT8``,
   ``Model2Vec`` y variantes ``abtt1`` / ``whiten``).
3. Calcula además métricas específicas de híbridos: ``synergy_gain_f1``,
   ``mean_pairwise_disagreement`` y ``f1_per_log_mb``, más Predicción Conformal
   (``alpha=0.10``) y diagnóstico Mahalanobis OOD.
4. Guarda todo en SQLite + ledger ``HISTORIAL_MEDICIONES.jsonl`` y exporta el
   ranking agregado (sin textos ni ``.db``) a ``experiments/FRK_SWEEP/README.md``.

Nunca accede a ``blind``.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.preprocessing import StandardScaler

FRK_DB_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FRK_DB_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_a0_plus import HybridTFIDFLinguisticModel  # noqa: E402
from eval_a2_model2vec import LocalModel2VecEncoder, find_cached_potion_dir  # noqa: E402
from eval_cached_onnx import ONNXMiniLMEncoder, _find_snapshot  # noqa: E402
from eval_semantic_v02 import DEFAULT_DATA_DIR, load_split  # noqa: E402
from run_measurements import (  # noqa: E402
    HISTORY_MARKDOWN,
    _semantic_v02_slices,
    render_history,
)

from ncl.bayesian import (  # noqa: E402
    apply_temperature_scaling,
    evaluate_conformal,
    fit_conformal_threshold,
    fit_temperature_scaling,
)
from ncl.composition import (  # noqa: E402
    DEFAULT_DB_PATH,
    HybridRecipe,
    ResultsDB,
    canonical_hybrid_name,
    compute_hybrid_metrics,
    discover_negative_patterns,
    fit_pool_weights,
    generate_fusion_recipes,
    linear_prob_pool,
    log_opinion_pool,
    recipe_hash,
)
from ncl.evaluation import (  # noqa: E402
    LEDGER_PATH,
    PROTOCOL,
    append_to_ledger,
    build_record,
    load_ledger,
    sha256_file,
)
from ncl.information_theory import mutual_information_weights  # noqa: E402
from ncl.linguistics import extract_linguistic_matrix  # noqa: E402
from ncl.vector_space import AllButTheTop, MahalanobisOOD, Whitener  # noqa: E402

FRK_SWEEP_DIR = FRK_DB_ROOT / "experiments" / "FRK_SWEEP"


def _fit_dense(
    x_train: np.ndarray,
    y_train: np.ndarray,
    x_eval: dict[str, np.ndarray],
    *,
    transform: Any = None,
) -> dict[str, np.ndarray]:
    x_tr = transform.fit_transform(x_train) if transform is not None else x_train
    scaler = StandardScaler()
    x_tr_s = scaler.fit_transform(x_tr)
    clf = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42)
    clf.fit(x_tr_s, y_train)
    return {
        sp: clf.predict_proba(
            scaler.transform(transform.transform(mat) if transform is not None else mat)
        )
        for sp, mat in x_eval.items()
    }


def _fit_tfidf_mi(
    train_texts: list[str],
    train_labels: list[str],
    y_train: np.ndarray,
    eval_texts: dict[str, list[str]],
    train_ling: np.ndarray,
    eval_ling: dict[str, np.ndarray],
    y_val: list[int],
) -> dict[str, np.ndarray]:
    mi_w = mutual_information_weights(train_ling, y_train, random_state=42, normalize=True)
    base = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5)
    tfidf_tr = base.vectorizer.fit_transform(train_texts)
    base.labels = sorted(set(train_labels))
    base.clf.fit(hstack([tfidf_tr, csr_matrix(train_ling * mi_w)]).tocsr(), y_train)

    def raw(sp: str) -> np.ndarray:
        return base.clf.predict_proba(
            hstack([base.vectorizer.transform(eval_texts[sp]), csr_matrix(eval_ling[sp] * mi_w)]).tocsr()
        )

    temp = fit_temperature_scaling(raw("val"), y_val)
    return {sp: apply_temperature_scaling(raw(sp), temp) for sp in eval_texts}


def _build_piece_pool(
    data_dir: Path,
) -> tuple[dict[str, tuple[dict[str, np.ndarray], float]], dict[str, Any], list[str], dict[str, int], dict[str, Any]]:
    snap_mlm = _find_snapshot(
        "models--sentence-transformers--all-MiniLM-L6-v2",
        ("onnx/model_quint8_avx2.onnx", "tokenizer.json"),
    )
    snap_m2v = find_cached_potion_dir()
    if snap_mlm is None or snap_m2v is None or not (data_dir / "train" / "data.jsonl").exists():
        raise FileNotFoundError("Faltan modelos locales (MiniLM/Model2Vec) o dataset semantic_v0.2")

    splits = {sp: load_split(data_dir, sp) for sp in ("train", "val", "test", "transfer")}
    texts = {sp: [r["text"] for r in rows] for sp, rows in splits.items()}
    eval_txts = {sp: texts[sp] for sp in ("val", "test", "transfer")}
    classes = sorted({r["intent_group"] for r in splits["train"]})
    lbl2id = {lbl: i for i, lbl in enumerate(classes)}
    train_labels = [r["intent_group"] for r in splits["train"]]
    y_train = np.asarray([lbl2id[lbl] for lbl in train_labels], dtype=int)
    y_val = [lbl2id[r["intent_group"]] for r in splits["val"]]

    ling = {sp: extract_linguistic_matrix(texts[sp]) for sp in splits}
    mlm_enc = ONNXMiniLMEncoder(snap_mlm)
    m2v_enc = LocalModel2VecEncoder(snap_m2v)
    mlm = {sp: mlm_enc.encode(texts[sp]) for sp in splits}
    m2v = {sp: m2v_enc.encode(texts[sp]) for sp in splits}

    ood_diag: dict[str, Any] = {}
    for name, emb_map in (("minilm_int8", mlm), ("model2vec", m2v)):
        ood = MahalanobisOOD(reg=1e-2).fit(emb_map["train"], y_train)
        ood_diag[name] = {
            "test_mean_dist": round(float(ood.min_distances(emb_map["test"]).mean()), 4),
            "transfer_mean_dist": round(float(ood.min_distances(emb_map["transfer"]).mean()), 4),
        }

    pieces: dict[str, tuple[dict[str, np.ndarray], float]] = {}
    for clf_name in ("logreg", "svm"):
        m = HybridTFIDFLinguisticModel(classifier=clf_name, ling_weight=0.5)
        m.fit(texts["train"], train_labels)
        temp = fit_temperature_scaling(
            m.clf.predict_proba(m._transform(texts["val"], fit=False)), y_val
        )
        pieces[f"tfidf+ling26--{clf_name}+ts"] = (
            {
                sp: apply_temperature_scaling(
                    m.clf.predict_proba(m._transform(texts[sp], fit=False)), temp
                )
                for sp in ("val", "test", "transfer")
            },
            0.8,
        )

    pieces["tfidf+ling26_mi--logreg+ts"] = (
        _fit_tfidf_mi(
            texts["train"], train_labels, y_train, eval_txts, ling["train"], {sp: ling[sp] for sp in eval_txts}, y_val
        ),
        0.8,
    )
    mlm_eval = {sp: mlm[sp] for sp in eval_txts}
    m2v_eval = {sp: m2v[sp] for sp in eval_txts}
    pieces["minilm_int8--logreg"] = (_fit_dense(mlm["train"], y_train, mlm_eval), 22.4)
    pieces["minilm_int8+ling26--logreg"] = (
        _fit_dense(
            np.hstack([mlm["train"], ling["train"]]),
            y_train,
            {sp: np.hstack([mlm[sp], ling[sp]]) for sp in eval_txts},
        ),
        22.4,
    )
    pieces["model2vec--logreg"] = (_fit_dense(m2v["train"], y_train, m2v_eval), 506.4)
    pieces["model2vec+ling26--logreg"] = (
        _fit_dense(
            np.hstack([m2v["train"], ling["train"]]),
            y_train,
            {sp: np.hstack([m2v[sp], ling[sp]]) for sp in eval_txts},
        ),
        506.4,
    )
    pieces["model2vec|abtt1--logreg"] = (
        _fit_dense(m2v["train"], y_train, m2v_eval, transform=AllButTheTop(1)),
        506.4,
    )
    pieces["model2vec|whiten--logreg"] = (
        _fit_dense(m2v["train"], y_train, m2v_eval, transform=Whitener(1e-4)),
        506.4,
    )
    return pieces, splits, classes, lbl2id, ood_diag


def _render_report(
    db: ResultsDB,
    summary: dict[str, Any],
) -> str:
    test_board = db.leaderboard(split="test", limit=20)
    lines = [
        "# Ranking combinatorio Frankenstein (`NCL-EVAL-1.1` + SQLite)",
        "",
        "> Generado automáticamente por `scripts/run_frankenstein_db.py` (sin tocar `blind`).",
        f"> Base de datos local: `datos/resultados_hibridos.db` (**{summary['db_total_runs']}** registros totales, "
        f"**{summary['backfilled']}** importados retroactivamente).",
        "",
        "## Top 20 en `test` (ordenado por Macro-F1 ↓, AURC ↑)",
        "",
        "| # | Sistema / receta | ~MB | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 | Diversidad | F1/logMB | Cov CP |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for idx, row in enumerate(test_board, 1):
        def _f(val: Any, fmt: str = ".4f") -> str:
            return f"{val:{fmt}}" if val is not None else "-"

        cov = f"{row['conformal_coverage']:.1%}" if row["conformal_coverage"] is not None else "-"
        lines.append(
            f"| {idx} | `{row['system_id']}` | {_f(row['approx_size_mb'], '.1f')} | "
            f"{_f(row['accuracy'])} | **{_f(row['macro_f1'])}** | {_f(row['mcc'])} | "
            f"{_f(row['ece'])} | {_f(row['aurc'])} | {_f(row['synergy_gain_f1'], '+.4f')} | "
            f"{_f(row['mean_pairwise_disagreement'])} | {_f(row['f1_per_log_mb'])} | {cov} |"
        )
    lines += [
        "",
        "## Diagnóstico Mahalanobis OOD (`train` → `test` vs `transfer`)",
        "",
        "| Espacio | Dist. media `test` | Dist. media `transfer` |",
        "|---|---|---|",
    ]
    for sp, vals in summary["mahalanobis_ood"].items():
        lines.append(f"| `{sp}` | {vals['test_mean_dist']:.4f} | {vals['transfer_mean_dist']:.4f} |")
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-k", type=int, default=4, help="Tamaño máximo de combinación k-aria (default: 4)")
    parser.add_argument("--no-prune", action="store_true", help="Desactivar poda automática basada en evidencia")
    args = parser.parse_args(argv)

    data_dir = DEFAULT_DATA_DIR
    with ResultsDB(DEFAULT_DB_PATH) as db:
        backfilled = db.backfill_from_ledger(LEDGER_PATH)
        pieces, splits, classes, lbl2id, ood_diag = _build_piece_pool(data_dir)
        y_val = [lbl2id[r["intent_group"]] for r in splits["val"]]

        # F1 individual por pieza y split para calcular synergy_gain_f1
        single_f1: dict[str, dict[str, float]] = {}
        for name, (pmap, _sz) in pieces.items():
            single_f1[name] = {}
            for sp in ("test", "transfer"):
                gold = [r["intent_group"] for r in splits[sp]]
                pred = [classes[int(i)] for i in np.argmax(pmap[sp], axis=1)]
                single_f1[name][sp] = float(f1_score(gold, pred, average="macro", zero_division=0))

        # Selección combinatoria dinámica basada en evidencia previa de la DB
        core_pool = [
            "tfidf+ling26--logreg+ts",
            "tfidf+ling26--svm+ts",
            "tfidf+ling26_mi--logreg+ts",
            "minilm_int8--logreg",
            "minilm_int8+ling26--logreg",
            "model2vec--logreg",
            "model2vec+ling26--logreg",
        ]
        hist_rows = db.leaderboard(split="test", limit=500)
        neg_patterns = [] if args.no_prune else discover_negative_patterns(hist_rows)
        pruned_tokens = [
            p["pattern"].split(":", 1)[1]
            for p in neg_patterns
            if p["pattern"].startswith("token:")
        ]
        fusion_recipes = generate_fusion_recipes(
            core_pool,
            fusions=("linpool", "logpool"),
            calibration=("cp0.10",),
            min_k=2,
            max_k=args.max_k,
            require_diverse_families=True,
            pruned_tokens=pruned_tokens,
        )

        new_records: list[dict[str, Any]] = []
        # Registrar piezas nuevas en DB y ledger
        for name, (pmap, sz) in pieces.items():
            if name not in ("tfidf+ling26_mi--logreg+ts", "model2vec|abtt1--logreg", "model2vec|whiten--logreg"):
                continue
            for sp in ("test", "transfer"):
                probs = pmap[sp]
                pred_idx = np.argmax(probs, axis=1)
                rec = build_record(
                    experiment_id="FRK",
                    task="intent_group",
                    system_id=name,
                    dataset_id="semantic_v0.2",
                    split=sp,
                    dataset_sha256=sha256_file(data_dir / sp / "data.jsonl"),
                    gold=[r["intent_group"] for r in splits[sp]],
                    pred=[classes[int(i)] for i in pred_idx],
                    confidences=[float(probs[i, int(idx)]) for i, idx in enumerate(pred_idx)],
                    slices=_semantic_v02_slices(splits[sp]),
                    efficiency={"approx_total_size_mb": sz},
                    context={
                        "hybrid_metrics": compute_hybrid_metrics(
                            single_f1[name][sp], [], [], approx_size_mb=sz
                        )
                    },
                )
                new_records.append(rec)

        for recipe in fusion_recipes:
            combo = recipe.encoders
            mode = "log" if recipe.fusion == "logpool" else "linear"
            pool_fn = log_opinion_pool if mode == "log" else linear_prob_pool
            val_list = [pieces[k][0]["val"] for k in combo]
            weights = fit_pool_weights(val_list, y_val, mode=mode)
            q_hat = fit_conformal_threshold(pool_fn(val_list, weights), y_val, alpha=0.10)
            total_mb = sum(pieces[k][1] for k in combo)

            for sp in ("test", "transfer"):
                sp_list = [pieces[k][0][sp] for k in combo]
                sp_probs = pool_fn(sp_list, weights)
                pred_idx = np.argmax(sp_probs, axis=1)
                gold = [r["intent_group"] for r in splits[sp]]
                preds = [classes[int(i)] for i in pred_idx]
                confs = [float(sp_probs[i, int(idx)]) for i, idx in enumerate(pred_idx)]
                fused_f1 = float(f1_score(gold, preds, average="macro", zero_division=0))
                hyb_metrics = compute_hybrid_metrics(
                    fused_f1,
                    [single_f1[k][sp] for k in combo],
                    sp_list,
                    approx_size_mb=total_mb,
                )
                conf_stats = evaluate_conformal(sp_probs, [lbl2id[g] for g in gold], q_hat)
                rec = build_record(
                    experiment_id="FRK",
                    task="intent_group",
                    system_id=canonical_hybrid_name(recipe),
                    dataset_id="semantic_v0.2",
                    split=sp,
                    dataset_sha256=sha256_file(data_dir / sp / "data.jsonl"),
                    gold=gold,
                    pred=preds,
                    confidences=confs,
                    slices=_semantic_v02_slices(splits[sp]),
                    efficiency={"approx_total_size_mb": round(total_mb, 2)},
                    context={
                        "recipe": recipe.to_canonical_dict(),
                        "recipe_hash": recipe_hash(recipe),
                        "weights": weights,
                        "conformal": conf_stats,
                        "hybrid_metrics": hyb_metrics,
                    },
                )
                new_records.append(rec)

        db_added = sum(db.upsert_record(r) for r in new_records)
        ledger_added = sum(append_to_ledger(r, LEDGER_PATH) for r in new_records)
        HISTORY_MARKDOWN.write_text(
            render_history(load_ledger(LEDGER_PATH)), encoding="utf-8", newline="\n"
        )
        summary = {
            "protocol": PROTOCOL.version,
            "fusion_recipes_generated": len(fusion_recipes),
            "records_measured": len(new_records),
            "db_added": db_added,
            "ledger_added": ledger_added,
            "backfilled": backfilled,
            "db_total_runs": db.count(),
            "mahalanobis_ood": ood_diag,
        }
        FRK_SWEEP_DIR.mkdir(parents=True, exist_ok=True)
        (FRK_SWEEP_DIR / "README.md").write_text(
            _render_report(db, summary), encoding="utf-8", newline="\n"
        )
        (FRK_SWEEP_DIR / "summary.json").write_text(
            json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        print(
            f"recipes={len(fusion_recipes)} measured={len(new_records)} "
            f"db_total={db.count()} (backfilled={backfilled}, new={db_added}) "
            f"ledger_new={ledger_added}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
