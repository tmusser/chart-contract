import json

import pytest

from chart_contract.cli import main


def test_demo_round_trip(tmp_path, capsys):
    target = tmp_path / "charts"
    assert main(["demo", "--format", "json", "--export", str(target)]) == 0
    cases = json.loads(capsys.readouterr().out)
    assert [case["report"]["verdict"] for case in cases] == ["BLOCK", "REVIEW", "READY"]
    for case in cases:
        path = target / (case["name"] + ".vl.json")
        assert json.loads(path.read_text()) == case["spec"]
        assert case["spec"]["data"] == cases[0]["spec"]["data"]
        assert case["spec"]["usermeta"] == cases[0]["spec"]["usermeta"]
        main(["audit", "spec", str(path), "--format", "json"])
        assert json.loads(capsys.readouterr().out) == case["report"]

    edited = target / "clear.vl.json"
    edited.write_text("my changes")
    with pytest.raises(SystemExit) as error:
        main(["demo", "--export", str(target)])
    assert error.value.code == 2
    assert edited.read_text() == "my changes"


@pytest.mark.parametrize("options", [[], ["--format", "markdown"]])
def test_demo_is_read_only(options, monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)
    assert main(["demo", *options]) == 0
    output = capsys.readouterr().out
    assert "scale.bar.nonzero_baseline" in output
    assert "## READY" in output if options else "READY | clear" in output
    assert not list(tmp_path.iterdir())
