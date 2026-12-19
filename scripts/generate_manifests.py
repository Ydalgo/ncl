#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Genera y verifica manifiestos SHA-256 de los recursos curados de NCL.

Recorre ``data/raw/<local_dir>/`` para cada recurso del catálogo, calcula el
SHA-256 de cada archivo y escribe ``data/manifests/<key>.manifest.json`` más un
índice global ``data/manifests/INDEX.json``.

Uso::

    python scripts/generate_manifests.py
    python scripts/generate_manifests.py --check
    python scripts/generate_manifests.py --resource tatoeba_es
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = REPO_ROOT / "data" / "raw"
MANIFEST_DIR = REPO_ROOT / "data" / "manifests"
RETRIEVAL_DATE = "2026-12-19"
CHUNK_SIZE = 1024 * 1024
IGNORED_NAMES = {".gitkeep", "README_LOCAL.md"}

# Catálogo de recursos curados (ver docs/INVENTARIO_DATASETS.md).
SOURCES: list[dict[str, Any]] = [
    {
        "key": "spanish_wordnet_mcr3",
        "name": "Spanish WordNet (MCR 3.0)",
        "local_dir": "Spanish_WordNet_MCR_3.0",
        "license": "CC-BY-3.0",
        "license_url": "https://creativecommons.org/licenses/by/3.0/",
        "authors": (
            "Universitat Politècnica de Catalunya (TALP-UPC) / Multilingual Central "
            "Repository (MCR 3.0); transformación NLTK: pln-fing-udelar"
        ),
        "source_url": "https://github.com/pln-fing-udelar/wn-mcr-transform",
        "version": "MCR 3.0 (wordnet_spa.tar.gz, snapshot master 2022-10-10)",
        "level": 4,
        "upstream_url": "https://nlp.lsi.upc.edu/ (redirige a talp.upc.edu; sin descarga directa)",
        "notes": (
            "Espejo de datos MCR 3.0 transformados para NLTK. El sitio oficial UPC y "
            "adimen.si.ehu.es no resuelven (2026-12-19). Licencia original MCR 3.0: "
            "CC BY 3.0; verificar con UPC antes de redistribuir el paquete transformado."
        ),
    },
    {
        "key": "ancora_ud_es",
        "name": "AnCora UD Spanish (es_ancora)",
        "local_dir": "AnCora_UD_Spanish",
        "license": "CC-BY-4.0",
        "license_url": "https://creativecommons.org/licenses/by/4.0/",
        "authors": "Universitat de Barcelona / Centro de Lingüística Teórica / UD contributors",
        "source_url": "https://github.com/UniversalDependencies/UD_Spanish-AnCora",
        "version": "UD Spanish-AnCora (snapshot master descargado 2026-12-19)",
        "level": 4,
        "stats": {"sentences": 17662, "tokens": 580808},
        "notes": (
            "Train+dev+test. La licencia CC BY 4.0 cubre la anotación UD; los textos "
            "base pueden tener copyright de terceros: no redistribuir textos raw."
        ),
    },
    {
        "key": "spanish_gsd_ud",
        "name": "Spanish GSD UD (es_gsd)",
        "local_dir": "Spanish_GSD_UD",
        "license": "CC-BY-SA-4.0",
        "license_url": "https://creativecommons.org/licenses/by-sa/4.0/",
        "authors": "Universal Dependencies contributors (origen Google UD)",
        "source_url": "https://github.com/UniversalDependencies/UD_Spanish-GSD",
        "version": "UD Spanish-GSD (snapshot master descargado 2026-12-19)",
        "level": 4,
        "stats": {"sentences": 16013, "tokens": 440184},
        "notes": (
            "Train+dev+test. ShareAlike 4.0: compatibilidad con EUPL-1.2 requiere "
            "verificación; usar en pipeline separado si se distribuye el derivado."
        ),
    },
    {
        "key": "spanish_pud_ud",
        "name": "Spanish PUD UD (es_pud)",
        "local_dir": "Spanish_PUD_UD",
        "license": "CC-BY-SA-3.0",
        "license_url": "https://creativecommons.org/licenses/by-sa/3.0/",
        "authors": "Universal Dependencies contributors (CoNLL 2017 PUD)",
        "source_url": "https://github.com/UniversalDependencies/UD_Spanish-PUD",
        "version": "UD Spanish-PUD (snapshot master descargado 2026-12-19)",
        "level": 4,
        "stats": {"sentences": 1000, "tokens": 23750},
        "notes": (
            "Solo test (noticias + Wikipedia). Si se usa para entrenar, emplear "
            "validación cruzada de 10 pliegues."
        ),
    },
    {
        "key": "tatoeba_es",
        "name": "Tatoeba ES (frases y enlaces spa-eng)",
        "local_dir": "Tatoeba_ES",
        "license": "CC-BY-2.0-FR",
        "license_url": "https://creativecommons.org/licenses/by/2.0/fr/",
        "authors": "Tatoeba contributors",
        "source_url": "https://downloads.tatoeba.org/exports/per_language/spa/",
        "version": "Export diario 2026-12-19",
        "level": 4,
        "stats": {"sentences": 444524},
        "notes": (
            "spa_sentences.tsv.bz2 (444.524 frases), spa_sentences_detailed.tsv.bz2 "
            "y spa-eng_links.tsv.bz2. Audio excluido: tiene licencias propias."
        ),
    },
    {
        "key": "tdx_thesis_es",
        "name": "TDX Thesis Spanish Corpus",
        "local_dir": "TDX_Thesis_Spanish_Corpus",
        "license": "CC-BY-4.0",
        "license_url": "https://creativecommons.org/licenses/by/4.0/",
        "authors": (
            "Petrea, Paul Andrei; de Gibert Bonet, Ona; Rodriguez-Penagos, Carlos Gerardo; "
            "Villegas, Marta (SEDIA, 2022)"
        ),
        "source_url": "https://zenodo.org/records/7313149",
        "doi": "10.5281/zenodo.7313149",
        "version": "2022-10-26 (v1)",
        "level": 4,
        "stats": {"tokens": 248676517, "sentences": 8156059, "documents": 9790},
        "provider_md5": {"tdx_es.txt": "c38ee282c65aee890db1d2491e5a45d7"},
        "notes": (
            "tdx_es.txt (1,59 GB). Empaquetado bajo CC BY 4.0; el README oficial está "
            "en el registro Zenodo. Las tesis originales pueden tener derechos de "
            "terceros: no redistribuir textos raw."
        ),
    },
    {
        "key": "spanish_nlp_corpus",
        "name": "Spanish text corpus for NLP/linguistics research",
        "local_dir": "Spanish_NLP_Corpus",
        "license": "CC-BY-4.0",
        "license_url": "https://creativecommons.org/licenses/by/4.0/",
        "authors": "Héctor Fabio Cadavid Rengifo",
        "source_url": "https://zenodo.org/records/4319957",
        "doi": "10.5281/zenodo.4319957",
        "version": "2009-12-01 (v1)",
        "level": 4,
        "stats": {"lines": 6075660, "uncompressed_bytes": 498611433},
        "provider_md5": {"sentences.txt.zip": "e036b447a0e4364519a9a58acda17188"},
        "not_downloaded": {
            "raw-data.dat.zip": {
                "bytes": 223780572,
                "md5": "e6e8a3875da4b14f32ad394186220041",
                "reason": "opcional (salida cruda de extracción); no necesario para v1",
            }
        },
        "notes": (
            "sentences.txt (6.075.660 líneas, 498,6 MB) extraído de Wikipedia 2009. "
            "Texto subyacente de Wikipedia: añadir atribución a contribuidores de Wikipedia."
        ),
    },
    {
        "key": "wikipedia_es",
        "name": "Wikipedia ES dump (eswiki, lote multistream 1)",
        "local_dir": "Wikipedia_ES",
        "license": "CC-BY-SA-4.0",
        "license_url": "https://creativecommons.org/licenses/by-sa/4.0/",
        "authors": "Wikimedia Foundation / contribuidores de Wikipedia en español",
        "source_url": "https://dumps.wikimedia.org/eswiki/latest/",
        "version": "eswiki-latest multistream lote 1 (p1p159400, dump 2026-12-02)",
        "level": 4,
        "stats": {
            "index_entries": 70084,
            "pages_range": "p1-p159400",
            "coverage": "muestra parcial (lote 1 de N; dump completo multi-GB no descargado)",
        },
        "notes": (
            "Muestra representativa: chunk XML multistream1 (322,8 MB bz2) + índice 1 "
            "(70.084 entradas). Licencia CC BY-SA 4.0 (+ GFDL en contribuciones históricas): "
            "atribución a contribuidores de Wikipedia y ShareAlike; verificar compatibilidad "
            "con EUPL-1.2 antes de distribuir derivados. No redistribuir textos raw."
        ),
    },
]

PENDING: list[dict[str, Any]] = []


def sha256_file(path: Path) -> str:
    """Calcula el SHA-256 de un archivo por bloques."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(CHUNK_SIZE), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_manifest(spec: dict[str, Any]) -> dict[str, Any]:
    """Construye el manifiesto de un recurso a partir de los archivos presentes."""
    local_root = RAW_DIR / spec["local_dir"]
    provider_md5: dict[str, str] = spec.get("provider_md5", {})
    files: list[dict[str, Any]] = []
    total_bytes = 0
    if local_root.is_dir():
        for path in sorted(local_root.rglob("*")):
            if not path.is_file() or path.name in IGNORED_NAMES:
                continue
            rel = path.relative_to(local_root).as_posix()
            size = path.stat().st_size
            total_bytes += size
            entry: dict[str, Any] = {
                "path": rel,
                "bytes": size,
                "sha256": sha256_file(path),
            }
            if rel in provider_md5:
                md5 = provider_md5[rel]
                entry["provider_md5"] = md5
                entry["provider_md5_matches"] = (
                    hashlib.md5(path.read_bytes(), usedforsecurity=False).hexdigest() == md5
                )
            files.append(entry)
    status = "downloaded" if files else "missing"
    manifest: dict[str, Any] = {
        "key": spec["key"],
        "name": spec["name"],
        "license": spec["license"],
        "license_url": spec["license_url"],
        "authors": spec["authors"],
        "source_url": spec["source_url"],
        "version": spec["version"],
        "level": spec["level"],
        "retrieval_date": RETRIEVAL_DATE,
        "local_path": f"data/raw/{spec['local_dir']}",
        "status": status,
        "file_count": len(files),
        "total_bytes": total_bytes,
        "files": files,
    }
    for optional in ("doi", "upstream_url", "stats", "notes", "not_downloaded"):
        if optional in spec:
            manifest[optional] = spec[optional]
    return manifest


def write_json(path: Path, payload: dict[str, Any]) -> None:
    """Escribe JSON UTF-8 con indentación estable."""
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=False) + "\n"
    path.write_text(text, encoding="utf-8", newline="\n")


def cmd_generate(selected: list[str] | None) -> int:
    """Genera manifiestos y el índice global."""
    manifests: list[dict[str, Any]] = []
    for spec in SOURCES:
        if selected and spec["key"] not in selected:
            continue
        manifest = build_manifest(spec)
        if manifest["status"] != "downloaded":
            print(f"[WARN] {spec['key']}: sin archivos en data/raw/{spec['local_dir']}")
        write_json(MANIFEST_DIR / f"{spec['key']}.manifest.json", manifest)
        manifests.append(manifest)
        print(
            f"[OK] {spec['key']}: {manifest['file_count']} archivos, "
            f"{manifest['total_bytes']} bytes"
        )
    if not selected:
        index = {
            "schema_version": "1.0",
            "generated_on": RETRIEVAL_DATE,
            "hash_algorithm": "SHA-256",
            "manifest_count": len(manifests),
            "downloaded_count": sum(m["status"] == "downloaded" for m in manifests),
            "total_files": sum(m["file_count"] for m in manifests),
            "total_bytes": sum(m["total_bytes"] for m in manifests),
            "resources": [
                {
                    "key": m["key"],
                    "name": m["name"],
                    "license": m["license"],
                    "version": m["version"],
                    "status": m["status"],
                    "file_count": m["file_count"],
                    "total_bytes": m["total_bytes"],
                    "manifest": f"data/manifests/{m['key']}.manifest.json",
                }
                for m in manifests
            ],
            "pending": PENDING,
        }
        write_json(MANIFEST_DIR / "INDEX.json", index)
        print(f"[OK] INDEX.json: {len(manifests)} manifiestos")
    return 0


def cmd_check(selected: list[str] | None) -> int:
    """Verifica que los hashes de los archivos coinciden con los manifiestos."""
    errors = 0
    for spec in SOURCES:
        if selected and spec["key"] not in selected:
            continue
        manifest_path = MANIFEST_DIR / f"{spec['key']}.manifest.json"
        if not manifest_path.is_file():
            print(f"[FAIL] {spec['key']}: manifiesto ausente")
            errors += 1
            continue
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        for entry in manifest["files"]:
            file_path = RAW_DIR / spec["local_dir"] / entry["path"]
            if not file_path.is_file():
                print(f"[FAIL] {spec['key']}/{entry['path']}: archivo ausente")
                errors += 1
                continue
            actual = sha256_file(file_path)
            if actual != entry["sha256"]:
                print(f"[FAIL] {spec['key']}/{entry['path']}: SHA-256 no coincide")
                errors += 1
            else:
                print(f"[OK] {spec['key']}/{entry['path']}: {actual[:16]}…")
    if not selected:
        index_path = MANIFEST_DIR / "INDEX.json"
        if not index_path.is_file():
            print("[FAIL] INDEX.json ausente")
            errors += 1
    return 1 if errors else 0


def main(argv: list[str]) -> int:
    """Punto de entrada CLI."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verifica hashes existentes en lugar de regenerar manifiestos",
    )
    parser.add_argument(
        "--resource",
        action="append",
        choices=[spec["key"] for spec in SOURCES],
        help="Limita la operación a un recurso (repetible)",
    )
    args = parser.parse_args(argv)
    if args.check:
        return cmd_check(args.resource)
    return cmd_generate(args.resource)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
