#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Experimento Frankenstein v1 bajo ``NCL-EVAL-1.1`` (100% offline, CPU-first).

Compara combinaciones intercambiables nombradas canónicamente por ``HybridRecipe``:
- ``minilm_int8|abtt1--logreg`` (All-But-The-Top k=1);
- ``minilm_int8|whiten--logreg`` (ZCA Whitening regularizado);
- ``fuse(tfidf+ling26--logreg+ts,minilm_int8--logreg)+logpool`` (23.2 MB total);
- ``fuse(tfidf+ling26--logreg+ts,minilm_int8--logreg)+linpool`` (23.2 MB total).

Además evalúa Split Conformal Prediction (``alpha=0.10``) y distancia de
Mahalanobis (OOD) ajustados exclusivamente sobre ``val`` / ``train``.
Nunca accede a ``blind``.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

FK_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FK_REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_a0_plus import HybridTFIDFLinguisticModel  # noqa: E402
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
    HybridRecipe,
    canonical_hybrid_name,
    fit_pool_weights,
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
from ncl.vector_space import AllButTheTop, Whitener  # noqa: E402


def _record_probs(  # noqa: PLR0913
    recipe: HybridRecipe,
    split: str,
    rows: list[dict[str, Any]],
    data_dir: Path,
    classes: list[str],
    probs: np.ndarray,
    extra_context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    pred_idx = np.argmax(probs, axis=1)
    preds = [classes[int(i)] for i in pred_idx]
    confs = [float(probs[i, int(idx)]) for i, idx in enumerate(pred_idx)]
    ctx = {
        "recipe": recipe.to_canonical_dict(),
        "recipe_hash": recipe_hash(recipe),
        **(extra_context or {}),
    }
    return build_record(
        experiment_id="FRK",
        task="intent_group",
        system_id=canonical_hybrid_name(recipe),
        dataset_id="semantic_v0.2",
        split=split,
        dataset_sha256=sha256_file(data_dir / split / "data.jsonl"),
        gold=[r["intent_group"] for r in rows],
        pred=preds,
        confidences=confs,
        slices=_semantic_v02_slices(rows),
        context=ctx,
    )


def run_frankenstein(data_dir: Path = DEFAULT_DATA_DIR) -> list[dict[str, Any]]:
    snap = _find_snapshot(
        "models--sentence-transformers--all-MiniLM-L6-v2",
        ("onnx/model_quint8_avx2.onnx", "tokenizer.json"),
    )
    if snap is None or not (data_dir / "train" / "data.jsonl").exists():
        print("[FRK] omitido: faltan modelo MiniLM ONNX o dataset local")
        return []

    splits = {sp: load_split(data_dir, sp) for sp in ("train", "val", "test", "transfer")}
    texts = {sp: [r["text"] for r in rows] for sp, rows in splits.items()}
    classes = sorted({r["intent_group"] for r in splits["train"]})
    lbl2id = {lbl: i for i, lbl in enumerate(classes)}
    y_train = np.asarray([lbl2id[r["intent_group"]] for r in splits["train"]], dtype=int)
    y_val = [lbl2id[r["intent_group"]] for r in splits["val"]]

    # Pieza 1: A0+ calibrado en val (~0.8 MB)
    a0p = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5)
    a0p.fit(texts["train"], [r["intent_group"] for r in splits["train"]])
    a0p_val_raw = a0p.clf.predict_proba(a0p._transform(texts["val"], fit=False))
    temp_a0p = fit_temperature_scaling(a0p_val_raw, y_val)
    a0p_probs = {
        sp: apply_temperature_scaling(
            a0p.clf.predict_proba(a0p._transform(texts[sp], fit=False)), temp_a0p
        )
        for sp in ("val", "test", "transfer")
    }

    # Pieza 2: MiniLM ONNX INT8 (~22.4 MB)
    enc = ONNXMiniLMEncoder(snap)
    embs = {sp: enc.encode(texts[sp]) for sp in ("train", "val", "test", "transfer")}

    records: list[dict[str, Any]] = []
    minilm_base_probs: dict[str, np.ndarray] = {}

    for geom_name, transform in (
        ("none", None),
        ("abtt1", AllButTheTop(n_components=1)),
        ("whiten", Whitener(eps=1e-4)),
    ):
        x_tr = transform.fit_transform(embs["train"]) if transform else embs["train"]
        scaler = StandardScaler()
        x_tr_s = scaler.fit_transform(x_tr)
        clf = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42)
        clf.fit(x_tr_s, y_train)

        geom_probs: dict[str, np.ndarray] = {}
        for sp in ("val", "test", "transfer"):
            x_sp = transform.transform(embs[sp]) if transform else embs[sp]
            geom_probs[sp] = clf.predict_proba(scaler.transform(x_sp))

        if geom_name == "none":
            minilm_base_probs = geom_probs
            continue

        recipe = HybridRecipe(
            encoders=("minilm_int8",),
            geometry=(geom_name,),
            head="logreg",
        )
        for sp in ("test", "transfer"):
            records.append(
                _record_probs(recipe, sp, splits[sp], data_dir, classes, geom_probs[sp])
            )

    # Fusiones calibradas en val: A0+ (0.8 MB) + MiniLM INT8 (22.4 MB)
    r_a0p = canonical_hybrid_name(
        HybridRecipe(encoders=("tfidf",), features=("ling26",), head="logreg", calibration=("ts",))
    )
    r_mlm = canonical_hybrid_name(HybridRecipe(encoders=("minilm_int8",), head="logreg"))

    for mode, fusion_name, pool_fn in (
        ("log", "logpool", log_opinion_pool),
        ("linear", "linpool", linear_prob_pool),
    ):
        weights = fit_pool_weights([a0p_probs["val"], minilm_base_probs["val"]], y_val, mode=mode)
        val_fused = pool_fn([a0p_probs["val"], minilm_base_probs["val"]], weights)
        q_hat = fit_conformal_threshold(val_fused, y_val, alpha=0.10)

        recipe = HybridRecipe(
            encoders=(r_a0p, r_mlm),
            fusion=fusion_name,
            calibration=("cp0.10",),
            params={"weights": weights, "alpha": 0.10},
        )
        for sp in ("test", "transfer"):
            sp_probs = pool_fn([a0p_probs[sp], minilm_base_probs[sp]], weights)
            sp_y = [lbl2id[r["intent_group"]] for r in splits[sp]]
            conf_stats = evaluate_conformal(sp_probs, sp_y, q_hat)
            records.append(
                _record_probs(
                    recipe,
                    sp,
                    splits[sp],
                    data_dir,
                    classes,
                    sp_probs,
                    extra_context={"weights": weights, "conformal": conf_stats},
                )
            )
    return records


def main() -> int:
    records = run_frankenstein()
    added = sum(append_to_ledger(r, LEDGER_PATH) for r in records)
    HISTORY_MARKDOWN.write_text(
        render_history(load_ledger(LEDGER_PATH)), encoding="utf-8", newline="\n"
    )
    for rec in records:
        m = rec["metrics"]
        cal = rec["calibration"]
        conf = rec["context"].get("conformal")
        conf_str = (
            f" cov={conf['empirical_coverage']:.3f} sz={conf['mean_set_size']:.2f}"
            if conf
            else ""
        )
        print(
            f"{rec['system_id']} [{rec['dataset']['split']}]: "
            f"acc={m['accuracy']:.4f} macroF1={m['macro_f1']:.4f} "
            f"mcc={m['mcc']:.4f} ece={cal['ece']:.4f} aurc={cal['aurc']:.4f}{conf_str}"
        )
    print(f"registros nuevos={added} / medidos={len(records)} ({PROTOCOL.version})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
