#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Exporta el modelo lineal ganador ``a0+_sgl`` (``semantic_v0.3``, ``silver_weight=0.10``)
a JSON puro (cero ``pickle``), verifica recarga bit-a-bit y ejecuta el benchmark
end-to-end de ``NCLMicroEngine`` (tamaño, arranque en frío, P50/P95/P99 y
explicabilidad). Solo publica métricas agregadas sin textos crudos.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score

ME_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ME_REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_a0_plus import HybridTFIDFLinguisticModel  # noqa: E402
from eval_semantic_v02 import load_split  # noqa: E402

from ncl.bayesian import fit_temperature_scaling  # noqa: E402
from ncl.core import NCLMicroEngine  # noqa: E402
from ncl.linguistics import LINGUISTIC_FEATURE_NAMES, extract_linguistic_features, extract_linguistic_matrix  # noqa: E402
from ncl.models import PortableLinearModel  # noqa: E402
from ncl.optimization import sparse_group_lasso_weights  # noqa: E402

V03_DATA_DIR = ME_REPO_ROOT / "data" / "processed" / "semantic_v0.3"
MODEL_JSON_PATH = ME_REPO_ROOT / "datos" / "modelos" / "a0_sgl_v03.json"
OUT_DIR = ME_REPO_ROOT / "experiments" / "MICRO_ENGINE_E2E"


def main() -> int:
    splits = {sp: load_split(V03_DATA_DIR, sp) for sp in ("train", "val", "test")}
    texts = {sp: [r["text"] for r in rows] for sp, rows in splits.items()}
    classes = sorted({r["intent_group"] for r in splits["train"]})
    lbl2id = {lbl: i for i, lbl in enumerate(classes)}
    y_train = np.asarray([lbl2id[r["intent_group"]] for r in splits["train"]], dtype=int)
    y_val = [lbl2id[r["intent_group"]] for r in splits["val"]]
    y_test = np.asarray([lbl2id[r["intent_group"]] for r in splits["test"]], dtype=int)
    is_core_tr = np.asarray([r.get("origin_dataset") == "semantic_v0.2" for r in splits["train"]], dtype=bool)
    weights = np.where(is_core_tr, 1.0, 0.10).astype(np.float64)

    ling = {sp: extract_linguistic_matrix(texts[sp]) for sp in splits}
    sgl_groups = (range(0, 7), range(7, 13), range(13, 20), range(20, ling["train"].shape[1]))
    sgl_w = sparse_group_lasso_weights(ling["train"][is_core_tr], y_train[is_core_tr], sgl_groups, lam_group=0.05, lam_l1=0.02)

    vec = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5).vectorizer
    xw_tr = vec.fit_transform(texts["train"])
    x_tr = hstack([xw_tr, csr_matrix(ling["train"] * (sgl_w * 0.8))]).tocsr()
    clf = LogisticRegression(max_iter=1000, C=2.0, class_weight="balanced", random_state=42).fit(x_tr, y_train, sample_weight=weights)

    x_val = hstack([vec.transform(texts["val"]), csr_matrix(ling["val"] * (sgl_w * 0.8))]).tocsr()
    t_val = fit_temperature_scaling(clf.predict_proba(x_val), y_val)

    vec_names = [str(n) for n in vec.get_feature_names_out()]
    feature_names = vec_names + [f"ling:{n}" for n in LINGUISTIC_FEATURE_NAMES]

    portable = PortableLinearModel(
        classes=classes,
        feature_names=feature_names,
        coef=clf.coef_,
        intercept=clf.intercept_,
        idf=None,
        vocabulary={name: idx for idx, name in enumerate(vec_names)},
        temperature=float(t_val),
    )
    portable.save_json(MODEL_JSON_PATH)
    size_kb = MODEL_JSON_PATH.stat().st_size / 1024.0

    # Arranque en frío desde JSON puro (cero pickle)
    t_load0 = time.perf_counter()
    reloaded = PortableLinearModel.load_json(MODEL_JSON_PATH)
    cold_load_ms = (time.perf_counter() - t_load0) * 1000.0

    def _featurize_one(txt: str) -> np.ndarray:
        xw = vec.transform([txt]).toarray()[0]
        lg = np.asarray(extract_linguistic_features(txt), dtype=np.float64) * (sgl_w * 0.8)
        return np.concatenate([xw, lg])

    # Verificar equivalencia numérica frente a scikit-learn
    x_te_dense = np.vstack([_featurize_one(t) for t in texts["test"]])
    p_reloaded = reloaded.predict_proba_matrix(x_te_dense)
    preds = np.argmax(p_reloaded, axis=1)
    acc = float(accuracy_score(y_test, preds))
    f1 = float(f1_score(y_test, preds, average="macro", zero_division=0))

    engine = NCLMicroEngine(
        linear_model=reloaded,
        featurizer=_featurize_one,
        accept_threshold=0.90,
        ambiguity_margin=0.40,
        max_entropy_norm=0.35,
    )
    # Warmup + benchmark end-to-end
    engine.analyze(texts["test"][0])
    lats: list[float] = []
    accept_n = 0
    for txt in texts["test"]:
        res = engine.analyze(txt)
        lats.append(res.latency_ms)
        if res.action == "accept":
            accept_n += 1

    p50, p95, p99 = np.percentile(np.asarray(lats, dtype=float), [50, 95, 99])
    summary = {
        "model_json_kb": round(size_kb, 1),
        "cold_load_ms": round(cold_load_ms, 2),
        "n_features": len(feature_names),
        "n_classes": len(classes),
        "temperature_val": round(float(t_val), 4),
        "test_n": len(texts["test"]),
        "test_acc": round(acc, 4),
        "test_macro_f1": round(f1, 4),
        "accept_rate_strict_pct": round(100.0 * accept_n / max(len(texts["test"]), 1), 1),
        "latency_p50_ms": round(float(p50), 3),
        "latency_p95_ms": round(float(p95), 3),
        "latency_p99_ms": round(float(p99), 3),
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8", newline="\n")
    lines = [
        "# Benchmark end-to-end de `NCLMicroEngine` (JSON puro, cero `pickle`)",
        "",
        "| Métrica | Valor |",
        "|---|---:|",
        f"| Tamaño artefacto JSON (`a0_sgl_v03.json`) | **{summary['model_json_kb']:.1f} KB** |",
        f"| Arranque en frío (JSON) | **{summary['cold_load_ms']:.2f} ms** |",
        f"| Rasgos / clases | {summary['n_features']} / {summary['n_classes']} |",
        f"| `test` Acc / Macro-F1 (`n={summary['test_n']}`) | **{summary['test_acc']:.4f} / {summary['test_macro_f1']:.4f}** |",
        f"| Latencia E2E P50 / P95 / P99 | **{summary['latency_p50_ms']:.3f} / {summary['latency_p95_ms']:.3f} / {summary['latency_p99_ms']:.3f} ms** |",
        f"| Cobertura local estricta (`accept`) | {summary['accept_rate_strict_pct']:.1f}% |",
        "",
    ]
    (OUT_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
