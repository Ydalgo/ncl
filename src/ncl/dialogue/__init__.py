# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Estado conversacional simbólico y ciclo de vida de compromisos para NCL.
"""

from .state import DialogueSlotRecord, DialogueState, SymbolicDialogueStateManager

__all__ = [
    "DialogueSlotRecord",
    "DialogueState",
    "SymbolicDialogueStateManager",
]
