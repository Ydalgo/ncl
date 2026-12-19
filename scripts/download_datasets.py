#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Script para descargar, verificar y preparar los datasets prioritarios.
Nivel 1-4 del inventario. No ejecuta descarga automática sin confirmación.
"""

from __future__ import annotations
import argparse
import hashlib
import json
import sys
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Optional, Dict, List
import urllib.request
import urllib.error


@dataclass
class DatasetSpec:
    """Especificación de un dataset con trazabilidad completa."""
    name: str
    level: int
    priority: int
    url: str
    license: str
    allows_commercial: bool
    allows_ml_training: bool
    expected_hash_sha256: Optional[str] = None
    version: str = ""
    notes: str = ""
    local_path: str = ""

    def to_manifest_entry(self) -> Dict:
        return {
            "name": self.name,
            "level": self.level,
            "priority": self.priority,
            "url": self.url,
            "license": self.license,
            "allows_commercial": self.allows_commercial,
            "allows_ml_training": self.allows_ml_training,
            "expected_hash_sha256": self.expected_hash_sha256,
            "version": self.version,
            "notes": self.notes,
            "local_path": self.local_path,
        }


# Especificaciones de los 6 recursos prioritarios
PRIORITY_DATASETS = [
    DatasetSpec(
        name="CORMA",
        level=2,
        priority=1,
        url="https://infoling.org/corpus/corma/",
        license="Por revisar (contactar infoling.org)",
        allows_commercial=False,
        allows_ml_training=False,
        version="1.0",
        notes="106 conversaciones espontáneas, 57h, 469K palabras, TXT seudonimizado. Requiere permiso explícito.",
        local_path="data/raw/CORMA/",
    ),
    DatasetSpec(
        name="ESLORA",
        level=2,
        priority=2,
        url="https://eslora.usc.es/",
        license="CC BY-NC 4.0",
        allows_commercial=False,
        allows_ml_training=True,
        version="1.0",
        notes="84h (60h entrevistas + 24h conversación), anotación morfosintáctica + pragmática + actos de habla. SOLO INVESTIGACIÓN.",
        local_path="data/raw/ESLORA/",
    ),
    DatasetSpec(
        name="CORPES_XXI",
        level=1,
        priority=3,
        url="https://www.rae.es/corpes-xxi",
        license="Consultar condiciones RAE",
        allows_commercial=False,
        allows_ml_training=False,
        version="2023",
        notes="Corpus panhispánico contemporáneo. Interfaz web permite consultas y descarga de inventarios, no corpus completo.",
        local_path="data/raw/CORPES_XXI/",
    ),
    DatasetSpec(
        name="Spanish_WordNet_MCR_3.0",
        level=4,
        priority=4,
        url="https://nlp.lsi.upc.edu/web/index.php?option=com_content&view=article&id=55&Itemid=88",
        license="CC BY 3.0",
        allows_commercial=True,
        allows_ml_training=True,
        version="3.0",
        notes="Relaciones semánticas, sinonimia, hipónimos, merónimos. Uso comercial permitido según responsables MCR.",
        local_path="data/raw/Spanish_WordNet_MCR_3.0/",
    ),
    DatasetSpec(
        name="AnCora_UD_Spanish",
        level=4,
        priority=5,
        url="https://universaldependencies.org/treebanks/es_ancora/",
        license="CC BY 4.0",
        allows_commercial=True,
        allows_ml_training=True,
        version="2.13",
        notes="~500k tokens, sintaxis, dependencias, NER. Disponible en Universal Dependencies.",
        local_path="data/raw/AnCora_UD_Spanish/",
    ),
    DatasetSpec(
        name="EvalEs",
        level=4,
        priority=6,
        url="https://github.com/PlanTL-SANIDAD/EvalEs",
        license="Ver repositorio",
        allows_commercial=False,
        allows_ml_training=False,
        version="1.0",
        notes="Benchmark evaluación español: similitud semántica, implicación textual (NLI). Solo evaluación.",
        local_path="data/raw/EvalEs/",
    ),
]


def compute_sha256(filepath: Path) -> str:
    """Calcula SHA-256 de un archivo."""
    h = hashlib.sha256()
    with filepath.open("rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def download_file(url: str, dest: Path, expected_hash: Optional[str] = None) -> bool:
    """Descarga un archivo con verificación de hash opcional."""
    try:
        dest.parent.mkdir(parents=True, exist_ok=True)
        print(f"  Descargando {url} -> {dest}")
        urllib.request.urlretrieve(url, dest)
        
        if expected_hash:
            actual = compute_sha256(dest)
            if actual != expected_hash:
                print(f"  ❌ Hash mismatch: esperado {expected_hash}, obtenido {actual}")
                return False
            print(f"  ✅ Hash verificado: {actual[:16]}...")
        return True
    except urllib.error.URLError as e:
        print(f"  ❌ Error descarga: {e}")
        return False


def verify_existing_dataset(spec: DatasetSpec) -> Dict:
    """Verifica un dataset ya descargado."""
    path = Path(spec.local_path)
    result = {
        "name": spec.name,
        "exists": path.exists(),
        "files": [],
        "total_size_mb": 0,
        "hashes": {},
    }
    
    if path.exists():
        for f in path.rglob("*"):
            if f.is_file():
                size = f.stat().st_size
                h = compute_sha256(f)
                result["files.append"](str(f.relative_to(path)))
                result["total_size_mb"] += size / (1024 * 1024)
                result["hashes"][str(f.relative_to(path))] = h
    
    return result


def generate_manifest(datasets: List[DatasetSpec], output_path: Path) -> Dict:
    """Genera manifiesto completo de datasets."""
    manifest = {
        "generated_at": "2026-12-19",
        "version": "1.0",
        "datasets": [],
        "verification": {},
    }
    
    for spec in datasets:
        entry = spec.to_manifest_entry()
        verification = verify_existing_dataset(spec)
        entry["verification"] = verification
        manifest["datasets"].append(entry)
        manifest["verification"][spec.name] = verification
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    
    return manifest


def main():
    parser = argparse.ArgumentParser(description="Gestión de datasets prioritarios NCL")
    parser.add_argument("--list", action="store_true", help="Listar datasets prioritarios")
    parser.add_argument("--verify", action="store_true", help="Verificar datasets existentes")
    parser.add_argument("--manifest", type=Path, help="Generar manifiesto JSON")
    parser.add_argument("--download", nargs="*", help="Descargar datasets por nombre (requiere confirmación)")
    parser.add_argument("--force", action="store_true", help="Forzar descarga sin confirmación")
    
    args = parser.parse_args()
    
    if args.list:
        print("=== DATASETS PRIORITARIOS NCL ===\n")
        for spec in PRIORITY_DATASETS:
            commercial = "✅" if spec.allows_commercial else "❌"
            ml = "✅" if spec.allows_ml_training else "❌"
            print(f"  [{spec.priority}] {spec.name} (Nivel {spec.level})")
            print(f"      Licencia: {spec.license}")
            print(f"      Comercial: {commercial} | ML Training: {ml}")
            print(f"      URL: {spec.url}")
            print(f"      Notas: {spec.notes}")
            print()
        return
    
    if args.verify:
        print("=== VERIFICACIÓN DE DATASETS EXISTENTES ===\n")
        for spec in PRIORITY_DATASETS:
            result = verify_existing_dataset(spec)
            status = "✅ ENCONTRADO" if result["exists"] else "❌ NO ENCONTRADO"
            print(f"  {spec.name}: {status}")
            if result["exists"]:
                print(f"      Archivos: {len(result['files'])} | Tamaño: {result['total_size_mb']:.2f} MB")
                for fname, h in result["hashes"].items():
                    print(f"      {fname}: {h[:16]}...")
            print()
        return
    
    if args.manifest:
        print(f"Generando manifiesto en {args.manifest}...")
        manifest = generate_manifest(PRIORITY_DATASETS, args.manifest)
        print(f"✅ Manifiesto generado con {len(manifest['datasets'])} datasets")
        return
    
    if args.download:
        print("⚠️  DESCARGA DE DATASETS")
        print("Muchos de estos recursos requieren permiso explícito o no tienen descarga directa.")
        print("Este script solo descarga si la URL es directa y accesible.")
        print()
        
        targets = args.download if args.download != ["all"] else [s.name for s in PRIORITY_DATASETS]
        
        for name in targets:
            spec = next((s for s in PRIORITY_DATASETS if s.name == name), None)
            if not spec:
                print(f"❌ Dataset desconocido: {name}")
                continue
            
            if not args.force:
                confirm = input(f"Descargar {name} desde {spec.url}? [y/N]: ")
                if confirm.lower() != "y":
                    print(f"  Saltando {name}")
                    continue
            
            # La mayoría no tienen URL directa de descarga
            print(f"  {name}: No hay URL de descarga directa implementada.")
            print(f"  Visita manualmente: {spec.url}")
            print(f"  Guarda en: {spec.local_path}")
            print()
    
    if not any([args.list, args.verify, args.manifest, args.download]):
        parser.print_help()


if __name__ == "__main__":
    main()