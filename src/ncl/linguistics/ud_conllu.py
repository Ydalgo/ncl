# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Lector streaming de Universal Dependencies (CoNLL-U) y extractores sintácticos.

Permite aprovechar directamente ``AnCora UD``, ``Spanish GSD UD`` y
``Spanish PUD UD`` (ya descargados en ``data/raw/``) sin depender de spaCy o
Stanza para:
1. convertir árboles CoNLL-U a ``LinguisticResult`` / ``TokenInfo``;
2. calcular el ámbito sintáctico de la negación subiendo al ``head`` verbal y
   recogiendo su subárbol de dependencias;
3. extraer marcos de acción tipados (``SemanticAction``) a partir de ``VERB``
   + ``nsubj`` / ``obj`` / ``iobj`` / ``obl``.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from ncl.core.interfaces import LinguisticResult, TokenInfo
from ncl.core.schema import DialogueItemStatus, SemanticAction

_NEGATION_LEMMAS = frozenset({"no", "nunca", "jamás", "jamas", "tampoco", "ni", "ninguno"})


@dataclass(frozen=True)
class UDSyntacticNegation:
    """Ámbito de negación derivado del árbol de dependencias UD."""

    trigger_lemma: str
    trigger_index: int
    head_index: int
    head_text: str
    subtree_indices: tuple[int, ...]
    scope_text: str


def _build_result(text: str, raw_tokens: list[tuple[int, TokenInfo]]) -> LinguisticResult:
    # Mapeamos IDs CoNLL-U (1-based) -> índices 0-based en tokens
    id_to_idx = {tok_id: idx for idx, (tok_id, _tok) in enumerate(raw_tokens)}
    tokens: list[TokenInfo] = []
    for _tok_id, tok in raw_tokens:
        mapped_head = id_to_idx.get(tok.head) if tok.head and tok.head > 0 else None
        tokens.append(
            TokenInfo(
                text=tok.text,
                lemma=tok.lemma,
                pos=tok.pos,
                start_char=tok.start_char,
                end_char=tok.end_char,
                head=mapped_head,
                dep=tok.dep,
            )
        )
    return LinguisticResult(text=text, language="es", tokens=tokens)


def parse_conllu_sentences(
    path: Path,
    max_sentences: int | None = None,
) -> Iterator[LinguisticResult]:
    """Lee un fichero CoNLL-U en streaming omitiendo tokens multipalabra/vacíos."""
    if not path.exists():
        raise FileNotFoundError(f"No se encontró fichero CoNLL-U: {path}")

    yielded = 0
    sent_text = ""
    raw_tokens: list[tuple[int, TokenInfo]] = []

    with path.open("r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.rstrip("\r\n")
            if not line:
                if raw_tokens:
                    text = sent_text or " ".join(t.text for _, t in raw_tokens)
                    yield _build_result(text, raw_tokens)
                    yielded += 1
                    if max_sentences is not None and yielded >= max_sentences:
                        return
                sent_text = ""
                raw_tokens = []
                continue
            if line.startswith("# text = "):
                sent_text = line[9:].strip()
                continue
            if line.startswith("#"):
                continue

            cols = line.split("\t")
            if len(cols) < 8:
                continue
            tok_id_str = cols[0]
            # Saltar rangos multipalabra (1-2) y nodos elípticos (3.1)
            if "-" in tok_id_str or "." in tok_id_str:
                continue
            try:
                tok_id = int(tok_id_str)
                head_id = int(cols[6]) if cols[6] != "_" else 0
            except ValueError:
                continue

            raw_tokens.append(
                (
                    tok_id,
                    TokenInfo(
                        text=cols[1],
                        lemma=cols[2],
                        pos=cols[3],
                        head=head_id,
                        dep=cols[7],
                    ),
                )
            )

    if raw_tokens and (max_sentences is None or yielded < max_sentences):
        text = sent_text or " ".join(t.text for _, t in raw_tokens)
        yield _build_result(text, raw_tokens)


def _children_map(tokens: list[TokenInfo]) -> dict[int, list[int]]:
    children: dict[int, list[int]] = defaultdict(list)
    for idx, tok in enumerate(tokens):
        if tok.head is not None:
            children[tok.head].append(idx)
    return children


def _subtree_indices(root: int, children: dict[int, list[int]]) -> list[int]:
    stack = [root]
    visited: list[int] = []
    while stack:
        current = stack.pop()
        visited.append(current)
        stack.extend(children.get(current, ()))
    visited.sort()
    return visited


def extract_negation_scopes_ud(result: LinguisticResult) -> list[UDSyntacticNegation]:
    """Calcula el ámbito de negación como el subárbol del ``head`` negado."""
    tokens = result.tokens
    if not tokens:
        return []
    children = _children_map(tokens)
    scopes: list[UDSyntacticNegation] = []

    for idx, tok in enumerate(tokens):
        lemma_low = tok.lemma.lower()
        if lemma_low not in _NEGATION_LEMMAS:
            continue
        if tok.dep not in ("advmod", "det", "cc", "discourse") and tok.pos not in ("ADV", "PART", "DET"):
            continue
        head_idx = tok.head if tok.head is not None else idx
        sub = _subtree_indices(head_idx, children)
        scope_text = " ".join(tokens[i].text for i in sub)
        scopes.append(
            UDSyntacticNegation(
                trigger_lemma=lemma_low,
                trigger_index=idx,
                head_index=head_idx,
                head_text=tokens[head_idx].text,
                subtree_indices=tuple(sub),
                scope_text=scope_text,
            )
        )
    return scopes


def extract_action_frames_ud(result: LinguisticResult) -> list[SemanticAction]:
    """Extrae marcos de acción tipados (``SemanticAction``) desde verbos UD."""
    tokens = result.tokens
    if not tokens:
        return []
    children = _children_map(tokens)
    actions: list[SemanticAction] = []
    seq = 0

    for idx, tok in enumerate(tokens):
        if tok.pos != "VERB":
            continue
        actor: str | None = None
        obj: str | None = None
        recipient: str | None = None
        temporal: str | None = None
        status = DialogueItemStatus.PROPOSED

        for child_idx in children.get(idx, ()):
            child = tokens[child_idx]
            dep = child.dep
            base_dep = dep.split(":")[0]
            if dep in ("nsubj", "obl:agent") and actor is None:
                actor = " ".join(tokens[i].text for i in _subtree_indices(child_idx, children))
            elif base_dep == "obj" and obj is None:
                obj = " ".join(tokens[i].text for i in _subtree_indices(child_idx, children))
            elif dep in ("iobj", "obl:arg") and recipient is None:
                recipient = " ".join(tokens[i].text for i in _subtree_indices(child_idx, children))
            elif dep == "obl" and recipient is None:
                sub_idxs = _subtree_indices(child_idx, children)
                if any(
                    tokens[i].dep == "case" and tokens[i].lemma.lower() in ("a", "para")
                    for i in sub_idxs
                ):
                    recipient = " ".join(tokens[i].text for i in sub_idxs)
            elif dep == "obl:tmod" and temporal is None:
                temporal = " ".join(tokens[i].text for i in _subtree_indices(child_idx, children))
            elif child.lemma.lower() in _NEGATION_LEMMAS and base_dep == "advmod":
                status = DialogueItemStatus.REJECTED

        if actor is not None or obj is not None or recipient is not None:
            seq += 1
            actions.append(
                SemanticAction(
                    action_id=f"ud_a{seq}",
                    action_type=tok.lemma.lower(),
                    actor=actor,
                    recipient=recipient,
                    object=obj,
                    temporal_constraint=temporal,
                    status=status,
                )
            )
    return actions
