#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Suite oficial de medición bajo el protocolo congelado NCL-EVAL.

Ejecuta todas las mediciones estándar disponibles y las registra en el
historial append-only ``experiments/HISTORIAL_MEDICIONES.jsonl``; después
regenera ``experiments/HISTORIAL_MEDICIONES.md``.

- E001: TF-IDF + LogReg / LinearSVM sobre ``semantic_v0.2`` (val, test, transfer).
  Nunca mide ``blind``.
- E002: alcance de negación y temporal vs. condicional (batería diagnóstica).
- E004: estado conversacional multiturno (escenarios diagnósticos).

Es idempotente: si código, datos y protocolo no cambian, no duplica registros.

Uso::

    python scripts/run_measurements.py
    python scripts/run_measurements.py --only E002 E004
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path
from typing import Any

SUITE_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SUITE_REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import eval_e002_negation as e002  # noqa: E402
import eval_e004_dialogue_state as e004  # noqa: E402
from eval_semantic_v02 import DEFAULT_DATA_DIR, load_split  # noqa: E402

from ncl.core import UtteranceAnalysis  # noqa: E402
from ncl.dialogue import SymbolicDialogueStateManager  # noqa: E402
from ncl.evaluation import (  # noqa: E402
    LEDGER_PATH,
    PROTOCOL,
    append_to_ledger,
    build_record,
    load_ledger,
    measure_batch_throughput,
    measure_latency,
    measure_python_heap_peak,
    measure_training,
    sha256_file,
    sha256_json,
)
from ncl.linguistics import analyze_negation_scope  # noqa: E402
from ncl.models.baseline import (  # noqa: E402
    BaselineConfig,
    TFIDFBaseline,
    detect_negation,
    rule_based_analysis,
)

HISTORY_MARKDOWN = SUITE_REPO_ROOT / "experiments" / "HISTORIAL_MEDICIONES.md"
E001_MEASURED_SPLITS = ("val", "test", "transfer")


def _semantic_v02_slices(rows: list[dict[str, Any]]) -> dict[str, list[bool]]:
    """Subconjuntos por fenómeno estándar del dataset semántico."""
    return {
        "has_negation": [bool(r.get("has_negation")) for r in rows],
        "no_negation": [not r.get("has_negation") for r in rows],
        "condition_non_direct": [r.get("condition_type") != "direct" for r in rows],
        "condition_si": [r.get("condition_type") == "conditional_si" for r in rows],
        "condition_aunque": [r.get("condition_type") == "conditional_aunque" for r in rows],
        "indirect": [r.get("condition_type") == "indirect" for r in rows],
        "has_modality": [bool(r.get("modalities")) for r in rows],
        "has_references": [bool(r.get("references")) for r in rows],
        "ambiguous": [bool(r.get("is_ambiguous")) for r in rows],
        "litotes": [r.get("negation_type") == "litotes" for r in rows],
    }


def _save_load_metrics(model: TFIDFBaseline) -> tuple[int, float]:
    import time as _time  # noqa: PLC0415

    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "model.pkl"
        model.save(path)
        size = path.stat().st_size
        start = _time.perf_counter()
        TFIDFBaseline.load(path)
        load_ms = (_time.perf_counter() - start) * 1000.0
        return size, round(load_ms, 4)


def measure_e001(data_dir: Path) -> list[dict[str, Any]]:
    """E001: baselines lineales sobre semantic_v0.2."""
    train_path = data_dir / "train" / "data.jsonl"
    if not train_path.exists():
        print(f"[E001] omitido: no existe {train_path} (dataset local no generado)")
        return []

    @__import__("dataclasses").dataclass
    class _Example:
        text: str
        intent_group: str

    train_rows = load_split(data_dir, "train")
    train_examples = [_Example(r["text"], r["intent_group"]) for r in train_rows]
    records: list[dict[str, Any]] = []
    for system_id, classifier in (("tfidf_logreg", "logreg"), ("tfidf_svm", "svm")):
        config = BaselineConfig(classifier=classifier, calibrate=True)
        model = TFIDFBaseline(config)
        _, train_stats = measure_training(lambda m=model: m.fit(train_examples, label_key="intent_group"))
        size, load_ms = _save_load_metrics(model)
        for split in E001_MEASURED_SPLITS:
            rows = load_split(data_dir, split)
            texts = [r["text"] for r in rows]
            preds = model.predict(texts)
            efficiency = {
                "training": train_stats,
                "load_time_ms": load_ms,
                "latency": measure_latency(model.predict_single, texts),
                "batch": measure_batch_throughput(model.predict, texts),
                "python_heap_peak_bytes": measure_python_heap_peak(lambda t=texts: model.predict(t)),
                "artifact_size_bytes": size,
            }
            records.append(
                build_record(
                    experiment_id="E001",
                    task="intent_group",
                    system_id=system_id,
                    dataset_id="semantic_v0.2",
                    split=split,
                    dataset_sha256=sha256_file(data_dir / split / "data.jsonl"),
                    gold=[r["intent_group"] for r in rows],
                    pred=[p["label"] for p in preds],
                    confidences=[float(p["confidence"]) for p in preds],
                    slices=_semantic_v02_slices(rows),
                    efficiency=efficiency,
                    context={
                        "train_sha256": sha256_file(train_path),
                        "n_train": len(train_rows),
                        "config": {k: list(v) if isinstance(v, tuple) else v
                                   for k, v in config.__dict__.items()},
                    },
                )
            )
    return records


def measure_e002() -> list[dict[str, Any]]:
    """E002: negación (alcance) y temporal vs. condicional."""
    cases = e002.ADVERSARIAL_CASES
    cases_sha = sha256_json(cases)
    texts = [c["text"] for c in cases]
    gold_main = [bool(c["negates_main"]) for c in cases]
    slices = {f"type:{t}": [c["type"] == t for c in cases] for t in sorted({c["type"] for c in cases})}

    def scope_main(text: str) -> bool:
        return any(s.negates_main_action for s in analyze_negation_scope(text))

    def scope_type(text: str) -> str:
        spans = analyze_negation_scope(text)
        return spans[0].negation_type.value if spans else "none"

    def regex_main(text: str) -> bool:
        return bool(detect_negation(text)[0])

    records = [
        build_record(
            experiment_id="E002",
            task="negates_main_action",
            system_id=system_id,
            dataset_id="e002_negation_diagnostic",
            split="diagnostic",
            dataset_sha256=cases_sha,
            gold=gold_main,
            pred=[fn(t) for t in texts],
            slices=slices,
            efficiency={"latency": measure_latency(fn, texts)},
        )
        for system_id, fn in (("regex_boolean", regex_main), ("negation_scope_v0.1", scope_main))
    ]
    records.append(
        build_record(
            experiment_id="E002",
            task="negation_type",
            system_id="negation_scope_v0.1",
            dataset_id="e002_negation_diagnostic",
            split="diagnostic",
            dataset_sha256=cases_sha,
            gold=[c["type"] for c in cases],
            pred=[scope_type(t) for t in texts],
            efficiency={"latency": measure_latency(scope_type, texts)},
        )
    )

    tc_cases = e002.TEMPORAL_VS_CONDITIONAL_CASES

    def tc_label(text: str) -> str:
        res = rule_based_analysis(text)
        return f"cond={bool(res['has_condition'])}|temp={bool(res['has_temporal'])}"

    records.append(
        build_record(
            experiment_id="E002",
            task="temporal_vs_conditional",
            system_id="rules_es_v0.1",
            dataset_id="e002_temporal_conditional_diagnostic",
            split="diagnostic",
            dataset_sha256=sha256_json(tc_cases),
            gold=[f"cond={c['is_condition']}|temp={c['is_temporal']}" for c in tc_cases],
            pred=[tc_label(c["text"]) for c in tc_cases],
            efficiency={"latency": measure_latency(tc_label, [c["text"] for c in tc_cases])},
        )
    )
    return records


def measure_e004() -> list[dict[str, Any]]:
    """E004: estado conversacional multiturno."""
    summary = e004.run_benchmark(repeats=1)
    all_turns = [t for s in e004.SCENARIOS for t in s["turns"]]

    def one_turn(text: str) -> None:
        SymbolicDialogueStateManager().update(UtteranceAnalysis(text=text))

    return [
        build_record(
            experiment_id="E004",
            task="dialogue_scenario_pass",
            system_id="symbolic_dialogue_v0.1",
            dataset_id="e004_dialogue_diagnostic",
            split="diagnostic",
            dataset_sha256=sha256_json(e004.SCENARIOS),
            gold=["pass"] * len(summary["scenarios"]),
            pred=["pass" if s["passed"] else "fail" for s in summary["scenarios"]],
            efficiency={"latency": measure_latency(one_turn, all_turns)},
        )
    ]


def _fmt_ci(value: float | None, ci: list[float] | None) -> str:
    if value is None:
        return "-"
    if not ci:
        return f"{value:.4f}"
    return f"{value:.4f} [{ci[0]:.4f}, {ci[1]:.4f}]"


def render_history(records: list[dict[str, Any]]) -> str:
    """Genera la tabla histórica agrupada por (experimento, tarea, dataset, split)."""
    lines = [
        "# Historial de mediciones NCL",
        "",
        f"> Generado por `scripts/run_measurements.py` desde `experiments/HISTORIAL_MEDICIONES.jsonl`."
        f" Protocolo vigente: `{PROTOCOL.version}`.",
        "",
        "Solo son comparables directamente las filas con el mismo protocolo y el mismo",
        "hash de dataset. IC al 95 % por bootstrap pareado con semilla fija.",
        "",
    ]
    groups: dict[tuple[str, str, str, str], list[dict[str, Any]]] = {}
    for rec in records:
        key = (rec["experiment_id"], rec["task"], rec["dataset"]["id"], rec["dataset"]["split"])
        groups.setdefault(key, []).append(rec)

    for (exp, task, ds, split), recs in sorted(groups.items()):
        lines += [
            f"## {exp} · `{task}` · `{ds}` / `{split}`",
            "",
            "| Fecha (UTC) | Sistema | Protocolo | Dataset SHA | Código SHA | n | "
            "Accuracy [IC95] | Macro-F1 [IC95] | MCC | ECE | AURC | Train (ms) | P99 (ms) |",
            "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
        ]
        for rec in sorted(recs, key=lambda r: r["timestamp_utc"]):
            m = rec["metrics"]
            cal = rec.get("calibration") or {}
            eff = rec.get("efficiency") or {}
            lat = eff.get("latency") or {}
            trn = eff.get("training") or {}
            mcc = f"{m['mcc']:.4f}" if "mcc" in m else "-"
            ece = f"{cal['ece']:.4f}" if "ece" in cal else "-"
            aurc = f"{cal['aurc']:.4f}" if "aurc" in cal else "-"
            train_ms = f"{trn['train_wall_ms']:.1f}" if "train_wall_ms" in trn else "-"
            p99 = f"{lat['p99_ms']:.4f}" if "p99_ms" in lat else "-"
            lines.append(
                f"| {rec['timestamp_utc'][:19]} | `{rec['system_id']}` | {rec['protocol_version']} | "
                f"`{rec['dataset']['sha256'][:12]}` | `{rec['code']['code_sha256'][:12]}` | "
                f"{m['n']} | {_fmt_ci(m['accuracy'], m.get('accuracy_ci95'))} | "
                f"{_fmt_ci(m['macro_f1'], m.get('macro_f1_ci95'))} | {mcc} | {ece} | {aurc} | {train_ms} | {p99} |"
            )
        lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", nargs="*", choices=["E001", "E002", "E004"])
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--force", action="store_true", help="Registrar aunque sea duplicado")
    args = parser.parse_args(argv)

    selected = set(args.only or ["E001", "E002", "E004"])
    records: list[dict[str, Any]] = []
    if "E001" in selected:
        records += measure_e001(args.data_dir)
    if "E002" in selected:
        records += measure_e002()
    if "E004" in selected:
        records += measure_e004()

    added = sum(append_to_ledger(r, LEDGER_PATH, force=args.force) for r in records)
    HISTORY_MARKDOWN.write_text(render_history(load_ledger(LEDGER_PATH)), encoding="utf-8", newline="\n")
    for rec in records:
        m = rec["metrics"]
        print(
            f"{rec['experiment_id']} {rec['task']} {rec['system_id']} "
            f"{rec['dataset']['split']}: acc={m['accuracy']:.4f} {m['accuracy_ci95']} "
            f"macroF1={m['macro_f1']:.4f}"
        )
    print(f"registros nuevos={added} / medidos={len(records)} -> {LEDGER_PATH.name}")
    print(json.dumps({"protocol": PROTOCOL.version}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
