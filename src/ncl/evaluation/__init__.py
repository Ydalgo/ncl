# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Evaluación y protocolo de medición congelado (NCL-EVAL).
"""

from .protocol import (
    LEDGER_PATH,
    PROTOCOL,
    PROTOCOL_VERSION,
    BlindSplitAccessError,
    ProtocolConfig,
    append_many_to_ledger,
    append_to_ledger,
    area_under_risk_coverage,
    bootstrap_ci,
    build_record,
    calibration_block,
    classification_metrics,
    code_fingerprint,
    comparable,
    environment_fingerprint,
    load_ledger,
    measure_batch_throughput,
    measure_latency,
    measure_python_heap_peak,
    measure_training,
    protocol_fingerprint,
    record_identity,
    sha256_file,
    sha256_json,
    slice_block,
)

__all__ = [
    "LEDGER_PATH",
    "PROTOCOL",
    "PROTOCOL_VERSION",
    "BlindSplitAccessError",
    "ProtocolConfig",
    "append_many_to_ledger",
    "append_to_ledger",
    "area_under_risk_coverage",
    "bootstrap_ci",
    "build_record",
    "calibration_block",
    "classification_metrics",
    "code_fingerprint",
    "comparable",
    "environment_fingerprint",
    "load_ledger",
    "measure_batch_throughput",
    "measure_latency",
    "measure_python_heap_peak",
    "measure_training",
    "protocol_fingerprint",
    "record_identity",
    "sha256_file",
    "sha256_json",
    "slice_block",
]
