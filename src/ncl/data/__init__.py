# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Datos: Cargadores, Particiones, Aumento.
"""

from .loaders import UtteranceExample, load_jsonl, load_dev_dataset, split_by_phenomena, split_by_conversation
from .splits import DataSplit, create_splits, verify_no_leakage, save_splits

__all__ = [
    "UtteranceExample",
    "load_jsonl",
    "load_dev_dataset",
    "split_by_phenomena",
    "split_by_conversation",
    "DataSplit",
    "create_splits",
    "verify_no_leakage",
    "save_splits",
]