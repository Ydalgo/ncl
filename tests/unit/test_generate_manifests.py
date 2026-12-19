# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

# ruff: noqa: PLR2004

"""Tests de los manifiestos SHA-256 de recursos."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import generate_manifests as manifests

REPO_ROOT = Path(__file__).resolve().parents[2]


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def test_registry_has_eight_downloaded_sources_and_no_pending() -> None:
    keys = [spec["key"] for spec in manifests.SOURCES]

    assert len(keys) == 8
    assert len(set(keys)) == 8
    assert manifests.PENDING == []
    assert "wikipedia_es" in keys
    wikipedia = next(spec for spec in manifests.SOURCES if spec["key"] == "wikipedia_es")
    assert wikipedia["license"] == "CC-BY-SA-4.0"
    assert wikipedia["local_dir"] == "Wikipedia_ES"


def test_index_and_manifests_are_consistent() -> None:
    index = _read_json(manifests.MANIFEST_DIR / "INDEX.json")

    assert index["hash_algorithm"] == "SHA-256"
    assert index["manifest_count"] == 8
    assert index["downloaded_count"] == 8
    assert index["pending"] == []

    total_files = 0
    total_bytes = 0
    for resource in index["resources"]:
        manifest_path = REPO_ROOT / resource["manifest"]
        assert manifest_path.is_file(), resource["manifest"]
        manifest = _read_json(manifest_path)
        assert manifest["key"] == resource["key"]
        assert manifest["status"] == "downloaded"
        assert manifest["file_count"] == len(manifest["files"]) == resource["file_count"]
        assert manifest["total_bytes"] == sum(f["bytes"] for f in manifest["files"])
        assert manifest["total_bytes"] == resource["total_bytes"]
        for entry in manifest["files"]:
            assert len(entry["sha256"]) == 64
            assert entry["bytes"] >= 0
        total_files += manifest["file_count"]
        total_bytes += manifest["total_bytes"]

    assert index["total_files"] == total_files
    assert index["total_bytes"] == total_bytes


def test_wikipedia_manifest_matches_verified_sample() -> None:
    manifest = _read_json(manifests.MANIFEST_DIR / "wikipedia_es.manifest.json")
    files = {entry["path"]: entry for entry in manifest["files"]}

    xml_name = "eswiki-latest-pages-articles-multistream1.xml-p1p159400.bz2"
    index_name = "eswiki-latest-pages-articles-multistream-index1.txt-p1p159400.bz2"
    assert manifest["status"] == "downloaded"
    assert manifest["total_bytes"] == 323_419_235
    assert files[xml_name]["bytes"] == 322_796_308
    assert files[xml_name]["sha256"].startswith("d0a11f7a69c84d8f")
    assert files[index_name]["bytes"] == 622_927
    assert files[index_name]["sha256"].startswith("59a4ce764710e73d")
    assert manifest["stats"]["index_entries"] == 70_084


def test_build_manifest_hashes_files_and_ignores_placeholders(
    tmp_path: Path, monkeypatch: Any
) -> None:
    source_dir = tmp_path / "Demo_Source"
    nested = source_dir / "sub"
    nested.mkdir(parents=True)
    (source_dir / "a.txt").write_bytes(b"hola")
    (nested / "b.bin").write_bytes(b"mundo")
    (source_dir / ".gitkeep").write_text("", encoding="utf-8")
    (source_dir / "README_LOCAL.md").write_text("nota local", encoding="utf-8")
    monkeypatch.setattr(manifests, "RAW_DIR", tmp_path)

    spec = {
        "key": "demo",
        "name": "Demo",
        "local_dir": "Demo_Source",
        "license": "CC-BY-4.0",
        "license_url": "https://creativecommons.org/licenses/by/4.0/",
        "authors": "Demo",
        "source_url": "https://example.invalid/demo",
        "version": "1",
        "level": 4,
    }
    manifest = manifests.build_manifest(spec)

    assert manifest["status"] == "downloaded"
    assert manifest["file_count"] == 2
    assert manifest["total_bytes"] == len(b"hola") + len(b"mundo")
    assert [entry["path"] for entry in manifest["files"]] == ["a.txt", "sub/b.bin"]
    expected_hash = hashlib.sha256(b"hola").hexdigest()
    assert manifest["files"][0]["sha256"] == expected_hash
    assert manifest["files"][0]["bytes"] == 4


def test_build_manifest_reports_missing_and_provider_md5(tmp_path: Path, monkeypatch: Any) -> None:
    monkeypatch.setattr(manifests, "RAW_DIR", tmp_path)
    spec: dict[str, Any] = {
        "key": "demo",
        "name": "Demo",
        "local_dir": "Ausente",
        "license": "CC-BY-4.0",
        "license_url": "https://creativecommons.org/licenses/by/4.0/",
        "authors": "Demo",
        "source_url": "https://example.invalid/demo",
        "version": "1",
        "level": 4,
    }
    assert manifests.build_manifest(spec)["status"] == "missing"

    folder = tmp_path / "Con_MD5"
    folder.mkdir()
    payload = b"contenido"
    (folder / "dato.txt").write_bytes(payload)
    spec["local_dir"] = "Con_MD5"
    spec["provider_md5"] = {"dato.txt": hashlib.md5(payload).hexdigest()}
    manifest = manifests.build_manifest(spec)
    entry = manifest["files"][0]
    assert entry["provider_md5_matches"] is True
