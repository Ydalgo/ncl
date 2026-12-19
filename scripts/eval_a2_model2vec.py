#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Experimento A2 / A2+: Model2Vec (``potion-multilingual-128M``) offline en CPU.

Carga directamente ``model.safetensors`` y ``tokenizer.json`` desde la caché
local de Hugging Face (sin descargas ni instalar ``model2vec``) y compara:
- ``model2vec_logreg`` (A2 puro);
- ``model2vec_logreg_ling_plus`` (A2+: embeddings + 26 rasgos lingüísticos);
- ``model2vec_logreg_ling_plus_temp`` (A2+ con temperature scaling en ``val``).

Registra los resultados en ``experiments/HISTORIAL_MEDICIONES.jsonl`` bajo
``NCL-EVAL-1.1`` (nunca accede a ``blind``).
"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

A2_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(A2_REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_semantic_v02 import DEFAULT_DATA_DIR, load_split  # noqa: E402
from run_measurements import (  # noqa: E402
    HISTORY_MARKDOWN,
    _semantic_v02_slices,
    render_history,
)

from ncl.bayesian import apply_temperature_scaling, fit_temperature_scaling  # noqa: E402
from ncl.evaluation import (  # noqa: E402
    LEDGER_PATH,
    PROTOCOL,
    append_to_ledger,
    build_record,
    load_ledger,
    measure_batch_throughput,
    measure_latency,
    measure_training,
    sha256_file,
)
from ncl.linguistics import LINGUISTIC_FEATURE_NAMES, extract_linguistic_matrix  # noqa: E402


def find_cached_potion_dir() -> Path | None:
    """Localiza el snapshot local de ``minishlab/potion-multilingual-128M``."""
    cache_root = Path(os.environ.get("HF_HOME", Path.home() / ".cache" / "huggingface"))
    snapshots_dir = cache_root / "hub" / "models--minishlab--potion-multilingual-128M" / "snapshots"
    if not snapshots_dir.exists():
        return None
    for candidate in sorted(snapshots_dir.iterdir()):
        if (candidate / "model.safetensors").exists() and (candidate / "tokenizer.json").exists():
            return candidate
    return None


class LocalModel2VecEncoder:
    """Encoder estático mínimo en CPU usando ``safetensors`` + ``tokenizers``."""

    def __init__(self, snapshot_dir: Path) -> None:
        from safetensors.numpy import load_file  # noqa: PLC0415
        from tokenizers import Tokenizer  # noqa: PLC0415

        start = time.perf_counter()
        self.snapshot_dir = snapshot_dir
        self.tokenizer = Tokenizer.from_file(str(snapshot_dir / "tokenizer.json"))
        tensors = load_file(str(snapshot_dir / "model.safetensors"))
        self.embeddings = np.asarray(tensors["embeddings"], dtype=np.float32)
        self.load_time_ms = round((time.perf_counter() - start) * 1000.0, 2)
        self.artifact_size_bytes = (
            (snapshot_dir / "model.safetensors").stat().st_size
            + (snapshot_dir / "tokenizer.json").stat().st_size
        )

    def encode_one(self, text: str) -> np.ndarray:
        enc = self.tokenizer.encode(text)
        ids = [i for i in enc.ids if 0 <= i < self.embeddings.shape[0]]
        if not ids:
            return np.zeros(self.embeddings.shape[1], dtype=np.float32)
        vec = self.embeddings[ids].mean(axis=0)
        norm = float(np.linalg.norm(vec))
        return vec / norm if norm > 1e-8 else vec

    def encode(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.zeros((0, self.embeddings.shape[1]), dtype=np.float32)
        return np.vstack([self.encode_one(t) for t in texts])


def run_a2(data_dir: Path = DEFAULT_DATA_DIR) -> list[dict[str, Any]]:
    snapshot_dir = find_cached_potion_dir()
    if snapshot_dir is None:
        print("[A2] omitido: potion-multilingual-128M no está en la caché local de HF")
        return []
    train_path = data_dir / "train" / "data.jsonl"
    if not train_path.exists():
        print(f"[A2] omitido: no existe {train_path}")
        return []

    encoder = LocalModel2VecEncoder(snapshot_dir)
    print(
        f"[A2] cargado offline: dim={encoder.embeddings.shape[1]} "
        f"vocab={encoder.embeddings.shape[0]} "
        f"size={encoder.artifact_size_bytes / (1024 * 1024):.1f}MB "
        f"load={encoder.load_time_ms:.1f}ms"
    )

    splits_data = {sp: load_split(data_dir, sp) for sp in ("train", "val", "test", "transfer")}
    split_texts = {sp: [r["text"] for r in rows] for sp, rows in splits_data.items()}
    split_embs = {sp: encoder.encode(txts) for sp, txts in split_texts.items()}
    split_ling = {sp: extract_linguistic_matrix(txts) for sp, txts in split_texts.items()}

    train_labels = [r["intent_group"] for r in splits_data["train"]]
    classes = sorted(set(train_labels))
    label_to_id = {lbl: i for i, lbl in enumerate(classes)}
    y_train = np.asarray([label_to_id[lbl] for lbl in train_labels], dtype=int)
    y_val = [label_to_id[r["intent_group"]] for r in splits_data["val"]]

    records: list[dict[str, Any]] = []
    for use_ling in (False, True):
        base_id = "model2vec_logreg_ling_plus" if use_ling else "model2vec_logreg"
        scaler = StandardScaler()

        def build_x(sp: str, *, fit: bool = False) -> np.ndarray:
            mat = split_embs[sp] if not use_ling else np.hstack([split_embs[sp], split_ling[sp]])
            return scaler.fit_transform(mat) if fit else scaler.transform(mat)

        clf = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42)
        _, train_stats = measure_training(lambda: clf.fit(build_x("train", fit=True), y_train))

        x_val = build_x("val")
        val_probs = clf.predict_proba(x_val)
        temperature = fit_temperature_scaling(val_probs, y_val)

        variants = (
            [(base_id, None)]
            if not use_ling
            else [(base_id, None), (f"{base_id}_temp", temperature)]
        )
        for sys_id, temp in variants:
            for split in ("val", "test", "transfer"):
                if temp is not None and split == "val":
                    continue
                rows = splits_data[split]
                texts = split_texts[split]
                x_sp = build_x(split)
                raw_probs = clf.predict_proba(x_sp)
                probs = apply_temperature_scaling(raw_probs, temp) if temp is not None else raw_probs
                pred_idx = np.argmax(probs, axis=1)
                preds = [classes[int(i)] for i in pred_idx]
                confs = [float(probs[i, int(idx)]) for i, idx in enumerate(pred_idx)]

                def predict_one(t: str, *, _use_ling=use_ling, _scaler=scaler, _clf=clf) -> np.ndarray:
                    emb = encoder.encode_one(t).reshape(1, -1)
                    if _use_ling:
                        emb = np.hstack([emb, extract_linguistic_matrix([t])])
                    return _clf.predict_proba(_scaler.transform(emb))

                efficiency = {
                    "training": train_stats,
                    "load_time_ms": encoder.load_time_ms,
                    "artifact_size_bytes": encoder.artifact_size_bytes,
                    "latency": measure_latency(predict_one, texts),
                    "batch": measure_batch_throughput(encoder.encode, texts),
                }
                records.append(
                    build_record(
                        experiment_id="A2",
                        task="intent_group",
                        system_id=sys_id,
                        dataset_id="semantic_v0.2",
                        split=split,
                        dataset_sha256=sha256_file(data_dir / split / "data.jsonl"),
                        gold=[r["intent_group"] for r in rows],
                        pred=preds,
                        confidences=confs,
                        slices=_semantic_v02_slices(rows),
                        efficiency=efficiency,
                        context={
                            "model": "minishlab/potion-multilingual-128M",
                            "embedding_dim": int(encoder.embeddings.shape[1]),
                            "vocab_size": int(encoder.embeddings.shape[0]),
                            "use_linguistic_features": use_ling,
                            "n_linguistic_features": len(LINGUISTIC_FEATURE_NAMES) if use_ling else 0,
                            "temperature": round(temp, 4) if temp is not None else None,
                            "train_sha256": sha256_file(train_path),
                        },
                    )
                )
    return records


def main() -> int:
    records = run_a2()
    added = sum(append_to_ledger(r, LEDGER_PATH) for r in records)
    HISTORY_MARKDOWN.write_text(
        render_history(load_ledger(LEDGER_PATH)), encoding="utf-8", newline="\n"
    )
    for rec in records:
        m = rec["metrics"]
        cal = rec["calibration"]
        lat = rec["efficiency"]["latency"]
        print(
            f"{rec['system_id']} {rec['dataset']['split']}: "
            f"acc={m['accuracy']:.4f} macroF1={m['macro_f1']:.4f} "
            f"mcc={m['mcc']:.4f} ece={cal['ece']:.4f} aurc={cal['aurc']:.4f} "
            f"p99={lat['p99_ms']:.3f}ms"
        )
    print(f"registros nuevos={added} / medidos={len(records)} ({PROTOCOL.version})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
