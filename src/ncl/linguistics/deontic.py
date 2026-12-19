# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Lógica modal / deóntica composicional para español (NCL Micro).

Implementa las dualidades formales clásicas entre obligación (``□P``),
permiso (``◇P``), prohibición (``□¬P``) y opcionalidad / no-obligación
(``◇¬P``), así como doble negación (``¬¬P ≡ P``).
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class DeonticOperator(str, Enum):
    OBLIGATORY = "obligatory"  # □P  (debes / tienes que)
    PERMITTED = "permitted"  # ◇P  (puedes / te autorizo)
    FORBIDDEN = "forbidden"  # □¬P (no puedes / no debes / prohibido)
    OPTIONAL = "optional"  # ◇¬P (no tienes que / no es obligatorio)
    FACTUAL = "factual"  # P sin modalidad deóntica


@dataclass(frozen=True)
class DeonticFormula:
    """Fórmula deóntica mínima con negación externa e interna."""

    operator: DeonticOperator
    negated_inner: bool = False

    def apply_external_negation(self) -> DeonticFormula:
        """Aplica negación externa usando las dualidades deónticas estándar."""
        if self.operator == DeonticOperator.OBLIGATORY:
            # ¬(□P) ≡ ◇(¬P) -> no tienes que hacerlo (opcional / permiso de no hacer)
            return DeonticFormula(DeonticOperator.OPTIONAL, negated_inner=not self.negated_inner)
        if self.operator == DeonticOperator.PERMITTED:
            # ¬(◇P) ≡ □(¬P) -> no puedes hacerlo (prohibido)
            return DeonticFormula(DeonticOperator.FORBIDDEN, negated_inner=not self.negated_inner)
        if self.operator == DeonticOperator.FORBIDDEN:
            # ¬(□¬P) ≡ ◇P -> ya no está prohibido (permitido)
            return DeonticFormula(DeonticOperator.PERMITTED, negated_inner=False)
        if self.operator == DeonticOperator.OPTIONAL:
            # ¬(◇¬P) ≡ □P -> deja de ser opcional (obligatorio)
            return DeonticFormula(DeonticOperator.OBLIGATORY, negated_inner=False)
        return DeonticFormula(DeonticOperator.FACTUAL, negated_inner=not self.negated_inner)


def evaluate_deontic(
    base_operator: DeonticOperator,
    *,
    external_negations: int = 0,
    internal_negations: int = 0,
) -> DeonticFormula:
    """Evalúa composicionalmente un operador con ``n`` negaciones externas e internas."""
    formula = DeonticFormula(base_operator, negated_inner=(internal_negations % 2 == 1))
    # Dos negaciones externas se cancelan (¬¬φ ≡ φ)
    if external_negations % 2 == 1:
        formula = formula.apply_external_negation()
    return formula
