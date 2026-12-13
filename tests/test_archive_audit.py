"""Check semantic replay independently from transport integrity."""

import hashlib
import json
import zipfile

import pytest

from src.baseline import EVIDENCE
from src.reproducibility import verify_archive


def package(tmp_path, change=None):
    files = {p.name: p.read_bytes() for p in (EVIDENCE / "simulation").iterdir()}
    manifest = json.loads(files.pop("manifest.json"))
    if change:
        change(files)
    for key, data in files.items():
        manifest["files"][key] = {"size": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    path = tmp_path / "sample.zip"
    with zipfile.ZipFile(path, "w") as archive:
        for name, data in files.items():
            archive.writestr(name, data)
        archive.writestr("manifest.json", json.dumps(manifest))
    return path


@pytest.mark.parametrize("name,before,after", [
    ("raw_signals.csv", b"signal_id", b"index"),
    ("classified_signals.csv", b"numpy_accepted", b"loop_again"),
    ("simulation_summary.json", b"621", b"622"),
    ("simulation_summary.json", b"93.79", b"93.78"),
    ("environment.json", b'"seed": 42', b'"seed": 43'),
    ("classified_signals.csv", b"Rejected", b"Accepted"),
    ("classified_signals.csv", b"False,False", b"True,False"),
    ("raw_signals.csv", b"\n1,", b"\n2,"),
])
def test_replay_rejects_inconsistent_but_rehashed_data(tmp_path, name, before, after):
    def change(files):
        assert before in files[name]
        files[name] = files[name].replace(before, after, 1)

    path = package(tmp_path, change)
    verify_archive(path)
    with pytest.raises(ValueError):
        verify_archive(path, replay=True)


def test_duplicate_name(tmp_path):
    path = package(tmp_path)
    with zipfile.ZipFile(path, "a") as archive, pytest.warns(UserWarning, match="Duplicate"):
        archive.writestr("raw_signals.csv", b"")
    with pytest.raises(ValueError):
        verify_archive(path)


def test_unexpected_path(tmp_path):
    path = package(tmp_path, lambda f: f.update({"nested/other.csv": b""}))
    with pytest.raises(ValueError):
        verify_archive(path)


@pytest.mark.parametrize("value", [b"[]", b"{}", b'{"files":null}', b"x" * 65537])
def test_bad_manifest(tmp_path, value):
    path = tmp_path / "bad.zip"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("manifest.json", value)
    with pytest.raises(ValueError):
        verify_archive(path)


def test_crc_failure(tmp_path):
    path = package(tmp_path)
    content = path.read_bytes()
    assert b"signal_id" in content
    path.write_bytes(content.replace(b"signal_id", b"signal_ix", 1))
    with pytest.raises(zipfile.BadZipFile, match="CRC"):
        verify_archive(path)
