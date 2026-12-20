#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Frankenstein v6: evaluación 100 % offline de ``laya-multilingual-onnx-int4``
(mmBERT-base 322M, cuantizado a 4 bits, 240.6 MB con tokenizador).

Nota honesta sobre ``gliclass-small-v1.0``: su snapshot local contiene
``onnx/model-int8-quantized.onnx`` (174.1 MB, DeBERTa-v3-small 128k), pero NO
tiene ``tokenizer.json`` en caché y no es compatible con el tokenizador
multilingüe 250k de ``mDeBERTa-v3-base``, por lo que se reporta como bloqueado
offline sin descargas ni aproximaciones falsas.

Flujo:
1. Evalúa ``laya_int4--zeroshot`` **solo primero** (baseline puro en
   ``NCL-EVAL-1.1`` + SQLite) y ``laya_int4--zeroshot+ts`` (calibrado en ``val``).
2. Guarda las matrices de probabilidad en ``datos/laya_probs_v02.npz`` (local,
   gitignored) para reutilizarlas en milisegundos en futuras batidoras.
3. Mete ``laya_int4--zeroshot+ts`` en la batidora con nuestros campeones
   (``tfidf+ling26--logreg+ts``, ``minilm_int8--cos_proto``, ``minilm_int8--lda``,
   ``model2vec--logreg``, ``tfidf+ling26--comp_nb``) usando permutaciones completas.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import onnxruntime as ort
from scipy.sparse import csr_matrix, hstack
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.naive_bayes import ComplementNB
from sklearn.preprocessing import StandardScaler
from tokenizers import Tokenizer

V6_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(V6_REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_a0_plus import HybridTFIDFLinguisticModel  # noqa: E402
from eval_a2_model2vec import LocalModel2VecEncoder, find_cached_potion_dir  # noqa: E402
from eval_cached_onnx import ONNXMiniLMEncoder, _find_snapshot  # noqa: E402
from eval_frk3_permutations import _dispatch_topology  # noqa: E402
from eval_semantic_v02 import DEFAULT_DATA_DIR, load_split  # noqa: E402
from run_measurements import (  # noqa: E402
    HISTORY_MARKDOWN,
    _semantic_v02_slices,
    render_history,
)

from ncl.bayesian import apply_temperature_scaling, fit_temperature_scaling  # noqa: E402
from ncl.composition import (  # noqa: E402
    DEFAULT_DB_PATH,
    CosinePrototypeClassifier,
    ResultsDB,
    compute_hybrid_metrics,
    dempster_shafer_pool,
    generate_topology_recipes,
    log_opinion_pool,
)
from ncl.evaluation import (  # noqa: E402
    LEDGER_PATH,
    PROTOCOL,
    append_many_to_ledger,
    build_record,
    load_ledger,
    sha256_file,
)
from ncl.linguistics import extract_linguistic_matrix  # noqa: E402

V6_DIR = V6_REPO_ROOT / "experiments" / "FRK_V6_LAYA"
LAYA_CACHE_NPZ = V6_REPO_ROOT / "datos" / "laya_probs_v02.npz"
LAYA_SIZE_MB = 240.6

INTENT_DESCRIPTIONS: dict[str, str] = {
    "aceptar": "aceptar o estar de acuerdo con una propuesta",
    "autorizar": "autorizar o dar permiso para hacer algo",
    "corregir": "corregir o rectificar una instruccion previa",
    "delegar": "delegar o encargar la tarea a otra persona",
    "evaluar": "evaluar, opinar o valorar un resultado",
    "expresar_deseo": "expresar un deseo o preferencia personal",
    "informar": "informar o comunicar un dato o hecho",
    "ordenar": "dar una orden directa o imperativa",
    "posponer": "posponer o aplazar algo para mas tarde",
    "preguntar": "hacer una pregunta para pedir informacion",
    "prohibir": "prohibir o impedir que se haga algo",
    "rechazar": "rechazar o negarse a hacer una propuesta",
    "solicitar": "solicitar o pedir algo con cortesia",
    "sugerir": "sugerir o proponer una alternativa o idea",
}


class LocalLayaInt4Classifier:
    """Wrapper offline de ``laya-multilingual-onnx-int4`` sin dependencias extra."""

    def __init__(self, snapshot_dir: Path) -> None:
        self.snapshot_dir = snapshot_dir
        t0 = time.perf_counter()
        self.tokenizer = Tokenizer.from_file(str(snapshot_dir / "tokenizer" / "tokenizer.json"))
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 4
        self.session = ort.InferenceSession(
            str(snapshot_dir / "laya-multilingual-int4-blk32.onnx"),
            sess_options=opts,
            providers=["CPUExecutionProvider"],
        )
        self.load_time_ms = (time.perf_counter() - t0) * 1000.0
        self.bos_id = int(self.tokenizer.token_to_id("<bos>"))
        self.eos_id = int(self.tokenizer.token_to_id("<eos>"))
        self.sep_id = int(self.tokenizer.token_to_id("<end_of_turn>"))
        self.q_ids = self.tokenizer.encode(
            "¿Qué intención comunicativa expresa el mensaje del usuario?",
            add_special_tokens=False,
        ).ids

    def predict_one(self, text: str, classes: list[str]) -> tuple[np.ndarray, float]:
        t0 = time.perf_counter()
        s_ids = self.tokenizer.encode(text, add_special_tokens=False).ids
        ids = [self.bos_id] + s_ids + [self.eos_id] + self.q_ids
        marker_pos: list[int] = []
        for cls in classes:
            marker_pos.append(len(ids))
            ids.append(self.sep_id)
            desc = INTENT_DESCRIPTIONS.get(cls, cls.replace("_", " "))
            ids.extend(self.tokenizer.encode(f"{cls}: {desc}", add_special_tokens=False).ids)
        ids.append(self.eos_id)

        arr_ids = np.asarray([ids], dtype=np.int64)
        logits, _ = self.session.run(
            None,
            {
                "input_ids": arr_ids,
                "attention_mask": np.ones_like(arr_ids, dtype=np.int64),
                "marker_pos": np.asarray([marker_pos], dtype=np.int64),
                "marker_mask": np.ones((1, len(marker_pos)), dtype=bool),
                "qtype": np.asarray([0], dtype=np.int64),
            },
        )
        row = np.asarray(logits[0], dtype=np.float64)
        shifted = row - row.max()
        exp_s = np.exp(shifted)
        probs = exp_s / np.clip(exp_s.sum(), 1e-12, None)
        return probs, (time.perf_counter() - t0) * 1000.0

    def predict_proba(self, texts: list[str], classes: list[str]) -> tuple[np.ndarray, list[float]]:
        probs_list: list[np.ndarray] = []
        lats: list[float] = []
        for txt in texts:
            p, ms = self.predict_one(txt, classes)
            probs_list.append(p)
            lats.append(ms)
        return np.vstack(probs_list), lats


def _rec_v6(  # noqa: PLR0913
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
    efficiency_extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    pred_idx = np.argmax(probs, axis=1)
    gold = [r["intent_group"] for r in rows]
    preds = [classes[int(i)] for i in pred_idx]
    confs = [float(probs[i, int(idx)]) for i, idx in enumerate(pred_idx)]
    f1 = float(f1_score(gold, preds, average="macro", zero_division=0))
    hyb = compute_hybrid_metrics(f1, constituent_f1s, constituent_probs, approx_size_mb=size_mb)
    eff: dict[str, Any] = {"approx_total_size_mb": round(size_mb, 2)}
    if efficiency_extra:
        eff.update(efficiency_extra)
    return build_record(
        experiment_id="FRK6",
        task="intent_group",
        system_id=sys_id,
        dataset_id="semantic_v0.2",
        split=split,
        dataset_sha256=sha256_file(data_dir / split / "data.jsonl"),
        gold=gold,
        pred=preds,
        confidences=confs,
        slices=_semantic_v02_slices(rows),
        efficiency=eff,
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

    # --- 1) LAYA INT4 (carga caché local si existe, si no corre inferencia offline) ---
    laya_probs: dict[str, np.ndarray] = {}
    laya_load_ms = 0.0
    laya_lat_stats: dict[str, float] = {}
    if LAYA_CACHE_NPZ.exists():
        cached = np.load(LAYA_CACHE_NPZ)
        for sp in ("val", "test", "transfer"):
            laya_probs[sp] = cached[sp]
        laya_load_ms = float(cached["load_time_ms"])
        laya_lat_stats = {
            "p50_ms": float(cached["p50_ms"]),
            "p95_ms": float(cached["p95_ms"]),
            "p99_ms": float(cached["p99_ms"]),
        }
    else:
        snap = _find_snapshot(
            "models--androidli--laya-multilingual-onnx-int4",
            ("laya-multilingual-int4-blk32.onnx", "tokenizer/tokenizer.json"),
        )
        laya = LocalLayaInt4Classifier(snap.parent if snap.name == "tokenizer" else snap)
        laya_load_ms = laya.load_time_ms
        all_lats: list[float] = []
        for sp in ("val", "test", "transfer"):
            probs_sp, lats_sp = laya.predict_proba(texts[sp], classes)
            laya_probs[sp] = probs_sp
            if sp == "test":
                all_lats = lats_sp
        p50, p95, p99 = np.percentile(np.asarray(all_lats, dtype=float), [50, 95, 99])
        laya_lat_stats = {"p50_ms": float(p50), "p95_ms": float(p95), "p99_ms": float(p99)}
        LAYA_CACHE_NPZ.parent.mkdir(parents=True, exist_ok=True)
        np.savez(
            LAYA_CACHE_NPZ,
            val=laya_probs["val"],
            test=laya_probs["test"],
            transfer=laya_probs["transfer"],
            load_time_ms=laya_load_ms,
            p50_ms=laya_lat_stats["p50_ms"],
            p95_ms=laya_lat_stats["p95_ms"],
            p99_ms=laya_lat_stats["p99_ms"],
        )

    t_laya = fit_temperature_scaling(laya_probs["val"], y_val)
    laya_ts_probs = {sp: apply_temperature_scaling(laya_probs[sp], t_laya) for sp in ("val", "test", "transfer")}

    # --- 2) Piezas campeonas previas ---
    ling = {sp: extract_linguistic_matrix(texts[sp]) for sp in splits}
    enc_mlm = ONNXMiniLMEncoder(
        _find_snapshot(
            "models--sentence-transformers--all-MiniLM-L6-v2",
            ("onnx/model_quint8_avx2.onnx", "tokenizer.json"),
        )
    )
    enc_m2v = LocalModel2VecEncoder(find_cached_potion_dir())
    mlm = {sp: enc_mlm.encode(texts[sp]) for sp in splits}
    m2v = {sp: enc_m2v.encode(texts[sp]) for sp in splits}

    pieces: dict[str, tuple[dict[str, np.ndarray], float]] = {
        "laya_int4--zeroshot": (laya_probs, LAYA_SIZE_MB),
        "laya_int4--zeroshot+ts": (laya_ts_probs, LAYA_SIZE_MB),
    }

    a0p = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5)
    a0p.fit(texts["train"], train_labels)
    t_a0p = fit_temperature_scaling(a0p.clf.predict_proba(a0p._transform(texts["val"], fit=False)), y_val)
    pieces["tfidf+ling26--logreg+ts"] = (
        {sp: apply_temperature_scaling(a0p.clf.predict_proba(a0p._transform(texts[sp], fit=False)), t_a0p) for sp in ("val", "test", "transfer")},
        0.8,
    )

    cnb_vec = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5).vectorizer
    x_tr_nb = hstack([cnb_vec.fit_transform(texts["train"]), csr_matrix(ling["train"] * 0.5)]).tocsr()
    cnb = ComplementNB(alpha=0.5).fit(x_tr_nb, y_train)
    pieces["tfidf+ling26--comp_nb"] = (
        {sp: cnb.predict_proba(hstack([cnb_vec.transform(texts[sp]), csr_matrix(ling[sp] * 0.5)]).tocsr()) for sp in ("val", "test", "transfer")},
        0.8,
    )

    sc_mlm = StandardScaler().fit(mlm["train"])
    lda_mlm = LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto").fit(sc_mlm.transform(mlm["train"]), y_train)
    pieces["minilm_int8--lda"] = (
        {sp: lda_mlm.predict_proba(sc_mlm.transform(mlm[sp])) for sp in ("val", "test", "transfer")},
        22.4,
    )
    proto_mlm = CosinePrototypeClassifier(temperature=10.0).fit(mlm["train"], y_train)
    pieces["minilm_int8--cos_proto"] = (
        {sp: proto_mlm.predict_proba(mlm[sp]) for sp in ("val", "test", "transfer")},
        22.4,
    )
    sc_m2v = StandardScaler().fit(m2v["train"])
    lr_m2v = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(sc_m2v.transform(m2v["train"]), y_train)
    pieces["model2vec--logreg"] = (
        {sp: lr_m2v.predict_proba(sc_m2v.transform(m2v[sp])) for sp in ("val", "test", "transfer")},
        506.4,
    )

    single_f1: dict[str, dict[str, float]] = {}
    records: list[dict[str, Any]] = []
    laya_eff = {
        "load_time_ms": round(laya_load_ms, 2),
        **{k: round(v, 2) for k, v in laya_lat_stats.items()},
    }
    for name, (pmap, sz) in pieces.items():
        single_f1[name] = {}
        for sp in ("test", "transfer"):
            gold = [r["intent_group"] for r in splits[sp]]
            pred = [classes[int(i)] for i in np.argmax(pmap[sp], axis=1)]
            single_f1[name][sp] = float(f1_score(gold, pred, average="macro", zero_division=0))
            if name in ("laya_int4--zeroshot", "laya_int4--zeroshot+ts"):
                records.append(_rec_v6(name, sp, splits[sp], data_dir, classes, pmap[sp], sz, [], [], efficiency_extra=laya_eff))

    # --- 3) BATIDORA V6: Laya INT4 + campeones previos (permutaciones completas) ---
    laya_trios = (
        ("tfidf+ling26--logreg+ts", "laya_int4--zeroshot+ts", "model2vec--logreg"),
        ("tfidf+ling26--logreg+ts", "minilm_int8--cos_proto", "laya_int4--zeroshot+ts"),
        ("tfidf+ling26--logreg+ts", "minilm_int8--lda", "laya_int4--zeroshot+ts"),
        ("minilm_int8--cos_proto", "model2vec--logreg", "laya_int4--zeroshot+ts"),
        ("tfidf+ling26--comp_nb", "minilm_int8--lda", "laya_int4--zeroshot+ts"),
    )
    for trio in laya_trios:
        total_mb = sum(pieces[n][1] for n in trio)
        for sp in ("test", "transfer"):
            seq = [pieces[n][0][sp] for n in trio]
            f1s = [single_f1[n][sp] for n in trio]
            records.append(_rec_v6(f"logpool({','.join(trio)})", sp, splits[sp], data_dir, classes, log_opinion_pool(seq), total_mb, f1s, seq, fusion_name="logpool"))
            ds_p, _ = dempster_shafer_pool(seq)
            records.append(_rec_v6(f"dempster({','.join(trio)})", sp, splits[sp], data_dir, classes, ds_p, total_mb, f1s, seq, fusion_name="dempster_shafer"))
        for rec_spec in generate_topology_recipes(trio, min_k=3, max_k=3):
            names = rec_spec.encoders
            topology = str(rec_spec.params["topology"])
            for sp in ("test", "transfer"):
                seq = [pieces[n][0][sp] for n in names]
                f1s = [single_f1[n][sp] for n in names]
                sys_id, out_probs = _dispatch_topology(topology, rec_spec.params, seq, names)
                records.append(_rec_v6(sys_id, sp, splits[sp], data_dir, classes, out_probs, total_mb, f1s, seq, fusion_name=topology))

    with ResultsDB(DEFAULT_DB_PATH) as db:
        db_added = sum(db.upsert_record(r) for r in records)
        db_total = db.count()
    ledger_added = append_many_to_ledger(records, LEDGER_PATH)
    HISTORY_MARKDOWN.write_text(render_history(load_ledger(LEDGER_PATH)), encoding="utf-8", newline="\n")
    elapsed_s = time.perf_counter() - t0

    pure_rows = [r for r in records if r["system_id"].startswith("laya_int4--") and r["dataset"]["split"] in ("test", "transfer")]
    top_test = sorted([r for r in records if r["dataset"]["split"] == "test"], key=lambda r: (r["metrics"]["macro_f1"], -r["calibration"]["aurc"]), reverse=True)[:15]
    top_transfer = sorted([r for r in records if r["dataset"]["split"] == "transfer"], key=lambda r: (r["metrics"]["macro_f1"], -r["calibration"]["aurc"]), reverse=True)[:10]

    lines = [
        "# Frankenstein v6 — `laya-multilingual-onnx-int4` (mmBERT-base 4-bit) (`NCL-EVAL-1.1`)",
        "",
        f"> Tamaño real: **240,6 MB**. Carga en frío: **{laya_load_ms:.0f} ms**. Latencia `test`: P50 **{laya_lat_stats['p50_ms']:.1f} ms** · P95 **{laya_lat_stats['p95_ms']:.1f} ms** · P99 **{laya_lat_stats['p99_ms']:.1f} ms**. Temperatura `val`: **{t_laya:.3f}**. Tiempo total script: **{elapsed_s:.1f} s**. Total SQLite: **{db_total}**.",
        "",
        "> **Nota honesta sobre `gliclass-small-v1.0`:** su snapshot local contiene el ONNX INT8 (174,1 MB, vocab DeBERTa-v3-small 128k), pero carece de `tokenizer.json` en caché, por lo que queda bloqueado en modo 100 % offline.",
        "",
        "## 1. Baseline puro de `laya-multilingual-onnx-int4`",
        "",
        "| Modelo puro | Split | Acc | Macro-F1 | MCC | ECE | AURC |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in pure_rows:
        m, c = r["metrics"], r["calibration"]
        lines.append(f"| `{r['system_id']}` | `{r['dataset']['split']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | {m['mcc']:.4f} | {c['ece']:.4f} | {c['aurc']:.4f} |")
    lines.extend(["", "## 2. Top 15 en `test` (con Laya INT4 en la batidora)", "", "| # | Receta / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |", "|---|---|---|---|---|---|---|---|"])
    for i, r in enumerate(top_test, 1):
        m, c, h = r["metrics"], r["calibration"], r["context"]["hybrid_metrics"]
        lines.append(f"| {i} | `{r['system_id']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | {m['mcc']:.4f} | {c['ece']:.4f} | {c['aurc']:.4f} | {h['synergy_gain_f1']:+.4f} |")
    lines.extend(["", "## 3. Top 10 en `transfer`", "", "| # | Receta / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |", "|---|---|---|---|---|---|---|---|"])
    for i, r in enumerate(top_transfer, 1):
        m, c, h = r["metrics"], r["calibration"], r["context"]["hybrid_metrics"]
        lines.append(f"| {i} | `{r['system_id']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | {m['mcc']:.4f} | {c['ece']:.4f} | {c['aurc']:.4f} | {h['synergy_gain_f1']:+.4f} |")
    lines.append("")

    V6_DIR.mkdir(parents=True, exist_ok=True)
    (V6_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    (V6_DIR / "summary.json").write_text(
        json.dumps({"protocol": PROTOCOL.version, "elapsed_s": round(elapsed_s, 2), "measured": len(records), "db_added": db_added, "db_total": db_total, "ledger_added": ledger_added, "laya_temperature_val": round(float(t_laya), 4), "laya_efficiency": laya_eff}, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"FRK_V6 elapsed={elapsed_s:.1f}s measured={len(records)} db_added={db_added} db_total={db_total} ledger_new={ledger_added} laya_p50={laya_lat_stats['p50_ms']:.1f}ms")
    return 0


if __name__ == "__main__":
    sys.exit(main())
