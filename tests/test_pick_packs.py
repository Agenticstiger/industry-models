"""validate-contracts checks only the packs a change touches, and every pack when the validator changes."""

import importlib.util
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
_SPEC = importlib.util.spec_from_file_location("pick_packs", ROOT / ".github" / "scripts" / "pick_packs.py")
pick_packs = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(pick_packs)

ALL = [p["pack"] for p in pick_packs.PACKS]


def names(selected):
    return [p["pack"] for p in selected]


def test_a_change_inside_one_pack_validates_that_pack_only():
    selected, _ = pick_packs.pick("push", ["telecom/gold/a.fluid.yaml", "README.md"])
    assert names(selected) == ["telecom"]


def test_changes_in_two_packs_validate_both():
    selected, _ = pick_packs.pick("pull_request", ["health-care/x.yaml", "cvm-marketing/silver/b.fluid.yaml"])
    assert sorted(names(selected)) == ["cvm-marketing", "health-care"]


def test_a_change_outside_the_packs_and_the_validator_validates_no_pack():
    selected, _ = pick_packs.pick("pull_request", ["site/index.html", "tools/check_packs.py", "README.md"])
    assert selected == []


def test_a_validator_change_validates_every_pack():
    for path in pick_packs.VALIDATOR_PATHS:
        selected, _ = pick_packs.pick("push", [path + ("x.py" if path.endswith("/") else "")])
        assert names(selected) == ALL, path


def test_a_contract_outside_every_pack_validates_every_pack_and_warns(capsys):
    selected, _ = pick_packs.pick("push", ["retail/bronze/a.fluid.yaml"])
    assert names(selected) == ALL
    assert "::warning file=retail/bronze/a.fluid.yaml::" in capsys.readouterr().out


def test_schedule_dispatch_and_an_unknown_diff_validate_every_pack():
    assert names(pick_packs.pick("schedule", None)[0]) == ALL
    assert names(pick_packs.pick("workflow_dispatch", None)[0]) == ALL
    assert names(pick_packs.pick("push", None)[0]) == ALL


def test_an_unusable_base_sha_means_no_diff():
    assert pick_packs.changed_files("") is None
    assert pick_packs.changed_files("0" * 40) is None
    assert pick_packs.changed_files("not-a-sha") is None


def test_the_picker_and_validate_contracts_sh_name_the_same_packs():
    script = (ROOT / ".github" / "scripts" / "validate_contracts.sh").read_text(encoding="utf-8")
    default = re.search(r"else PACKS=\(([^)]*)\)", script).group(1).split()
    assert sorted(default) == sorted(ALL)


def test_every_top_level_folder_holding_contracts_is_a_known_pack():
    folders = {p.relative_to(ROOT).parts[0] for p in ROOT.glob("*/**/*.fluid.yaml")}
    assert folders <= set(ALL), sorted(folders - set(ALL))
