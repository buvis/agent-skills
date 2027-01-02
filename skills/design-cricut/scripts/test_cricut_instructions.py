"""Check the operator's README against the files that go to Design Space."""

import subprocess
import sys
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[1]
CHECKER = SKILL / "scripts/check_instructions.py"
HEADER = """| File | Layer | Shape | Operation | Colour or tool | Attach |
|---|---|---|---|---|---|
"""
CUT = '<path id="cut" fill="#ffffff" d="M 0 0 L 10 0 L 10 10 L 0 10 Z"/>'
PEN = '<path id="pen-blue" fill="none" stroke="#0000ff" stroke-width="0.4" d="M 2 3 L 4 3"/>'
SCORE = '<path id="score" fill="none" stroke="#ff0000" d="M 5 0 L 5 10"/>'
CARD = (
    HEADER
    + """| [Card](card.svg) | cut | Square | Basic Cut | White card | Card |
| [Card](card.svg) | pen-blue | Line | Pen | Blue 0.4 mm | Card |
| [Card](card.svg) | score | Fold | Score | Scoring tool | Card |

1. Upload card.svg. Set Operation to Basic Cut for the square.
2. Select the line. Set Operation to Pen. Click the colour square. Select Blue 0.4 mm.
3. Set the fold to Score. Select the square, line and fold. Click Attach.
4. Click Make. Set Mirror off. Stop if the mat preview shows a separate line.
"""
)


def write_upload(path: Path, layers: str) -> Path:
    path.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="10mm" height="10mm" '
        f'viewBox="0 0 10 10">{layers}</svg>',
        encoding="utf-8",
    )
    return path


def check(*files: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(CHECKER), *map(str, files)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


def test_every_design_uses_the_checked_steps_in_both_places():
    skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    assert "check_instructions.py" in skill
    assert "project README.md and the reply" in skill
    assert "cut-only" in skill and "Simplified Technical English" in skill


def test_choose_the_project_repository_before_writing_artwork():
    skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    before_design = skill.split("## Design and verify", 1)[0]
    setup = before_design.split("## Choose the project repository", 1)[1]
    assert "~/" not in setup and "github.com/" not in setup and "cricut-projects" not in setup
    assert "git rev-parse --show-toplevel" in setup and "visibility" in setup
    assert "AGENTS.md" in setup and "README.md" in setup
    assert "Cricut fonts" in setup and "private remote" in setup
    assert "uncertain" in setup and "public" in setup


def test_deliver_only_the_requested_pieces_directly_in_the_project_folder():
    skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    assert "Do not make or recommend test cuts" in skill
    assert "directly in the project folder" in skill
    assert "metric units only" in skill
    desktop = (SKILL / "references/design-space.md").read_text(encoding="utf-8")
    assert "Settings → Canvas → Units → Metric" in desktop
    for guide in (SKILL / "references").glob("*.md"):
        text = guide.read_text(encoding="utf-8")
        for obsolete in ("test.svg", "make_coupon.py", "on a scrap", "physical coupon"):
            assert obsolete not in text, guide.name


def test_cut_only_layers_need_steps_for_both_separate_and_attached_pieces(tmp_path):
    single = write_upload(tmp_path / "single.svg", CUT)
    pair = write_upload(
        tmp_path / "pair.svg",
        '<path id="cut-a" fill="#ffffff" d="M 0 0 L 4 0 L 4 10 L 0 10 Z"/>'
        '<path id="cut-b" fill="#ffffff" d="M 6 0 L 10 0 L 10 10 L 6 10 Z"/>',
    )
    table = (
        HEADER
        + """| [Single](single.svg) | cut | Square | Basic Cut | White vinyl | None |
| [Set](pair.svg) | cut-a | Left | Basic Cut | White vinyl | Pair |
| [Set](pair.svg) | cut-b | Right | Basic Cut | White vinyl | Pair |
"""
    )
    readme = tmp_path / "README.md"
    assert "README.md" in check(single, pair).stderr
    readme.write_text(table, encoding="utf-8")
    assert check(single, pair).returncode == 1
    steps = """
1. Upload the square. Set Operation to Basic Cut. Skip Attach for the single square.
2. Upload the pair separately. Select both layers. Click Attach.
3. Click Make. Set Mirror off. Stop if the mat preview shows two mats.
"""
    readme.write_text(table + steps, encoding="utf-8")
    result = check(single, pair)
    assert result.returncode == 0, result.stderr
    assert result.stdout == table + steps
    readme.write_text(table + steps.replace("Click Attach.", "Click Group."), encoding="utf-8")
    assert "Attach" in check(single, pair).stderr


def test_prints_checked_pen_and_score_instructions_for_the_reply(tmp_path):
    path = write_upload(tmp_path / "card.svg", CUT + PEN + SCORE)
    (tmp_path / "preview.svg").write_bytes(path.read_bytes())
    guide = '<img src="preview.svg" width="520">\nFind "1" in the preview.\n' + CARD
    (tmp_path / "README.md").write_text(guide, encoding="utf-8")
    result = check(path)
    assert result.returncode == 0, result.stderr
    assert result.stdout == guide


def test_export_requires_metric_dimensions_even_when_the_guide_is_metric(tmp_path):
    path = write_upload(tmp_path / "card.svg", CUT + PEN + SCORE)
    (tmp_path / "README.md").write_text(CARD, encoding="utf-8")
    svg = path.read_text(encoding="utf-8").replace("10mm", "0.3937007874in")
    path.write_text(svg, encoding="utf-8")
    assert "metric" in check(path).stderr


@pytest.mark.parametrize(
    ("before", "after", "problem"),
    [
        ("pen-blue", "pen-green", "pen-blue"),
        ("| Pen |", "| Basic Cut |", "Pen"),
        ("| Blue 0.4 mm |", "| 0.4 mm |", "colour"),
        ("| Blue 0.4 mm |", "| Blue 1 mm |", "0.4 mm"),
        ("Select Blue 0.4 mm", "Select Red 0.4 mm", "Blue 0.4 mm"),
        ("Scoring tool | Card", "Scoring tool | None", "Attach"),
        ("Blue 0.4 mm | Card", "Blue 0.4 mm | Other", "Attach"),
        ("Click Attach.", "Click Group.", "Attach"),
        ("mat preview", "screen", "preview"),
        ("Click the colour square.", "", "colour"),
        ("Upload card.svg.", "Extract the ZIP file. Upload card.svg.", "ZIP"),
        ("Upload card.svg.", "Make a test cut on a scrap. Upload card.svg.", "test cut"),
        ("Upload card.svg.", "Open [preview](missing.svg). Upload card.svg.", "missing.svg"),
        ("Click Make.", "Choose a 12 × 12 in mat. Click Make.", "metric"),
        ("Click Make.", "Choose a 12-inch mat. Click Make.", "metric"),
        ("Click Make.", 'Choose a 12" mat. Click Make.', "metric"),
        ("Click Make.", "Set the width to 1.3 in. Click Make.", "metric"),
    ],
)
def test_rejects_missing_or_stale_operator_instructions(tmp_path, before, after, problem):
    path = write_upload(tmp_path / "card.svg", CUT + PEN + SCORE)
    (tmp_path / "README.md").write_text(CARD.replace(before, after), encoding="utf-8")
    result = check(path)
    assert result.returncode == 1
    assert problem in result.stderr
    assert not result.stdout


def test_removing_a_layer_also_requires_removing_its_row(tmp_path):
    path = write_upload(tmp_path / "card.svg", CUT + PEN)
    (tmp_path / "README.md").write_text(CARD, encoding="utf-8")
    result = check(path)
    assert result.returncode == 1
    assert "score" in result.stderr
