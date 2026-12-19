#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Benchmark offline ONNX INT8 con modelos ya presentes en la caché local de HF.

Compara bajo ``NCL-EVAL-1.1`` (CPU-first, sin PyTorch ni descargas):
1. ``all-MiniLM-L6-v2`` (``onnx/model_quint8_avx2.onnx``, ~22 MB):
   - ``minilm_onnx_int8_logreg``
   - ``minilm_onnx_int8_logreg_ling_plus``
2. ``mDeBERTa-v3-base-mnli-xnli`` (``onnx/model_quantized.onnx``, ~323 MB):
   - ``mdeberta_xnli_onnx_int8_zeroshot`` sobre ``E002`` (``negates_main_action``,
     cero ejemplos de entrenamiento).

Nunca accede a ``blind``.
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

ONNX_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ONNX_REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import eval_e002_negation as e002  # noqa: E402
from eval_semantic_v02 import DEFAULT_DATA_DIR, load_split  # noqa: E402
from run_measurements import (  # noqa: E402
    HISTORY_MARKDOWN,
    _semantic_v02_slices,
    render_history,
)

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
    sha256_json,
)
from ncl.linguistics import LINGUISTIC_FEATURE_NAMES, extract_linguistic_matrix  # noqa: E402


def _find_snapshot(model_folder: str, required_rel: tuple[str, ...]) -> Path | None:
    cache_root = Path(os.environ.get("HF_HOME", Path.home() / ".cache" / "huggingface"))
    snapshots = cache_root / "hub" / model_folder / "snapshots"
    if not snapshots.exists():
        return None
    for candidate in sorted(snapshots.iterdir()):
        if all((candidate / rel).exists() for rel in required_rel):
            return candidate
    return None


class ONNXMiniLMEncoder:
    """Bi-encoder MiniLM en CPU usando ONNX Runtime INT8 + ``tokenizers``."""

    def __init__(self, snapshot_dir: Path) -> None:
        import onnxruntime as ort  # noqa: PLC0415
        from tokenizers import Tokenizer  # noqa: PLC0415

        model_path = snapshot_dir / "onnx" / "model_quint8_avx2.onnx"
        tok_path = snapshot_dir / "tokenizer.json"
        start = time.perf_counter()
        self.tokenizer = Tokenizer.from_file(str(tok_path))
        self.tokenizer.enable_padding()
        self.tokenizer.enable_truncation(max_length=128)
        self.session = ort.InferenceSession(str(model_path), providers=["CPUExecutionProvider"])
        self.input_names = {inp.name for inp in self.session.get_inputs()}
        self.load_time_ms = round((time.perf_counter() - start) * 1000.0, 2)
        self.artifact_size_bytes = model_path.stat().st_size + tok_path.stat().st_size

    def encode(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.zeros((0, 384), dtype=np.float32)
        encoded = self.tokenizer.encode_batch(texts)
        input_ids = np.asarray([e.ids for e in encoded], dtype=np.int64)
        attention_mask = np.asarray([e.attention_mask for e in encoded], dtype=np.int64)
        feed: dict[str, np.ndarray] = {
            "input_ids": input_ids,
            "attention_mask": attention_mask,
        }
        if "token_type_ids" in self.input_names:
            feed["token_type_ids"] = np.zeros_like(input_ids, dtype=np.int64)
        last_hidden = self.session.run(None, feed)[0]
        mask = attention_mask[:, :, None].astype(np.float32)
        pooled = (last_hidden * mask).sum(axis=1) / np.clip(mask.sum(axis=1), 1e-8, None)
        norms = np.linalg.norm(pooled, axis=1, keepdims=True)
        return pooled / np.clip(norms, 1e-8, None)

    def encode_one(self, text: str) -> np.ndarray:
        return self.encode([text])[0]


def run_minilm(data_dir: Path = DEFAULT_DATA_DIR) -> list[dict[str, Any]]:
    snap = _find_snapshot(
        "models--sentence-transformers--all-MiniLM-L6-v2",
        ("onnx/model_quint8_avx2.onnx", "tokenizer.json"),
    )
    if snap is None:
        print("[MiniLM] omitido: modelo no encontrado en caché local")
        return []
    train_path = data_dir / "train" / "data.jsonl"
    if not train_path.exists():
        print(f"[MiniLM] omitido: no existe {train_path}")
        return []

    enc = ONNXMiniLMEncoder(snap)
    print(
        f"[MiniLM INT8] size={enc.artifact_size_bytes / (1024 * 1024):.1f}MB "
        f"load={enc.load_time_ms:.1f}ms"
    )
    splits_data = {sp: load_split(data_dir, sp) for sp in ("train", "val", "test", "transfer")}
    split_texts = {sp: [r["text"] for r in rows] for sp, rows in splits_data.items()}
    split_embs = {sp: enc.encode(txts) for sp, txts in split_texts.items()}
    split_ling = {sp: extract_linguistic_matrix(txts) for sp, txts in split_texts.items()}

    train_labels = [r["intent_group"] for r in splits_data["train"]]
    classes = sorted(set(train_labels))
    label_to_id = {lbl: i for i, lbl in enumerate(classes)}
    y_train = np.asarray([label_to_id[lbl] for lbl in train_labels], dtype=int)

    records: list[dict[str, Any]] = []
    for use_ling in (False, True):
        sys_id = "minilm_onnx_int8_logreg_ling_plus" if use_ling else "minilm_onnx_int8_logreg"
        scaler = StandardScaler()

        def build_x(sp: str, *, fit: bool = False) -> np.ndarray:
            mat = split_embs[sp] if not use_ling else np.hstack([split_embs[sp], split_ling[sp]])
            return scaler.fit_transform(mat) if fit else scaler.transform(mat)

        clf = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42)
        _, train_stats = measure_training(lambda: clf.fit(build_x("train", fit=True), y_train))

        for split in ("val", "test", "transfer"):
            rows = splits_data[split]
            texts = split_texts[split]
            probs = clf.predict_proba(build_x(split))
            pred_idx = np.argmax(probs, axis=1)
            preds = [classes[int(i)] for i in pred_idx]
            confs = [float(probs[i, int(idx)]) for i, idx in enumerate(pred_idx)]

            def predict_one(t: str, *, _use_ling=use_ling, _scaler=scaler, _clf=clf) -> np.ndarray:
                emb = enc.encode_one(t).reshape(1, -1)
                if _use_ling:
                    emb = np.hstack([emb, extract_linguistic_matrix([t])])
                return _clf.predict_proba(_scaler.transform(emb))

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
                    efficiency={
                        "training": train_stats,
                        "load_time_ms": enc.load_time_ms,
                        "artifact_size_bytes": enc.artifact_size_bytes,
                        "latency": measure_latency(predict_one, texts),
                        "batch": measure_batch_throughput(enc.encode, texts),
                    },
                    context={
                        "model": "sentence-transformers/all-MiniLM-L6-v2",
                        "quantization": "quint8_avx2_onnx",
                        "use_linguistic_features": use_ling,
                        "n_linguistic_features": len(LINGUISTIC_FEATURE_NAMES) if use_ling else 0,
                    },
                )
            )
    return records


def run_mdeberta_nli_e002() -> list[dict[str, Any]]:
    import json  # noqa: PLC0415

    import onnxruntime as ort  # noqa: PLC0415
    from tokenizers import Tokenizer  # noqa: PLC0415

    snap = _find_snapshot(
        "models--MoritzLaurer--mDeBERTa-v3-base-mnli-xnli",
        ("onnx/model_quantized.onnx", "tokenizer.json", "config.json"),
    )
    if snap is None:
        print("[mDeBERTa NLI] omitido: modelo no encontrado en caché local")
        return []

    model_path = snap / "onnx" / "model_quantized.onnx"
    tok_path = snap / "tokenizer.json"
    cfg = json.loads((snap / "config.json").read_text(encoding="utf-8"))
    id2label = {int(k): v.lower() for k, v in cfg["id2label"].items()}
    entail_id = next(i for i, lbl in id2label.items() if "entail" in lbl)

    start = time.perf_counter()
    tokenizer = Tokenizer.from_file(str(tok_path))
    tokenizer.enable_truncation(max_length=128)
    session = ort.InferenceSession(str(model_path), providers=["CPUExecutionProvider"])
    input_names = {inp.name for inp in session.get_inputs()}
    load_ms = round((time.perf_counter() - start) * 1000.0, 2)
    size_bytes = model_path.stat().st_size + tok_path.stat().st_size
    print(f"[mDeBERTa NLI INT8] size={size_bytes / (1024 * 1024):.1f}MB load={load_ms:.1f}ms")

    hypothesis = "El hablante prohíbe, rechaza o niega realizar la acción principal."

    def entail_prob(premise: str) -> float:
        enc = tokenizer.encode(premise, hypothesis)
        feed: dict[str, np.ndarray] = {
            "input_ids": np.asarray([enc.ids], dtype=np.int64),
            "attention_mask": np.asarray([enc.attention_mask], dtype=np.int64),
        }
        if "token_type_ids" in input_names:
            feed["token_type_ids"] = np.asarray([enc.type_ids], dtype=np.int64)
        logits = session.run(None, feed)[0][0]
        shifted = logits - logits.max()
        probs = np.exp(shifted) / np.exp(shifted).sum()
        return float(probs[entail_id])

    cases = e002.ADVERSARIAL_CASES
    texts = [c["text"] for c in cases]
    gold = [bool(c["negates_main"]) for c in cases]
    lat_samples: list[float] = []
    probs_entail: list[float] = []
    for t in texts:
        t0 = time.perf_counter()
        probs_entail.append(entail_prob(t))
        lat_samples.append((time.perf_counter() - t0) * 1000.0)
    preds = [p >= 0.5 for p in probs_entail]
    confs = [p if pred else (1.0 - p) for p, pred in zip(probs_entail, preds, strict=True)]
    arr = np.asarray(lat_samples, dtype=float)
    slices = {f"type:{t}": [c["type"] == t for c in cases] for t in sorted({c["type"] for c in cases})}

    return [
        build_record(
            experiment_id="E002",
            task="negates_main_action",
            system_id="mdeberta_xnli_onnx_int8_zeroshot",
            dataset_id="e002_negation_diagnostic",
            split="diagnostic",
            dataset_sha256=sha256_json(cases),
            gold=gold,
            pred=preds,
            confidences=confs,
            slices=slices,
            efficiency={
                "load_time_ms": load_ms,
                "artifact_size_bytes": size_bytes,
                "latency": {
                    "warmup": 0,
                    "repeats": len(lat_samples),
                    "mean_ms": round(float(arr.mean()), 4),
                    "p50_ms": round(float(np.percentile(arr, 50)), 4),
                    "p95_ms": round(float(np.percentile(arr, 95)), 4),
                    "p99_ms": round(float(np.percentile(arr, 99)), 4),
                },
            },
            context={
                "model": "MoritzLaurer/mDeBERTa-v3-base-mnli-xnli",
                "quantization": "int8_onnx",
                "hypothesis": hypothesis,
                "zero_shot": True,
            },
        )
    ]


def main() -> int:
    records = run_minilm() + run_mdeberta_nli_e002()
    added = sum(append_to_ledger(r, LEDGER_PATH) for r in records)
    HISTORY_MARKDOWN.write_text(
        render_history(load_ledger(LEDGER_PATH)), encoding="utf-8", newline="\n"
    )
    for rec in records:
        m = rec["metrics"]
        cal = rec.get("calibration") or {}
        lat = (rec.get("efficiency") or {}).get("latency") or {}
        print(
            f"{rec['experiment_id']} {rec['system_id']} {rec['dataset']['split']}: "
            f"acc={m['accuracy']:.4f} macroF1={m['macro_f1']:.4f} "
            f"mcc={m['mcc']:.4f} ece={cal.get('ece')} p99={lat.get('p99_ms')}ms"
        )
    print(f"registros nuevos={added} / medidos={len(records)} ({PROTOCOL.version})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
