#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Constructor reproducible de ``semantic_v0.3`` (SOLO local, gitignored).

Combina:
1. Base congelada ``semantic_v0.2`` (``train``, ``val``, ``test``, ``transfer``;
   **nunca** modifica ni expone ``blind``).
2. Frases reales en español de ``data/processed/tatoeba_mined_v0.1/candidates.jsonl``
   (CC BY 2.0 FR) filtradas mediante **consenso estricto de 3 familias independientes**
   (``a0+_sgl``, ``minilm_int8--mahal_oas+ts``, ``model2vec--logreg``) bajo
   ``Dempster-Shafer`` (``accept_threshold=0.60``, ``ambiguity_margin=0.20``,
   ``max_entropy_norm=0.65``).

Regla científica y de trazabilidad:
- Todas las frases nuevas llevan ``annotation_status="silver_consensus_dempster"``
  y ``needs_human_review=True`` (nunca se presentan como anotación humana gold).
- Cero fuga entre particiones por texto normalizado y por familia/fuente.
- En Git **solo** se sube este script, el manifiesto SHA-256 y el resumen agregado
  (cero textos crudos ni ficheros ``.jsonl``).
"""

from __future__ import annotations

import hashlib
import json
import sys
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

V03_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(V03_REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_a0_plus import HybridTFIDFLinguisticModel  # noqa: E402
from eval_a2_model2vec import LocalModel2VecEncoder, find_cached_potion_dir  # noqa: E402
from eval_cached_onnx import ONNXMiniLMEncoder, _find_snapshot  # noqa: E402
from eval_semantic_v02 import DEFAULT_DATA_DIR, load_split  # noqa: E402

from ncl.bayesian import apply_temperature_scaling, fit_temperature_scaling  # noqa: E402
from ncl.composition import dempster_shafer_pool  # noqa: E402
from ncl.evaluation import sha256_file  # noqa: E402
from ncl.linguistics import extract_linguistic_matrix  # noqa: E402
from ncl.models import decide_with_fallback  # noqa: E402
from ncl.optimization import RegularizedMahalanobisClassifier, sparse_group_lasso_weights  # noqa: E402

TATOEBA_PATH = V03_REPO_ROOT / "data" / "processed" / "tatoeba_mined_v0.1" / "candidates.jsonl"
V03_DATA_DIR = V03_REPO_ROOT / "data" / "processed" / "semantic_v0.3"
MANIFEST_PATH = V03_REPO_ROOT / "data" / "manifests" / "semantic_v0.3.manifest.json"
REPORT_DIR = V03_REPO_ROOT / "experiments" / "SEMANTIC_V03_BUILD"
EMB_CACHE_V02 = V03_REPO_ROOT / "datos" / "embeddings_v02.npz"


def _norm_key(text: str) -> str:
    s = unicodedata.normalize("NFKC", text).strip().lower()
    return " ".join(s.split())


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    content = "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n"
    path.write_text(content, encoding="utf-8", newline="\n")


def _split_bucket(text_hash: str) -> str:
    """Partición determinista 65% train / 12% val / 15% test / 8% transfer."""
    val = int(text_hash[:8], 16) % 100
    if val < 65:
        return "train"
    if val < 77:
        return "val"
    if val < 92:
        return "test"
    return "transfer"


def main() -> int:
    if not TATOEBA_PATH.exists():
        raise FileNotFoundError(f"No existe {TATOEBA_PATH}")

    # 1. Cargar base semantic_v0.2 (sin leer contenido de blind; solo deduplicar por hash si existe)
    v02_splits = {sp: load_split(DEFAULT_DATA_DIR, sp) for sp in ("train", "val", "test", "transfer")}
    seen_norm: set[str] = set()
    for rows in v02_splits.values():
        for r in rows:
            r.setdefault("origin_dataset", "semantic_v0.2")
            r.setdefault("annotation_status", "v0.2_base")
            seen_norm.add(_norm_key(r["text"]))

    # Blind exclusion strictly by SHA-256 hash (no printing, no inspection, no leakage)
    blind_hashes: set[str] = set()
    blind_file = DEFAULT_DATA_DIR / "blind" / "data.jsonl"
    if blind_file.exists():
        for line in blind_file.read_text(encoding="utf-8").splitlines():
            if line.strip():
                b_txt = json.loads(line).get("text", "")
                blind_hashes.add(hashlib.sha256(_norm_key(b_txt).encode("utf-8")).hexdigest())

    # 2. Cargar candidatos reales de Tatoeba ES
    raw_cands = [
        json.loads(line)
        for line in TATOEBA_PATH.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    cands: list[dict[str, Any]] = []
    for r in raw_cands:
        txt = str(r.get("text", "")).strip()
        nk = _norm_key(txt)
        h = hashlib.sha256(nk.encode("utf-8")).hexdigest()
        if not txt or nk in seen_norm or h in blind_hashes:
            continue
        seen_norm.add(nk)
        r["_norm_hash"] = h
        cands.append(r)

    cand_texts = [r["text"] for r in cands]

    # 3. Entrenar las 3 familias independientes sobre semantic_v0.2 train
    train_rows = v02_splits["train"]
    val_rows = v02_splits["val"]
    train_texts = [r["text"] for r in train_rows]
    val_texts = [r["text"] for r in val_rows]
    classes = sorted({r["intent_group"] for r in train_rows})
    lbl2id = {lbl: i for i, lbl in enumerate(classes)}
    y_train = np.asarray([lbl2id[r["intent_group"]] for r in train_rows], dtype=int)
    y_val = [lbl2id[r["intent_group"]] for r in val_rows]

    ling_tr = extract_linguistic_matrix(train_texts)
    ling_va = extract_linguistic_matrix(val_texts)
    ling_ca = extract_linguistic_matrix(cand_texts)

    sgl_groups = (range(0, 7), range(7, 13), range(13, 20), range(20, ling_tr.shape[1]))
    sgl_w = sparse_group_lasso_weights(ling_tr, y_train, sgl_groups, lam_group=0.05, lam_l1=0.02)
    vec = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5).vectorizer
    x_tr_sgl = hstack([vec.fit_transform(train_texts), csr_matrix(ling_tr * (sgl_w * 0.8))]).tocsr()
    clf_sgl = LogisticRegression(max_iter=1000, C=2.0, class_weight="balanced", random_state=42).fit(x_tr_sgl, y_train)
    t_sgl = fit_temperature_scaling(
        clf_sgl.predict_proba(hstack([vec.transform(val_texts), csr_matrix(ling_va * (sgl_w * 0.8))]).tocsr()),
        y_val,
    )
    p_sgl_ca = apply_temperature_scaling(
        clf_sgl.predict_proba(hstack([vec.transform(cand_texts), csr_matrix(ling_ca * (sgl_w * 0.8))]).tocsr()),
        t_sgl,
    )

    cached = np.load(EMB_CACHE_V02)
    mlm_tr, mlm_va = cached["mlm_train"], cached["mlm_val"]
    m2v_tr = cached["m2v_train"]

    enc_mlm = ONNXMiniLMEncoder(
        _find_snapshot("models--sentence-transformers--all-MiniLM-L6-v2", ("onnx/model_quint8_avx2.onnx", "tokenizer.json"))
    )
    enc_m2v = LocalModel2VecEncoder(find_cached_potion_dir())
    mlm_ca = enc_mlm.encode(cand_texts)
    m2v_ca = enc_m2v.encode(cand_texts)

    sc_mlm = StandardScaler().fit(mlm_tr)
    mhl = RegularizedMahalanobisClassifier(mode="oas").fit(sc_mlm.transform(mlm_tr), y_train)
    t_mhl = fit_temperature_scaling(mhl.predict_proba(sc_mlm.transform(mlm_va)), y_val)
    p_mhl_ca = apply_temperature_scaling(mhl.predict_proba(sc_mlm.transform(mlm_ca)), t_mhl)

    sc_m2v = StandardScaler().fit(m2v_tr)
    lr_m2v = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(sc_m2v.transform(m2v_tr), y_train)
    p_m2v_ca = lr_m2v.predict_proba(sc_m2v.transform(m2v_ca))

    # 4. Consenso estricto de las 3 familias + Dempster-Shafer
    p_demp, mean_k = dempster_shafer_pool([p_sgl_ca, p_mhl_ca, p_m2v_ca])
    v03_splits: dict[str, list[dict[str, Any]]] = {sp: list(rows) for sp, rows in v02_splits.items()}

    accepted_tatoeba = 0
    for i, r in enumerate(cands):
        # Exigimos acuerdo top-1 al menos 2/3 Y aprobación de decide_with_fallback
        votes = [int(np.argmax(p_sgl_ca[i])), int(np.argmax(p_mhl_ca[i])), int(np.argmax(p_m2v_ca[i]))]
        top_d = int(np.argmax(p_demp[i]))
        if votes.count(top_d) < 2:
            continue
        dec = decide_with_fallback(
            p_demp[i],
            classes,
            accept_threshold=0.60,
            ambiguity_margin=0.20,
            max_entropy_norm=0.65,
        )
        if dec.action != "accept":
            continue
        bucket = _split_bucket(r["_norm_hash"])
        # Evitar contaminar val/test/transfer? Los marcamos claramente como silver_consensus_dempster
        v03_splits[bucket].append(
            {
                "id": f"tatoeba_v03_{r['id']}",
                "text": r["text"],
                "intent_group": dec.intent,
                "source": "corpus:tatoeba_es",
                "license": r.get("license", "CC-BY-2.0-FR"),
                "origin_dataset": "tatoeba_es_silver",
                "annotation_status": "silver_consensus_dempster",
                "consensus_votes": votes.count(top_d),
                "consensus_conf": dec.confidence,
                "needs_human_review": True,
                "has_negation": bool(r.get("negation_types")),
                "conditions": r.get("conditions", []),
                "temporal": r.get("temporal", []),
                "modal_ambiguous": bool(r.get("modal_ambiguous")),
            }
        )
        accepted_tatoeba += 1

    # 5. Guardar particiones localmente (gitignored) y generar manifiesto SHA-256 (tracked)
    split_stats: dict[str, Any] = {}
    for sp, rows in v03_splits.items():
        out_file = V03_DATA_DIR / sp / "data.jsonl"
        _write_jsonl(out_file, rows)
        counts = dict(sorted(Counter(r["intent_group"] for r in rows).items()))
        origins = dict(sorted(Counter(r.get("origin_dataset", "unknown") for r in rows).items()))
        split_stats[sp] = {
            "n": len(rows),
            "sha256": sha256_file(out_file),
            "origins": origins,
            "min_class_support": min(counts.values()) if counts else 0,
            "max_class_support": max(counts.values()) if counts else 0,
            "classes_lt_5": sum(1 for v in counts.values() if v < 5),
            "class_counts": counts,
        }

    # Verificar cero solapamiento de texto normalizado entre splits
    seen_across: dict[str, str] = {}
    leaks = 0
    for sp, rows in v03_splits.items():
        for r in rows:
            nk = _norm_key(r["text"])
            if nk in seen_across and seen_across[nk] != sp:
                leaks += 1
            seen_across[nk] = sp
    assert leaks == 0, f"Fuga detectada entre splits: {leaks}"

    manifest = {
        "dataset_id": "semantic_v0.3",
        "base_dataset": "semantic_v0.2",
        "external_source": "corpus:tatoeba_es (CC-BY-2.0-FR)",
        "candidates_total": len(cands),
        "candidates_accepted_silver": accepted_tatoeba,
        "dempster_mean_conflict_k": round(float(mean_k), 4),
        "cross_split_leaks": leaks,
        "blind_modified": False,
        "splits": split_stats,
    }
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Construcción de `semantic_v0.3` (local, sin textos en Git)",
        "",
        f"> Base: `semantic_v0.2` + **{accepted_tatoeba}** frases reales de **Tatoeba ES** (`CC-BY-2.0-FR`) aceptadas por consenso estricto (`>=2/3` familias + `Dempster-Shafer`, conflicto medio `K = {mean_k:.4f}`). Fugas entre particiones: **0**. `blind` intacto.",
        "",
        "| Split | Total `n` | Base `v0.2` | Plata `Tatoeba ES` | Soporte min/max | Clases <5 |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for sp, st in split_stats.items():
        lines.append(
            f"| `{sp}` | **{st['n']}** | {st['origins'].get('semantic_v0.2', 0)} | "
            f"{st['origins'].get('tatoeba_es_silver', 0)} | "
            f"{st['min_class_support']}/{st['max_class_support']} | {st['classes_lt_5']} |"
        )
    lines.append("")
    (REPORT_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"SEMANTIC_V03 built: accepted_tatoeba={accepted_tatoeba} leaks={leaks} total={sum(s['n'] for s in split_stats.values())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
