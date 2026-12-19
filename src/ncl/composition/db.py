# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Base de datos SQLite local para resultados históricos e híbridos Frankenstein.

- Idempotente por ``(protocol_version, experiment_id, task, system_id, dataset_sha256, split, code_sha256)``.
- Permite **efecto retroactivo**: ``backfill_from_ledger()`` importa todos los
  registros previos de ``experiments/HISTORIAL_MEDICIONES.jsonl``.
- Guarda tanto métricas base (``NCL-EVAL-1.1``) como métricas específicas de
  híbridos (``synergy_gain_f1``, ``mean_pairwise_disagreement``, ``f1_per_log_mb``).
- Vive en ``datos/resultados_hibridos.db`` (excluida de Git por ``.gitignore``).
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from ncl.evaluation.protocol import PROJECT_ROOT

DEFAULT_DB_PATH = PROJECT_ROOT / "datos" / "resultados_hibridos.db"

_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    protocol_version TEXT NOT NULL,
    experiment_id TEXT NOT NULL,
    task TEXT NOT NULL,
    system_id TEXT NOT NULL,
    recipe_hash TEXT,
    dataset_id TEXT NOT NULL,
    split TEXT NOT NULL,
    dataset_sha256 TEXT NOT NULL,
    code_sha256 TEXT NOT NULL,
    timestamp_utc TEXT NOT NULL,
    n_examples INTEGER NOT NULL,
    accuracy REAL,
    macro_f1 REAL,
    balanced_accuracy REAL,
    mcc REAL,
    ece REAL,
    brier_top1 REAL,
    aurc REAL,
    train_wall_ms REAL,
    p99_ms REAL,
    approx_size_mb REAL,
    n_pieces INTEGER,
    fusion_mode TEXT,
    synergy_gain_f1 REAL,
    mean_pairwise_disagreement REAL,
    f1_per_log_mb REAL,
    conformal_coverage REAL,
    conformal_set_size REAL,
    raw_json TEXT NOT NULL,
    UNIQUE(protocol_version, experiment_id, task, system_id, dataset_sha256, split, code_sha256)
);
CREATE INDEX IF NOT EXISTS idx_runs_split_f1 ON runs(split, macro_f1 DESC);
CREATE INDEX IF NOT EXISTS idx_runs_system ON runs(system_id);
"""


class ResultsDB:
    """Almacén SQLite local e idempotente para métricas históricas e híbridos."""

    def __init__(self, db_path: Path = DEFAULT_DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self.db_path))
        self._conn.row_factory = sqlite3.Row
        self._conn.executescript(_SCHEMA_SQL)
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> ResultsDB:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def upsert_record(self, record: dict[str, Any]) -> bool:
        """Inserta o ignora un registro estándar ``NCL-EVAL``."""
        m = record.get("metrics") or {}
        cal = record.get("calibration") or {}
        eff = record.get("efficiency") or {}
        lat = eff.get("latency") or {}
        trn = eff.get("training") or {}
        ctx = record.get("context") or {}
        rec = ctx.get("recipe") or {}
        hyb = ctx.get("hybrid_metrics") or {}
        conf = ctx.get("conformal") or {}
        ds = record.get("dataset") or {}

        n_pieces = len(rec.get("encoders") or []) if rec else 1
        size_mb = eff.get("approx_total_size_mb")
        if size_mb is None and eff.get("artifact_size_bytes") is not None:
            size_mb = round(float(eff["artifact_size_bytes"]) / (1024 * 1024), 3)

        cur = self._conn.execute(
            """
            INSERT OR IGNORE INTO runs (
                protocol_version, experiment_id, task, system_id, recipe_hash,
                dataset_id, split, dataset_sha256, code_sha256, timestamp_utc,
                n_examples, accuracy, macro_f1, balanced_accuracy, mcc,
                ece, brier_top1, aurc, train_wall_ms, p99_ms, approx_size_mb,
                n_pieces, fusion_mode, synergy_gain_f1,
                mean_pairwise_disagreement, f1_per_log_mb,
                conformal_coverage, conformal_set_size, raw_json
            ) VALUES (
                ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?,
                ?, ?, ?,
                ?, ?,
                ?, ?, ?
            )
            """,
            (
                record["protocol_version"],
                record["experiment_id"],
                record["task"],
                record["system_id"],
                ctx.get("recipe_hash"),
                ds["id"],
                ds["split"],
                ds["sha256"],
                record["code"]["code_sha256"],
                record["timestamp_utc"],
                int(m.get("n", 0)),
                m.get("accuracy"),
                m.get("macro_f1"),
                m.get("balanced_accuracy"),
                m.get("mcc"),
                cal.get("ece"),
                cal.get("brier_top1"),
                cal.get("aurc"),
                trn.get("train_wall_ms"),
                lat.get("p99_ms"),
                size_mb,
                n_pieces,
                rec.get("fusion"),
                hyb.get("synergy_gain_f1"),
                hyb.get("mean_pairwise_disagreement"),
                hyb.get("f1_per_log_mb"),
                conf.get("empirical_coverage"),
                conf.get("mean_set_size"),
                json.dumps(record, ensure_ascii=False, sort_keys=True),
            ),
        )
        self._conn.commit()
        return cur.rowcount > 0

    def backfill_from_ledger(self, ledger_path: Path) -> int:
        """Importa retroactivamente todos los registros desde el JSONL oficial."""
        if not ledger_path.exists():
            return 0
        added = 0
        for line in ledger_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            if self.upsert_record(json.loads(line)):
                added += 1
        return added

    def count(self) -> int:
        row = self._conn.execute("SELECT COUNT(*) FROM runs").fetchone()
        return int(row[0]) if row else 0

    def leaderboard(
        self,
        *,
        split: str = "test",
        task: str = "intent_group",
        protocol_version: str | None = "NCL-EVAL-1.1",
        limit: int = 20,
    ) -> list[dict[str, Any]]:
        """Devuelve el ranking ordenado por ``macro_f1 DESC, aurc ASC``."""
        clauses = ["split = ?", "task = ?"]
        params: list[Any] = [split, task]
        if protocol_version is not None:
            clauses.append("protocol_version = ?")
            params.append(protocol_version)
        params.append(limit)
        sql = (
            "SELECT system_id, experiment_id, protocol_version, approx_size_mb, "
            "n_pieces, fusion_mode, accuracy, macro_f1, mcc, ece, aurc, "
            "synergy_gain_f1, mean_pairwise_disagreement, f1_per_log_mb, "
            "conformal_coverage, conformal_set_size, p99_ms "
            f"FROM runs WHERE {' AND '.join(clauses)} "
            "ORDER BY macro_f1 DESC, COALESCE(aurc, 9.0) ASC LIMIT ?"
        )
        return [dict(row) for row in self._conn.execute(sql, params).fetchall()]
