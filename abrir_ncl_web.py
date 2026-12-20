#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Lanzador directo de **NCL Laboratory** (panel web local + revisión humana).

Uso desde la raíz del repositorio:
    python abrir_ncl_web.py
"""

from __future__ import annotations

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "scripts"))

import ncl_web_hub  # noqa: E402

if __name__ == "__main__":
    if "--abrir" not in sys.argv:
        sys.argv.append("--abrir")
    sys.exit(ncl_web_hub.main())
