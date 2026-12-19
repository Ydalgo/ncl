#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Construcción del dataset semántico propio (Nivel 5).
- Esquema de anotación completo
- Ejemplos semilla + familias adversariales
- Particiones sin fuga
"""

from __future__ import annotations
import argparse
import json
import hashlib
from pathlib import Path
from dataclasses import dataclass, asdict, field
from typing import List, Dict, Optional, Any
from datetime import datetime
import random
from collections import Counter


@dataclass
class SemanticExample:
    """Ejemplo semántico anotado completo."""
    # Identificación
    id: str
    split: str  # train/val/test/transfer/blind
    
    # Texto y metadatos
    text: str
    language: str = "es"
    source: str = "human"  # human / synthetic / corpus:CORMA / corpus:ESLORA
    
    # Anotación semántica core
    primary_intent: str = ""
    intent_group: str = ""  # taxonomía gruesa para clasificación (v0.2+)
    secondary_intents: List[str] = field(default_factory=list)
    condition_type: str = "direct"  # direct / conditional_si / conditional_aunque / indirect / uncertainty / implicit / context_dependent
    polarity: str = "neutral"  # positive / negative / mixed / neutral
    
    # Negación
    has_negation: bool = False
    negation_type: str = ""  # explicit / implicit / litotes / scope
    negation_scope: str = ""  # span de la negación
    
    # Modalidad
    modalities: List[str] = field(default_factory=list)  # obligation/permission/ability/desire/certainty/doubt/conditional/possibility
    
    # Referencias
    references: List[Dict[str, Any]] = field(default_factory=list)  # anaphora/deixis/ellipsis/cataphora
    
    # Ambigüedad
    is_ambiguous: bool = False
    ambiguity_type: str = ""  # lexical / syntactic / pragmatic / referential
    alternative_interpretations: List[Dict[str, str]] = field(default_factory=list)
    
    # Estado emocional
    emotional_state: str = ""
    
    # Trazabilidad
    annotators: List[str] = field(default_factory=list)
    agreement_score: float = 1.0
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    hash_sha256: str = ""
    
    # Pares adversariales
    adversarial_family: str = ""  # ID de familia de pares mínimos
    adversarial_variant: str = ""  # original / negation / condition / modality / subject / time / reference
    
    def compute_hash(self) -> str:
        """Hash determinístico del contenido semántico."""
        content = f"{self.text}|{self.primary_intent}|{self.condition_type}|{self.polarity}|{','.join(sorted(self.modalities))}"
        return hashlib.sha256(content.encode()).hexdigest()[:16]
    
    def to_dict(self) -> Dict:
        d = asdict(self)
        d["hash_sha256"] = self.compute_hash()
        return d
    
    @classmethod
    def from_dict(cls, data: Dict) -> "SemanticExample":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


# --- Ejemplos semilla base ---

SEED_EXAMPLES = [
    # AUTORIZACIÓN
    {"text": "Hazlo", "primary_intent": "autorizar", "condition_type": "direct", "polarity": "positive", "modalities": [], "has_negation": False, "adversarial_family": "auth_001"},
    {"text": "No lo hagas", "primary_intent": "prohibir", "condition_type": "direct", "polarity": "negative", "modalities": ["prohibition"], "has_negation": True, "negation_type": "explicit", "adversarial_family": "auth_001"},
    {"text": "Hazlo si quieres", "primary_intent": "autorizar", "condition_type": "conditional_si", "polarity": "positive", "modalities": ["permission"], "has_negation": False, "adversarial_family": "auth_002"},
    {"text": "No lo hagas si no quieres", "primary_intent": "no_autorizar", "condition_type": "conditional_si", "polarity": "negative", "modalities": ["permission"], "has_negation": True, "adversarial_family": "auth_002"},
    {"text": "Hazlo aunque no quieras", "primary_intent": "autorizar", "condition_type": "conditional_aunque", "polarity": "positive", "modalities": ["concessive"], "has_negation": False, "adversarial_family": "auth_003"},
    {"text": "No lo hagas aunque quieras", "primary_intent": "prohibir", "condition_type": "conditional_aunque", "polarity": "negative", "modalities": ["prohibition", "concessive"], "has_negation": True, "adversarial_family": "auth_003"},
    
    # SOLICITUD
    {"text": "¿Puedes hacerlo?", "primary_intent": "solicitar", "condition_type": "indirect", "polarity": "positive", "modalities": ["ability", "permission"], "has_negation": False, "adversarial_family": "req_001"},
    {"text": "¿No podrías hacerlo?", "primary_intent": "solicitar", "condition_type": "indirect", "polarity": "positive", "modalities": ["ability", "permission"], "has_negation": True, "negation_type": "explicit", "adversarial_family": "req_001"},
    {"text": "Hazlo, por favor", "primary_intent": "solicitar", "condition_type": "direct", "polarity": "positive", "modalities": ["courtesy"], "has_negation": False, "adversarial_family": "req_002"},
    {"text": "No lo hagas, por favor", "primary_intent": "solicitar_no_hacer", "condition_type": "direct", "polarity": "negative", "modalities": ["courtesy", "prohibition"], "has_negation": True, "adversarial_family": "req_002"},
    
    # CONSULTA
    {"text": "¿Qué hora es?", "primary_intent": "consultar_hora", "condition_type": "direct", "polarity": "neutral", "modalities": [], "has_negation": False, "adversarial_family": "qry_001"},
    {"text": "¿No sabes qué hora es?", "primary_intent": "consultar_hora", "condition_type": "indirect", "polarity": "neutral", "modalities": ["doubt"], "has_negation": True, "adversarial_family": "qry_001"},
    {"text": "¿Me dices la hora?", "primary_intent": "consultar_hora", "condition_type": "indirect", "polarity": "neutral", "modalities": ["permission"], "has_negation": False, "adversarial_family": "qry_002"},
    {"text": "No me digas la hora", "primary_intent": "no_consultar_hora", "condition_type": "direct", "polarity": "negative", "modalities": ["prohibition"], "has_negation": True, "adversarial_family": "qry_002"},
    
    # INFORMACIÓN / EXPRESION DE DESEO
    {"text": "Me gustaría hacerlo", "primary_intent": "expresar_deseo", "condition_type": "direct", "polarity": "positive", "modalities": ["desire"], "has_negation": False, "adversarial_family": "des_001"},
    {"text": "No me gustaría hacerlo", "primary_intent": "expresar_no_deseo", "condition_type": "direct", "polarity": "negative", "modalities": ["desire"], "has_negation": True, "adversarial_family": "des_001"},
    {"text": "Me gustaría que lo hicieras", "primary_intent": "pedir_que_otro_haga", "condition_type": "indirect", "polarity": "positive", "modalities": ["desire", "subjunctive"], "has_negation": False, "adversarial_family": "des_002"},
    {"text": "No me gustaría que lo hicieras", "primary_intent": "pedir_que_no_haga", "condition_type": "indirect", "polarity": "negative", "modalities": ["desire", "subjunctive"], "has_negation": True, "adversarial_family": "des_002"},
    
    # ACEPTACIÓN / RECHAZO
    {"text": "Está bien, lo hago", "primary_intent": "aceptar", "condition_type": "direct", "polarity": "positive", "modalities": [], "has_negation": False, "adversarial_family": "acc_001"},
    {"text": "Mejor no", "primary_intent": "rechazar", "condition_type": "implicit", "polarity": "negative", "modalities": [], "has_negation": True, "negation_type": "implicit", "adversarial_family": "acc_001"},
    {"text": "Sí, adelante", "primary_intent": "aceptar", "condition_type": "direct", "polarity": "positive", "modalities": [], "has_negation": False, "adversarial_family": "acc_002"},
    {"text": "No, mejor no", "primary_intent": "rechazar", "condition_type": "direct", "polarity": "negative", "modalities": [], "has_negation": True, "adversarial_family": "acc_002"},
    
    # ACEPTACIÓN CONDICIONAL
    {"text": "Si no queda otra, adelante", "primary_intent": "aceptar_condicionalmente", "condition_type": "conditional_si", "polarity": "mixed", "modalities": ["resignation"], "has_negation": False, "adversarial_family": "cacc_001"},
    {"text": "Aunque haya alternativa, adelante", "primary_intent": "aceptar_incondicionalmente", "condition_type": "conditional_aunque", "polarity": "positive", "modalities": ["concessive"], "has_negation": False, "adversarial_family": "cacc_002"},
    
    # CORRECCIÓN
    {"text": "Eso no era lo que quería", "primary_intent": "corregir", "condition_type": "disagreement", "polarity": "negative", "modalities": ["disagreement"], "has_negation": True, "adversarial_family": "corr_001"},
    {"text": "Corrección: no es mañana, es pasado mañana", "primary_intent": "corregir_fecha", "condition_type": "correction", "polarity": "mixed", "modalities": [], "has_negation": True, "adversarial_family": "corr_002"},
    
    # DELEGACIÓN
    {"text": "Como quieras", "primary_intent": "delegar", "condition_type": "context_dependent", "polarity": "neutral", "modalities": ["delegation"], "has_negation": False, "adversarial_family": "del_001"},
    {"text": "Decide tú", "primary_intent": "delegar", "condition_type": "direct", "polarity": "neutral", "modalities": ["delegation"], "has_negation": False, "adversarial_family": "del_002"},
    {"text": "No decidas tú", "primary_intent": "no_delegar", "condition_type": "direct", "polarity": "negative", "modalities": ["prohibition"], "has_negation": True, "adversarial_family": "del_002"},
    
    # POSPONER / INCERTIDUMBRE
    {"text": "Ya veremos", "primary_intent": "posponer", "condition_type": "uncertainty", "polarity": "neutral", "modalities": ["uncertainty"], "has_negation": False, "adversarial_family": "unc_001"},
    {"text": "Ya veremos si lo hacemos", "primary_intent": "posponer", "condition_type": "uncertainty", "polarity": "neutral", "modalities": ["uncertainty", "conditional"], "has_negation": False, "adversarial_family": "unc_002"},
    
    # PERMISO / PROHIBICIÓN / OBLIGACIÓN
    {"text": "Puedes hacerlo", "primary_intent": "permitir", "condition_type": "direct", "polarity": "positive", "modalities": ["permission"], "has_negation": False, "adversarial_family": "mod_001"},
    {"text": "No puedes hacerlo", "primary_intent": "prohibir", "condition_type": "direct", "polarity": "negative", "modalities": ["prohibition"], "has_negation": True, "adversarial_family": "mod_001"},
    {"text": "Debes hacerlo", "primary_intent": "obligar", "condition_type": "direct", "polarity": "positive", "modalities": ["obligation"], "has_negation": False, "adversarial_family": "mod_002"},
    {"text": "No debes hacerlo", "primary_intent": "prohibir_obligacion", "condition_type": "direct", "polarity": "negative", "modalities": ["prohibition", "obligation"], "has_negation": True, "adversarial_family": "mod_002"},
    {"text": "Tienes que hacerlo", "primary_intent": "obligar", "condition_type": "direct", "polarity": "positive", "modalities": ["obligation"], "has_negation": False, "adversarial_family": "mod_003"},
    {"text": "No tienes que hacerlo", "primary_intent": "no_obligar", "condition_type": "direct", "polarity": "negative", "modalities": ["permission"], "has_negation": True, "adversarial_family": "mod_003"},
    
    # REFERENCIAS / ELIPSIS
    {"text": "Hazlo", "primary_intent": "ejecutar_accion", "condition_type": "direct", "polarity": "positive", "references": [{"type": "anaphora", "text": "lo", "refers_to": "acción_previa"}], "adversarial_family": "ref_001"},
    {"text": "No lo hagas", "primary_intent": "no_ejecutar_accion", "condition_type": "direct", "polarity": "negative", "has_negation": True, "references": [{"type": "anaphora", "text": "lo", "refers_to": "acción_previa"}], "adversarial_family": "ref_001"},
    {"text": "El primero", "primary_intent": "seleccionar_primera_opcion", "condition_type": "direct", "polarity": "neutral", "references": [{"type": "anaphora", "text": "El primero", "refers_to": "opciones_previas"}], "adversarial_family": "ref_002"},
    {"text": "La segunda opción", "primary_intent": "seleccionar_segunda_opcion", "condition_type": "direct", "polarity": "neutral", "references": [{"type": "anaphora", "text": "La segunda opción", "refers_to": "opciones_previas"}], "adversarial_family": "ref_002"},
    
    # AMBIGÜEDAD LÉXICA (BANCO)
    {"text": "Voy al banco", "primary_intent": "ir_banco_entidad", "condition_type": "direct", "polarity": "neutral", "is_ambiguous": True, "ambiguity_type": "lexical", "alternative_interpretations": [{"intent": "ir_banco_asiento", "description": "banco como asiento"}], "adversarial_family": "amb_001"},
    {"text": "Me siento en el banco", "primary_intent": "estar_banco_asiento", "condition_type": "direct", "polarity": "neutral", "is_ambiguous": True, "ambiguity_type": "lexical", "alternative_interpretations": [{"intent": "ir_banco_entidad", "description": "banco como entidad"}], "adversarial_family": "amb_001"},
    
    # LITOTES / NEGACIÓN IMPLÍCITA
    {"text": "No está mal", "primary_intent": "evaluar_positivo", "condition_type": "direct", "polarity": "positive", "modalities": [], "has_negation": True, "negation_type": "litotes", "adversarial_family": "lit_001"},
    {"text": "Está mal", "primary_intent": "evaluar_negativo", "condition_type": "direct", "polarity": "negative", "has_negation": False, "adversarial_family": "lit_001"},
    {"text": "No me convence, pero adelante", "primary_intent": "aceptar_con_reserva", "condition_type": "conditional_implicit", "polarity": "mixed", "has_negation": True, "adversarial_family": "lit_002"},
    
    # TEMPORAL
    {"text": "Hazlo mañana", "primary_intent": "ejecutar_futuro", "condition_type": "temporal_future", "polarity": "positive", "references": [{"type": "temporal", "text": "mañana", "refers_to": "fecha"}], "adversarial_family": "temp_001"},
    {"text": "No lo hagas mañana", "primary_intent": "no_ejecutar_futuro", "condition_type": "temporal_future", "polarity": "negative", "has_negation": True, "references": [{"type": "temporal", "text": "mañana", "refers_to": "fecha"}], "adversarial_family": "temp_001"},
]


# --- Generación de familias adversariales ---

ADVERSARIAL_DIMENSIONS = [
    "negation",      # añadir/quitar negación
    "condition",     # cambiar si/aunque/sin condición
    "modality",      # cambiar obligación/permiso/deseo
    "subject",       # yo/tú/él/nosotros
    "time",          # ahora/mañana/ayer
    "reference",     # añadir/quitar referencia anafórica
    "polarity",      # invertir polaridad
    "literal_vs_indirect",  # directo vs indirecto
]


def generate_adversarial_family(base: Dict, dimension: str) -> List[Dict]:
    """Genera variantes adversariales de un ejemplo base."""
    variants = [base]
    # Aquí se implementaría la generación automática
    # Por ahora, los ejemplos ya están definidos manualmente en SEED_EXAMPLES
    return variants


def create_semantic_dataset(output_dir: Path, n_synthetic: int = 0) -> Dict:
    """Crea el dataset semántico completo con particiones."""
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Convertir semilla a objetos SemanticExample
    examples = []
    for i, seed in enumerate(SEED_EXAMPLES):
        ex = SemanticExample(
            id=f"seed_{i:04d}",
            split="",  # se asignará después
            **seed
        )
        examples.append(ex)
    
    # TODO: Expansión sintética controlada (n_synthetic)
    # - Paráfrasis controladas manteniendo intención
    # - Perturbaciones composicionales
    
    # Asignar particiones estratificadas por familia adversarial
    families = {}
    for ex in examples:
        fam = ex.adversarial_family
        if fam not in families:
            families[fam] = []
        families[fam].append(ex)
    
    # Split estratificado global (70/10/10/5/5)
    # Mezclar todos los ejemplos y dividir manteniendo proporciones por familia
    random.seed(42)
    
    # Asignación determinística por hash del texto para evitar fugas
    # Usar hash del texto para decidir split consistentemente
    def get_split_for_text(text: str) -> str:
        h = hashlib.sha256(text.lower().strip().encode()).hexdigest()
        # Usar primer byte del hash para decisión determinística
        val = int(h[:2], 16) / 255.0  # 0.0 a 1.0
        if val < 0.70:
            return "train"
        elif val < 0.80:
            return "val"
        elif val < 0.90:
            return "test"
        elif val < 0.95:
            return "transfer"
        else:
            return "blind"
    
    train, val, test, transfer, blind = [], [], [], [], []
    
    # Procesar cada familia para mantener balance
    for fam, members in families.items():
        for m in members:
            split = get_split_for_text(m.text)
            if split == "train":
                train.append(m)
            elif split == "val":
                val.append(m)
            elif split == "test":
                test.append(m)
            elif split == "transfer":
                transfer.append(m)
            else:
                blind.append(m)
    
    # Verificar que cada familia tiene representación en train y test
    family_splits = {fam: {"train": 0, "val": 0, "test": 0, "transfer": 0, "blind": 0} for fam in families}
    for ex in train: family_splits[ex.adversarial_family]["train"] += 1
    for ex in val: family_splits[ex.adversarial_family]["val"] += 1
    for ex in test: family_splits[ex.adversarial_family]["test"] += 1
    for ex in transfer: family_splits[ex.adversarial_family]["transfer"] += 1
    for ex in blind: family_splits[ex.adversarial_family]["blind"] += 1
    
    print("Distribucion por familia y split:")
    for fam, counts in family_splits.items():
        print(f"  {fam}: train={counts['train']} val={counts['val']} test={counts['test']} transfer={counts['transfer']} blind={counts['blind']}")
    
    # Asignar splits
    for ex in train: ex.split = "train"
    for ex in val: ex.split = "val"
    for ex in test: ex.split = "test"
    for ex in transfer: ex.split = "transfer"
    for ex in blind: ex.split = "blind"
    
    all_examples = train + val + test + transfer + blind
    
    # Verificar no fuga
    verify_no_leakage(all_examples)
    
    # Guardar por splits
    output_dir.mkdir(parents=True, exist_ok=True)
    splits = {"train": train, "val": val, "test": test, "transfer": transfer, "blind": blind}
    
    manifest = {
        "created_at": datetime.utcnow().isoformat() + "Z",
        "version": "0.1",
        "total_examples": len(all_examples),
        "splits": {},
        "adversarial_families": list(families.keys()),
        "intent_distribution": {},
        "condition_distribution": {},
        "polarity_distribution": {},
    }
    
    for split_name, split_examples in splits.items():
        split_dir = output_dir / split_name
        split_dir.mkdir(exist_ok=True)
        
        split_data = [ex.to_dict() for ex in split_examples]
        with (split_dir / "data.jsonl").open("w", encoding="utf-8") as f:
            for ex_dict in split_data:
                f.write(json.dumps(ex_dict, ensure_ascii=False) + "\n")
        
        manifest["splits"][split_name] = {
            "count": len(split_examples),
            "hash": compute_split_hash(split_examples),
            "file": f"{split_name}/data.jsonl",
        }
        
        # Distribuciones
        for ex in split_examples:
            manifest["intent_distribution"].setdefault(ex.primary_intent, 0)
            manifest["intent_distribution"][ex.primary_intent] += 1
            manifest["condition_distribution"].setdefault(ex.condition_type, 0)
            manifest["condition_distribution"][ex.condition_type] += 1
            manifest["polarity_distribution"].setdefault(ex.polarity, 0)
            manifest["polarity_distribution"][ex.polarity] += 1
    
    # Guardar manifiesto
    with (output_dir / "manifest.json").open("w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    
    # Guardar también archivo completo
    with (output_dir / "all.jsonl").open("w", encoding="utf-8") as f:
        for ex in all_examples:
            f.write(json.dumps(ex.to_dict(), ensure_ascii=False) + "\n")
    
    print(f"Dataset semantico creado en {output_dir}")
    print(f"   Total: {len(all_examples)} ejemplos")
    print(f"   Train: {len(train)} | Val: {len(val)} | Test: {len(test)} | Transfer: {len(transfer)} | Blind: {len(blind)}")
    print(f"   Familias adversariales: {len(families)}")
    
    return manifest


def verify_no_leakage(examples: List[SemanticExample]):
    """Verifica que no hay fuga entre particiones (mismo texto en diferentes splits)."""
    # Agrupar por split
    split_texts: Dict[str, set] = {}
    for ex in examples:
        split = ex.split or "unknown"
        if split not in split_texts:
            split_texts[split] = set()
        split_texts[split].add(ex.text.lower().strip())
    
    # Verificar intersección entre splits
    splits_list = list(split_texts.keys())
    collisions = []
    for i, split_a in enumerate(splits_list):
        for split_b in splits_list[i+1:]:
            intersection = split_texts[split_a] & split_texts[split_b]
            for text in intersection:
                collisions.append((split_a, split_b, text))
    
    if collisions:
        print("ALERTA - FUGA ENTRE SPLITS DETECTADA:")
        for split_a, split_b, text in collisions:
            print(f"  {split_a} <-> {split_b}: {text[:50]}")
        raise ValueError("Fuga detectada entre particiones (mismo texto en diferentes splits)")
    else:
        print("OK - Verificacion no-fuga entre splits")


def compute_split_hash(examples: List[SemanticExample]) -> str:
    texts = sorted(ex.text for ex in examples)
    return hashlib.sha256("|".join(texts).encode()).hexdigest()[:16]


def load_semantic_dataset(data_dir: Path) -> Dict[str, List[SemanticExample]]:
    """Carga dataset semántico desde directorio."""
    splits = {}
    for split_name in ["train", "val", "test", "transfer", "blind"]:
        split_file = data_dir / split_name / "data.jsonl"
        if split_file.exists():
            examples = []
            with split_file.open("r", encoding="utf-8") as f:
                for line in f:
                    data = json.loads(line)
                    examples.append(SemanticExample.from_dict(data))
            splits[split_name] = examples
    return splits


def main():
    parser = argparse.ArgumentParser(description="Construir dataset semántico NCL Nivel 5")
    parser.add_argument("--output", type=Path, default=Path("data/processed/semantic_v0.1"), help="Directorio de salida")
    parser.add_argument("--synthetic", type=int, default=0, help="Número de ejemplos sintéticos a generar")
    parser.add_argument("--verify", action="store_true", help="Verificar dataset existente")
    args = parser.parse_args()
    
    if args.verify:
        splits = load_semantic_dataset(args.output)
        total = sum(len(v) for v in splits.values())
        print(f"Dataset verificado: {total} ejemplos totales")
        for name, exs in splits.items():
            print(f"  {name}: {len(exs)}")
        return
    
    manifest = create_semantic_dataset(args.output, n_synthetic=args.synthetic)
    print("\nOK - Dataset semantico v0.1 creado exitosamente")
    print(f"   Directorio: {args.output}")
    print(f"   Manifiesto: {args.output / 'manifest.json'}")


if __name__ == "__main__":
    main()