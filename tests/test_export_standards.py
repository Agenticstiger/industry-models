"""tools/export_standards.py: pack discovery always; one real ODCS/ODPS export when the Forge Engine is installed."""

import importlib.util
import json
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
_SPEC = importlib.util.spec_from_file_location("export_standards", ROOT / "tools" / "export_standards.py")
export_standards = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(export_standards)


def test_every_indexed_pack_is_found():
    indexed = {p["path"] for p in json.loads((ROOT / "pack-index.json").read_text(encoding="utf-8"))["packs"]}
    assert indexed <= set(export_standards.packs_with_contracts())


def test_non_pack_directories_are_skipped():
    found = set(export_standards.packs_with_contracts())
    assert not found & {"tools", "tests", "skills", "standards", "workbench", ".github"}


def test_an_unknown_pack_is_refused(monkeypatch, capsys):
    pytest.importorskip("fluid_build.providers.odps_standard", reason="needs the Forge Engine")
    monkeypatch.setenv("FLUID_OWNER_EMAIL", "validation-only@example.invalid")
    assert export_standards.main(["no-such-pack"]) == 2
    assert "no contracts" in capsys.readouterr().err


def test_one_contract_exports_clean(monkeypatch):
    pytest.importorskip("fluid_build.providers.odps_standard", reason="needs the Forge Engine")
    monkeypatch.setenv("FLUID_OWNER_EMAIL", "validation-only@example.invalid")
    monkeypatch.chdir(ROOT)
    contract = export_standards.contracts_of("hr-workforce")[0]
    result = export_standards.check_contract(str(contract.relative_to(ROOT)))
    assert result["problems"] == []
    assert result["odcs"] >= 1 and result["odps"] == 1
