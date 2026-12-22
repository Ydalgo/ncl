# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Analizador ligero de alcance de negación para español (NCL Micro / P002).

No sustituye un parser sintáctico completo, pero supera la detección booleana
de bolsa de palabras al distinguir:
- negación directa sobre el predicado principal;
- negación elevada / proposicional («No creo que debas ir»);
- negación aditiva no canceladora («No solo quiero hacerlo»);
- lítotes («No está mal»);
- negación de obligación vs. prohibición («No tienes que hacerlo»);
- pregunta negativa cortés («¿No podrías hacerlo?»);
- contraste / concesión con negación («No me convence, pero adelante»).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum


class NegationType(str, Enum):
    """Clasificación operativa del fenómeno de negación."""

    DIRECT = "direct"
    PROPOSITIONAL_RAISING = "propositional_raising"
    ADDITIVE_ONLY = "additive_only"
    LITOTES = "litotes"
    DEONTIC_NON_OBLIGATION = "deontic_non_obligation"
    INTERROGATIVE_POLITE = "interrogative_polite"
    CONTRASTIVE = "contrastive"
    IMPLICIT = "implicit"


@dataclass(frozen=True)
class NegationSpan:
    """Alcance de una negación con offsets exactos sobre el texto original."""

    trigger: str
    trigger_start: int
    trigger_end: int
    scope_text: str
    scope_start: int
    scope_end: int
    negation_type: NegationType
    negates_main_action: bool


_TRIGGER_RE = re.compile(
    r"\b(?:no|ni|nunca|jam[aá]s|nadie|nada|tampoco|ning[uú]n|ninguna)\b",
    re.IGNORECASE,
)
_CLAUSE_BOUNDARY_RE = re.compile(r"[,;:.!?]")
_SUBORDINATE_RAISING_RE = re.compile(
    r"\bno\s+(?:creo|pienso|opino|me\s+parece|estoy\s+segur[oa])\s+que\b",
    re.IGNORECASE,
)
_ADDITIVE_ONLY_RE = re.compile(r"\bno\s+s[oó]lo\b", re.IGNORECASE)
_LITOTES_RE = re.compile(
    r"\bno\s+(?:est[aá]|es)\s+(?:nada\s+)?(?:mal|malo|mala|dif[ií]cil|imposible)\b|\bnada\s+mal\b",
    re.IGNORECASE,
)
_CONTRASTIVE_CORRECTION_RE = re.compile(
    r"^\s*no\s*,\s*(?:mejor|en\s+realidad|prefiero|cambia|mant[eé]n|d[eé]jalo)\b",
    re.IGNORECASE,
)
_NON_OBLIGATION_RE = re.compile(
    r"\bno\s+(?:tienes|tengo|tiene|tenemos|hay)\s+que\b|\bno\s+es\s+obligatorio\b",
    re.IGNORECASE,
)
_POLITE_QUESTION_RE = re.compile(
    r"^\s*¿?\s*no\s+(?:(?:podr[ií]as?|puedes?(?!\s+o\s+no\b)|te\s+importar[ií]a|te\s+parece)\b"
    r"|(?:sabes|sabe)\b(?!\s+que\b)[^¿?,]*\?)",
    re.IGNORECASE,
)
_CONTRAST_RE = re.compile(
    r"\b(?:pero|aunque|sin\s+embargo|a\s+pesar\s+de)\b",
    re.IGNORECASE,
)
_IMPLICIT_RE = re.compile(r"\bmejor\s+no\b|\bprefiero\s+que\s+no\b", re.IGNORECASE)


def _find_scope_end(text: str, start: int) -> int:
    match = _CLAUSE_BOUNDARY_RE.search(text, pos=start)
    if match is None:
        return len(text)
    return match.start()


def analyze_negation_scope(text: str) -> list[NegationSpan]:
    """Analiza los disparadores y alcances de negación sobre el texto original."""
    if not text:
        return []

    spans: list[NegationSpan] = []
    has_contrast = _CONTRAST_RE.search(text) is not None
    is_question = "?" in text or "¿" in text
    covered_litotes_end = -1

    for match in _TRIGGER_RE.finditer(text):
        t_start, t_end = match.span()
        if t_start < covered_litotes_end:
            continue
        scope_start = t_start
        scope_end = _find_scope_end(text, t_end)
        # Recortar espacios finales sin alterar el offset de inicio
        raw_scope = text[scope_start:scope_end]
        trimmed_scope = raw_scope.rstrip()
        scope_end = scope_start + len(trimmed_scope)
        window = text[t_start:scope_end]

        lit_match = _LITOTES_RE.match(window)
        if _ADDITIVE_ONLY_RE.match(window):
            neg_type = NegationType.ADDITIVE_ONLY
            negates_main = False
        elif lit_match:
            neg_type = NegationType.LITOTES
            negates_main = False
            covered_litotes_end = t_start + lit_match.end()
        elif _SUBORDINATE_RAISING_RE.match(window):
            neg_type = NegationType.PROPOSITIONAL_RAISING
            negates_main = True
        elif _NON_OBLIGATION_RE.match(window):
            neg_type = NegationType.DEONTIC_NON_OBLIGATION
            negates_main = False
        elif is_question and _POLITE_QUESTION_RE.search(text):
            neg_type = NegationType.INTERROGATIVE_POLITE
            negates_main = False
        elif t_start == 0 and _CONTRASTIVE_CORRECTION_RE.match(text):
            neg_type = NegationType.CONTRASTIVE
            negates_main = False
        elif _IMPLICIT_RE.search(text[max(0, t_start - 12) : scope_end]):
            neg_type = NegationType.IMPLICIT
            negates_main = True
        elif has_contrast:
            neg_type = NegationType.CONTRASTIVE
            negates_main = True
        else:
            neg_type = NegationType.DIRECT
            negates_main = True

        spans.append(
            NegationSpan(
                trigger=match.group(),
                trigger_start=t_start,
                trigger_end=t_end,
                scope_text=trimmed_scope,
                scope_start=scope_start,
                scope_end=scope_end,
                negation_type=neg_type,
                negates_main_action=negates_main,
            )
        )
    return spans
