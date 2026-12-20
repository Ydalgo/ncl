#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Frankenstein v12 — Mapa definitivo de la **Mesa de Expertos** en ``semantic_v0.2``:
1. Matriz de especialización por clase (``intent_group``) y fenómeno lingüístico.
2. Matriz de correlación de errores (*double-fault rate*).
3. Evaluación del Crítico/Validador de errores (``AUROC`` para predecir fallos).
4. Curva de aprendizaje (25 %, 50 %, 75 %, 100 % de ``train``).
5. Prueba de estrés ortográfico (sin tildes y con 1 errata determinista).

Sin textos crudos en Git y sin acceder jamás a ``blind``.
"""

from __future__ import annotations

import json
import sys
import time
import unicodedata
from pathlib import Path
from typing import Any

import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, roc_auc_score
from sklearn.naive_bayes import ComplementNB
from sklearn.preprocessing import StandardScaler

V12_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(V12_REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_a0_plus import HybridTFIDFLinguisticModel  # noqa: E402
from eval_cached_onnx import ONNXMiniLMEncoder, _find_snapshot  # noqa: E402
from eval_a2_model2vec import LocalModel2VecEncoder, find_cached_potion_dir  # noqa: E402
from eval_semantic_v02 import DEFAULT_DATA_DIR, load_split  # noqa: E402
from run_measurements import _semantic_v02_slices  # noqa: E402

from ncl.bayesian import apply_beta_calibration, apply_temperature_scaling, fit_beta_calibration, fit_temperature_scaling  # noqa: E402
from ncl.composition import dempster_shafer_pool, run_policy_cascade  # noqa: E402
from ncl.information_theory import predictive_entropy, top2_margin  # noqa: E402
from ncl.linguistics import extract_linguistic_matrix  # noqa: E402
from ncl.optimization import RegularizedMahalanobisClassifier, sparse_group_lasso_weights  # noqa: E402

V12_DIR = V12_REPO_ROOT / "experiments" / "FRK_V12_BOARD"
EMB_CACHE_NPZ = V12_REPO_ROOT / "datos" / "embeddings_v02.npz"


def _strip_accents(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def _inject_typo(text: str) -> str:
    words = text.split()
    out: list[str] = []
    for w in words:
        if len(w) >= 6 and w.isalpha():
            mid = len(w) // 2
            w = w[:mid] + w[mid + 1] + w[mid] + w[mid + 2 :]
        out.append(w)
    return " ".join(out)


def _safe_auc(y_err: np.ndarray, score: np.ndarray) -> float:
    if len(set(y_err.tolist())) < 2:
        return 0.5
    return round(float(roc_auc_score(y_err, score)), 4)


def _dempster_conflict_per_row(prob_list: list[np.ndarray]) -> np.ndarray:
    eps = 1e-12
    n, n_cls = prob_list[0].shape
    log_c = float(np.log(max(n_cls, 2)))
    m_cls = np.zeros((n, n_cls), dtype=float)
    m_omega = np.ones(n, dtype=float)
    total_k = np.zeros(n, dtype=float)
    for idx, raw in enumerate(prob_list):
        p = np.clip(np.asarray(raw, dtype=float), eps, 1.0)
        p = p / p.sum(axis=1, keepdims=True)
        u = np.clip(-np.sum(p * np.log(p), axis=1) / log_c, 0.0, 0.99)
        b_cls = (1.0 - u)[:, None] * p
        if idx == 0:
            m_cls, m_omega = b_cls, u
            continue
        new_cls = m_cls * b_cls + m_cls * u[:, None] + m_omega[:, None] * b_cls
        new_omega = m_omega * u
        norm = new_cls.sum(axis=1) + new_omega
        total_k += np.clip(1.0 - norm, 0.0, 1.0)
        safe = np.clip(norm, eps, None)
        m_cls = new_cls / safe[:, None]
        m_omega = new_omega / safe
    return total_k / max(len(prob_list) - 1, 1)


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

    ling = {sp: extract_linguistic_matrix(texts[sp]) for sp in splits}
    cached = np.load(EMB_CACHE_NPZ)
    mlm = {sp: cached[f"mlm_{sp}"] for sp in ("train", "val", "test", "transfer")}
    m2v = {sp: cached[f"m2v_{sp}"] for sp in ("train", "val", "test", "transfer")}

    # --- Entrenar la Mesa de Expertos (8 familias distintas) ---
    sgl_groups = (range(0, 7), range(7, 13), range(13, 20), range(20, ling["train"].shape[1]))
    sgl_w = sparse_group_lasso_weights(ling["train"], y_train, sgl_groups, lam_group=0.05, lam_l1=0.02)
    word_vec = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5).vectorizer
    xw_tr = word_vec.fit_transform(texts["train"])
    x_sgl_tr = hstack([xw_tr, csr_matrix(ling["train"] * (sgl_w * 0.8))]).tocsr()
    clf_sgl = LogisticRegression(max_iter=1000, C=2.0, class_weight="balanced", random_state=42).fit(x_sgl_tr, y_train)
    t_sgl = fit_temperature_scaling(clf_sgl.predict_proba(hstack([word_vec.transform(texts["val"]), csr_matrix(ling["val"] * (sgl_w * 0.8))]).tocsr()), y_val)

    cvec = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True)
    xc_tr = cvec.fit_transform(texts["train"])
    clf_char = LogisticRegression(max_iter=1000, C=2.0, class_weight="balanced", random_state=42).fit(xc_tr, y_train)

    clf_cnb = ComplementNB(alpha=0.5).fit(hstack([xw_tr, csr_matrix(ling["train"] * 0.5)]).tocsr(), y_train)
    clf_et = ExtraTreesClassifier(n_estimators=200, class_weight="balanced", random_state=42, n_jobs=1).fit(hstack([xw_tr, csr_matrix(ling["train"] * 0.5)]).tocsr(), y_train)

    sc_mlm = StandardScaler().fit(mlm["train"])
    mhl = RegularizedMahalanobisClassifier(mode="oas").fit(sc_mlm.transform(mlm["train"]), y_train)
    bp_mhl = fit_beta_calibration(mhl.predict_proba(sc_mlm.transform(mlm["val"])), y_val)
    lda_mlm = LinearDiscriminantAnalysis(solver="lsqr", shrinkage=0.5).fit(sc_mlm.transform(mlm["train"]), y_train)

    sc_m2v = StandardScaler().fit(m2v["train"])
    lr_m2v = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(sc_m2v.transform(m2v["train"]), y_train)
    en_m2v = LogisticRegression(l1_ratio=0.5, solver="saga", C=1.0, max_iter=600, class_weight="balanced", random_state=42).fit(sc_m2v.transform(m2v["train"]), y_train)

    board_test: dict[str, np.ndarray] = {
        "a0+_sgl": apply_temperature_scaling(clf_sgl.predict_proba(hstack([word_vec.transform(texts["test"]), csr_matrix(ling["test"] * (sgl_w * 0.8))]).tocsr()), t_sgl),
        "char_wb": clf_char.predict_proba(cvec.transform(texts["test"])),
        "comp_nb": clf_cnb.predict_proba(hstack([word_vec.transform(texts["test"]), csr_matrix(ling["test"] * 0.5)]).tocsr()),
        "extratrees": clf_et.predict_proba(hstack([word_vec.transform(texts["test"]), csr_matrix(ling["test"] * 0.5)]).tocsr()),
        "mlm_mahal": apply_beta_calibration(mhl.predict_proba(sc_mlm.transform(mlm["test"])), bp_mhl),
        "mlm_lda": lda_mlm.predict_proba(sc_mlm.transform(mlm["test"])),
        "m2v_lr": lr_m2v.predict_proba(sc_m2v.transform(m2v["test"])),
        "m2v_en": en_m2v.predict_proba(sc_m2v.transform(m2v["test"])),
    }

    # --- 1) Matriz de especialización por clase y fenómeno ---
    per_class_f1: dict[str, dict[str, float]] = {}
    class_winners: list[dict[str, Any]] = []
    for c_idx, cls_name in enumerate(classes):
        support = int(np.sum(y_test == c_idx))
        if support == 0:
            continue
        scores: dict[str, float] = {}
        for m_name, probs in board_test.items():
            pred = np.argmax(probs, axis=1)
            scores[m_name] = round(float(f1_score(y_test == c_idx, pred == c_idx, zero_division=0)), 3)
        per_class_f1[cls_name] = scores
        best_val = max(scores.values())
        winners = [k for k, v in scores.items() if v == best_val]
        class_winners.append({"class": cls_name, "support": support, "best_f1": best_val, "winners": winners})

    slices = _semantic_v02_slices(splits["test"])
    slice_scores: dict[str, dict[str, float]] = {}
    for sl_name, mask_seq in slices.items():
        mask = np.asarray(mask_seq, dtype=bool)
        if int(mask.sum()) < 3:
            continue
        slice_scores[sl_name] = {}
        for m_name, probs in board_test.items():
            pred = np.argmax(probs[mask], axis=1)
            slice_scores[sl_name][m_name] = round(float(f1_score(y_test[mask], pred, average="macro", zero_division=0)), 3)

    # --- 2) Double-fault rate (pares que fallan en frases DISTINTAS) ---
    preds = {m: np.argmax(p, axis=1) for m, p in board_test.items()}
    names = list(board_test.keys())
    double_faults: list[dict[str, Any]] = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            ea = preds[a] != y_test
            eb = preds[b] != y_test
            df_rate = float(np.mean(ea & eb))
            only_one = float(np.mean(ea ^ eb))
            double_faults.append({"pair": f"{a} + {b}", "double_fault_pct": round(100.0 * df_rate, 1), "disagree_err_pct": round(100.0 * only_one, 1)})
    double_faults.sort(key=lambda x: (x["double_fault_pct"], -x["disagree_err_pct"]))

    # --- 3) Crítico / Validador de errores (AUROC para detectar fallo) ---
    p_2stage = run_policy_cascade([board_test["a0+_sgl"], board_test["m2v_lr"]], policy="entropy", threshold=0.70)[0]
    y_err_2s = (np.argmax(p_2stage, axis=1) != y_test).astype(int)
    y_err_m2v = (preds["m2v_lr"] != y_test).astype(int)
    demp_trio = [board_test["a0+_sgl"], board_test["mlm_mahal"], board_test["m2v_lr"]]
    p_demp, _ = dempster_shafer_pool(demp_trio)
    k_conflict = _dempster_conflict_per_row(demp_trio)
    ood_min = mhl.squared_distances(sc_mlm.transform(mlm["test"])).min(axis=1)
    top_stack = np.stack([preds[m] for m in names], axis=0)
    board_disagree = np.array([1.0 - (np.max(np.bincount(top_stack[:, i])) / len(names)) for i in range(len(y_test))])

    critic_rows = [
        {"signal": "1 - max_prob(dempster)", "auroc_err_2stage": _safe_auc(y_err_2s, 1.0 - p_demp.max(axis=1)), "auroc_err_m2v": _safe_auc(y_err_m2v, 1.0 - p_demp.max(axis=1))},
        {"signal": "entropy(dempster)", "auroc_err_2stage": _safe_auc(y_err_2s, predictive_entropy(p_demp)), "auroc_err_m2v": _safe_auc(y_err_m2v, predictive_entropy(p_demp))},
        {"signal": "1 - margin(dempster)", "auroc_err_2stage": _safe_auc(y_err_2s, 1.0 - top2_margin(p_demp)), "auroc_err_m2v": _safe_auc(y_err_m2v, 1.0 - top2_margin(p_demp))},
        {"signal": "dempster_conflict_K", "auroc_err_2stage": _safe_auc(y_err_2s, k_conflict), "auroc_err_m2v": _safe_auc(y_err_m2v, k_conflict)},
        {"signal": "board_disagreement (8)", "auroc_err_2stage": _safe_auc(y_err_2s, board_disagree), "auroc_err_m2v": _safe_auc(y_err_m2v, board_disagree)},
        {"signal": "mahalanobis_OOD_dist", "auroc_err_2stage": _safe_auc(y_err_2s, ood_min), "auroc_err_m2v": _safe_auc(y_err_m2v, ood_min)},
        {"signal": "entropy(2stage)", "auroc_err_2stage": _safe_auc(y_err_2s, predictive_entropy(p_2stage)), "auroc_err_m2v": _safe_auc(y_err_m2v, predictive_entropy(p_2stage))},
    ]
    critic_rows.sort(key=lambda x: x["auroc_err_2stage"], reverse=True)

    # --- 4) Curva de aprendizaje (25 %, 50 %, 75 %, 100 % de train) ---
    rng = np.random.default_rng(42)
    lc_rows: list[dict[str, Any]] = []
    for frac in (0.25, 0.50, 0.75, 1.00):
        idx_list: list[int] = []
        for c_idx in range(len(classes)):
            c_rows = np.where(y_train == c_idx)[0]
            take = max(1, int(round(len(c_rows) * frac)))
            idx_list.extend(rng.choice(c_rows, size=min(take, len(c_rows)), replace=False).tolist())
        sel = np.asarray(sorted(idx_list), dtype=int)
        y_sub = y_train[sel]

        # a0+
        v_s = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5).vectorizer
        xt_s = hstack([v_s.fit_transform([texts["train"][i] for i in sel]), csr_matrix(ling["train"][sel] * 0.5)]).tocsr()
        c_a0 = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(xt_s, y_sub)
        f1_a0 = float(f1_score(y_test, c_a0.predict(hstack([v_s.transform(texts["test"]), csr_matrix(ling["test"] * 0.5)]).tocsr()), average="macro", zero_division=0))

        # model2vec--logreg
        sc_s = StandardScaler().fit(m2v["train"][sel])
        c_m2v = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(sc_s.transform(m2v["train"][sel]), y_sub)
        f1_m2v = float(f1_score(y_test, c_m2v.predict(sc_s.transform(m2v["test"])), average="macro", zero_division=0))

        # minilm--mahal_oas
        sc_m = StandardScaler().fit(mlm["train"][sel])
        c_mh = RegularizedMahalanobisClassifier(mode="oas").fit(sc_m.transform(mlm["train"][sel]), y_sub)
        f1_mh = float(f1_score(y_test, np.argmax(c_mh.predict_proba(sc_m.transform(mlm["test"])), axis=1), average="macro", zero_division=0))

        lc_rows.append({"frac_pct": int(frac * 100), "n_train": int(len(sel)), "a0+_f1": round(f1_a0, 4), "m2v_lr_f1": round(f1_m2v, 4), "mlm_mahal_f1": round(f1_mh, 4)})

    # --- 5) Estrés ortográfico (sin tildes + erratas) ---
    enc_mlm = ONNXMiniLMEncoder(_find_snapshot("models--sentence-transformers--all-MiniLM-L6-v2", ("onnx/model_quint8_avx2.onnx", "tokenizer.json")))
    enc_m2v = LocalModel2VecEncoder(find_cached_potion_dir())
    stress_rows: list[dict[str, Any]] = []
    for cond_name, fn in (("limpio", lambda t: t), ("sin_tildes", _strip_accents), ("sin_tildes+errata", lambda t: _inject_typo(_strip_accents(t)))):
        t_mod = [fn(t) for t in texts["test"]]
        l_mod = extract_linguistic_matrix(t_mod)
        m2v_mod = enc_m2v.encode(t_mod)
        mlm_mod = enc_mlm.encode(t_mod)
        f_sgl = float(f1_score(y_test, clf_sgl.predict(hstack([word_vec.transform(t_mod), csr_matrix(l_mod * (sgl_w * 0.8))]).tocsr()), average="macro", zero_division=0))
        f_char = float(f1_score(y_test, clf_char.predict(cvec.transform(t_mod)), average="macro", zero_division=0))
        f_m2v = float(f1_score(y_test, lr_m2v.predict(sc_m2v.transform(m2v_mod)), average="macro", zero_division=0))
        f_mlm = float(f1_score(y_test, np.argmax(mhl.predict_proba(sc_mlm.transform(mlm_mod)), axis=1), average="macro", zero_division=0))
        stress_rows.append({"condition": cond_name, "a0+_sgl": round(f_sgl, 4), "char_wb": round(f_char, 4), "m2v_lr": round(f_m2v, 4), "mlm_mahal": round(f_mlm, 4)})

    elapsed_s = time.perf_counter() - t0
    V12_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "elapsed_s": round(elapsed_s, 2),
        "class_winners": class_winners,
        "slice_scores": slice_scores,
        "top_complementary_pairs": double_faults[:10],
        "critic_auroc": critic_rows,
        "learning_curve": lc_rows,
        "stress_test": stress_rows,
    }
    (V12_DIR / "summary.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8", newline="\n")

    lines = [
        "# Frankenstein v12 — Mapa de la **Mesa de Expertos** (`semantic_v0.2`)",
        "",
        f"> Tiempo total: **{elapsed_s:.1f} s**. Guía base para diseñar `semantic_v0.3` y asignar roles a cada experto.",
        "",
        "## 1. ¿En qué es mejor cada experto? (por clase en `test`)",
        "",
        "| Clase (`intent_group`) | Soporte | Mejor F1 | Ganadores |",
        "|---|---:|---:|---|",
    ]
    for cw in class_winners:
        lines.append(f"| `{cw['class']}` | {cw['support']} | **{cw['best_f1']:.3f}** | {', '.join(f'`{w}`' for w in cw['winners'][:4])} |")

    lines.extend(["", "## 2. Rendimiento por fenómeno lingüístico (`Macro-F1` en `test`)", "", "| Fenómeno | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)])
    for sl_name, scs in slice_scores.items():
        lines.append(f"| `{sl_name}` | " + " | ".join(f"{scs[m]:.3f}" for m in names) + " |")

    lines.extend(["", "## 3. Mejores parejas complementarias (*menor double-fault rate*)", "", "| Pareja | Ambos fallan (%) | Solo uno falla (%) |", "|---|---:|---:|"])
    for df in double_faults[:8]:
        lines.append(f"| `{df['pair']}` | **{df['double_fault_pct']:.1f}%** | {df['disagree_err_pct']:.1f}% |")

    lines.extend(["", "## 4. Evaluación del Crítico / Validador de Errores (`AUROC`)", "", "| Señal del Crítico | AUROC fallo `2stage` | AUROC fallo `m2v_lr` |", "|---|---:|---:|"])
    for cr in critic_rows:
        lines.append(f"| `{cr['signal']}` | **{cr['auroc_err_2stage']:.4f}** | **{cr['auroc_err_m2v']:.4f}** |")

    lines.extend(["", "## 5. Curva de aprendizaje (¿cuánto crecen con más datos?)", "", "| % `train` | n | `a0+` F1 | `m2v_lr` F1 | `mlm_mahal` F1 |", "|---:|---:|---:|---:|---:|"])
    for lc in lc_rows:
        lines.append(f"| {lc['frac_pct']}% | {lc['n_train']} | {lc['a0+_f1']:.4f} | **{lc['m2v_lr_f1']:.4f}** | {lc['mlm_mahal_f1']:.4f} |")

    lines.extend(["", "## 6. Prueba de estrés ortográfico (sin tildes y con erratas)", "", "| Condición | `a0+_sgl` | `char_wb` | `m2v_lr` | `mlm_mahal` |", "|---|---:|---:|---:|---:|"])
    for sr in stress_rows:
        lines.append(f"| `{sr['condition']}` | {sr['a0+_sgl']:.4f} | **{sr['char_wb']:.4f}** | {sr['m2v_lr']:.4f} | {sr['mlm_mahal']:.4f} |")
    lines.append("")

    (V12_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"FRK_V12 elapsed={elapsed_s:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
