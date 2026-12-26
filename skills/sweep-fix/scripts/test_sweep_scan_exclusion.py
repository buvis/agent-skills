"""Tests for excluding an output file from a sweep scan."""
from pathlib import Path

import pytest

import sweep
from sweep_test_helpers import _plant_matches


@pytest.mark.parametrize("kind", ["rg", "astgrep"])
def test_scan_excludes_report_before_counting_hits_toward_cap(tmp_path, kind):
    repo = tmp_path / "repo"
    (repo / "sub").mkdir(parents=True)
    report = repo / "report.py"
    report.write_text("print(1)\nprint(2)\n")
    (repo / "sub" / report.name).write_text("print(3)\n")
    pattern = r"print\(" if kind == "rg" else "print($X)"

    hits, suppressed, failed = sweep.scan(
        pattern, kind, [repo], cap=1, exclude=report.resolve()
    )

    assert failed == {}
    assert suppressed == {}
    assert [(repo / hit["file"]).resolve() for hit in hits] == [
        (repo / "sub" / report.name).resolve()
    ]


def test_scan_keeps_other_repos_when_a_hit_path_cannot_be_resolved(tmp_path, monkeypatch):
    bad_repo = _plant_matches(tmp_path / "bad", "RESOLVEMARKER", 1)
    good_repo = _plant_matches(tmp_path / "good", "RESOLVEMARKER", 1)
    hit_file = next(bad_repo.glob("*.txt"))
    exclude = (tmp_path / hit_file.name).resolve()
    resolve = Path.resolve

    def resolve_hit(path, *args, **kwargs):
        if path == hit_file:
            raise OSError("cannot resolve hit path")
        return resolve(path, *args, **kwargs)

    monkeypatch.setattr(Path, "resolve", resolve_hit)

    hits, suppressed, failed = sweep.scan(
        "RESOLVEMARKER", "rg", [bad_repo, good_repo], exclude=exclude
    )

    assert [hit["repo"] for hit in hits] == [str(good_repo)]
    assert suppressed == {}
    assert failed == {str(bad_repo): "cannot resolve hit path"}
