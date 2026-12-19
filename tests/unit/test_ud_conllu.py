# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Tests unitarios para el lector CoNLL-U UD y extractores sintácticos."""

from __future__ import annotations

from pathlib import Path

import pytest

from ncl.core import DialogueItemStatus
from ncl.linguistics import (
    extract_action_frames_ud,
    extract_negation_scopes_ud,
    parse_conllu_sentences,
)

pytestmark = pytest.mark.unit

SAMPLE_CONLLU = """# text = María no envía el informe a Juan.
1\tMaría\tMaría\tPROPN\t_\t_\t3\tnsubj\t_\t_
2\tno\tno\tADV\t_\t_\t3\tadvmod\t_\t_
3\tenvía\tenviar\tVERB\t_\t_\t0\troot\t_\t_
4\tel\tel\tDET\t_\t_\t5\tdet\t_\t_
5\tinforme\tinforme\tNOUN\t_\t_\t3\tobj\t_\t_
6\ta\ta\tADP\t_\t_\t7\tcase\t_\t_
7\tJuan\tJuan\tPROPN\t_\t_\t3\tiobj\t_\t_
8\t.\t.\tPUNCT\t_\t_\t3\tpunct\t_\t_

"""


def test_parse_conllu_negation_scope_and_action_frame(tmp_path: Path) -> None:
    conllu = tmp_path / "mini.conllu"
    conllu.write_text(SAMPLE_CONLLU, encoding="utf-8")

    results = list(parse_conllu_sentences(conllu))
    assert len(results) == 1
    res = results[0]
    assert len(res.tokens) == 8

    scopes = extract_negation_scopes_ud(res)
    assert len(scopes) == 1
    assert scopes[0].trigger_lemma == "no"
    assert scopes[0].head_text == "envía"
    assert "informe" in scopes[0].scope_text

    actions = extract_action_frames_ud(res)
    assert len(actions) == 1
    act = actions[0]
    assert act.action_type == "enviar"
    assert act.actor == "María"
    assert act.object == "el informe"
    assert act.recipient == "a Juan"
    assert act.status == DialogueItemStatus.REJECTED


def test_ancora_style_obl_arg_and_obl_agent_roles(tmp_path: Path) -> None:
    conllu = tmp_path / "ancora_style.conllu"
    conllu.write_text(
        "\n".join(
            [
                "# text = Fue enviado por María a Juan.",
                "1\tFue\tser\tAUX\t_\t_\t2\taux:pass\t_\t_",
                "2\tenviado\tenviar\tVERB\t_\t_\t0\troot\t_\t_",
                "3\tpor\tpor\tADP\t_\t_\t4\tcase\t_\t_",
                "4\tMaría\tMaría\tPROPN\t_\t_\t2\tobl:agent\t_\t_",
                "5\ta\ta\tADP\t_\t_\t6\tcase\t_\t_",
                "6\tJuan\tJuan\tPROPN\t_\t_\t2\tobl:arg\t_\t_",
                "7\t.\t.\tPUNCT\t_\t_\t2\tpunct\t_\t_",
                "",
                "",
            ]
        ),
        encoding="utf-8",
    )
    results = list(parse_conllu_sentences(conllu))
    actions = extract_action_frames_ud(results[0])
    assert len(actions) == 1
    assert actions[0].actor == "por María"
    assert actions[0].recipient == "a Juan"
