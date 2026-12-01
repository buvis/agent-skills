"""Exercise the same on-disk files and commands a designer uses."""

import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).parent
OUTLINE = "M0 0 L40 0 L40 20 L0 20 Z"
HOLES = "M5 5 L5 10 L7 10 L7 5 Z M10 5 L10 10 L12 10 L12 5 Z"
CUT = f'<path id="cut" fill="#ffffff" d="{OUTLINE} {HOLES}"/>'
PEN = '<path id="pen-blue" fill="none" stroke="#0000ff" stroke-width="0.4" d="M2 3 L38 3"/>'


def run_tool(name: str, *args: object) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / name), *map(str, args)],
        capture_output=True,
        text=True,
        check=False,
    )


def write_svg(
    path: Path,
    layers: str = CUT + PEN,
    width: str = "40mm",
    height: str = "20mm",
    view: str = "0 0 40 20",
) -> Path:
    path.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="{view}">{layers}</svg>',
        encoding="utf-8",
    )
    return path


def test_measures_exported_cut_and_ink_edges(tmp_path: Path) -> None:
    result = run_tool("check_design.py", write_svg(tmp_path / "card.svg"), "--size-mm", 40, 20)
    assert result.returncode == 0, result.stderr
    for value in (
        "hole diameter 2.000",
        "bridge 3.000",
        "holes 1 and 2",
        "edge 5.000",
        "ink clearance 1.800",
        "1 stroke,",
        "36.000 mm",
    ):
        assert value in result.stdout


@pytest.mark.parametrize(
    ("layers", "message"),
    [
        (CUT.replace("L0 20 Z", "L0 20"), "closed"),
        (CUT.replace("L5 10 L7 10 L7 5", "L7 5 L7 10 L5 10"), "winding"),
        (CUT.replace("L7 10 L7 5", "L6 10 L6 5"), "hole diameter"),
        (CUT.replace("M10 5 L10 10", "M8 5 L8 10"), "bridge"),
        (CUT.replace("M5 5 L5 10", "M1 5 L1 10"), "edge"),
        (CUT.replace("M10 5 L10 10", "M6 5 L6 10"), "invalid"),
        (CUT + PEN.replace("M2 3 L38 3", "M2 8 L38 8"), "leaves material"),
        (CUT + PEN.replace("M2 3 L38 3", "M2 1.1 L38 1.1"), "ink clearance"),
        (CUT + PEN.replace('d="M', 'transform="scale(2)" d="M'), "transform"),
        (CUT.replace("M5 5", "m5 5"), "path"),
        (CUT.replace("L7 10", "C5 15 7 15 7 10"), "path"),
        (CUT + "<text>abc</text>", "path"),
        (CUT.replace("L40 0", "L41 0"), "viewBox"),
        (CUT + PEN.replace("L38 3", "L38 3 Z"), "open"),
        (
            '<path id="cut" fill="#fff" d="M0 0 L10 0 L10 6 L18 6 L18 0 L30 0 '
            'L30 15 L18 15 L18 7 L10 7 L10 15 L0 15 Z"/>',
            "erosion",
        ),
    ],
)
def test_rejects_unsuitable_export(tmp_path: Path, layers: str, message: str) -> None:
    result = run_tool("check_design.py", write_svg(tmp_path / "bad.svg", layers))
    assert result.returncode != 0
    assert message in result.stderr


def test_score_can_reach_edge_but_cannot_cross_void(tmp_path: Path) -> None:
    score = '<path id="score" fill="none" stroke="#f00" d="M0 14 L40 14"/>'
    path = write_svg(tmp_path / "fold.svg", CUT + score)
    assert run_tool("check_design.py", path).returncode == 0
    write_svg(path, CUT + score.replace("14", "8"))
    assert "leaves material" in run_tool("check_design.py", path).stderr


@pytest.mark.parametrize("width", ["0", "-1", "nan", "unset", "1_0"])
def test_score_requires_visible_numeric_stroke(tmp_path: Path, width: str) -> None:
    score = f'<path id="score" fill="none" stroke="#f00" stroke-width="{width}" d="M0 14 L40 14"/>'
    result = run_tool("check_design.py", write_svg(tmp_path / "fold.svg", CUT + score))
    assert result.returncode != 0
    assert "stroke-width" in result.stderr


def test_scales_inches_and_checks_actual_outline_size(tmp_path: Path) -> None:
    path = write_svg(tmp_path / "inch.svg", CUT, "4in", "2in")
    assert run_tool("check_design.py", path, "--size-mm", 101.6, 50.8).returncode == 0
    assert "expected" in run_tool("check_design.py", path, "--size-mm", 40, 20).stderr
    write_svg(path, CUT.replace("L40 0 L40 20", "L39 0 L39 20"))
    assert "expected" in run_tool("check_design.py", path, "--size-mm", 40, 20).stderr


def test_long_mat_and_usable_stock_are_distinct_limits(tmp_path: Path) -> None:
    layers = '<path id="cut" fill="#fff" d="M0 0 L20 0 L20 590 L0 590 Z"/>'
    path = write_svg(tmp_path / "long.svg", layers, "20mm", "590mm", "0 0 20 590")
    assert "mat" in run_tool("check_design.py", path).stderr
    assert run_tool("check_design.py", path, "--mat", "12x24").returncode == 0
    assert (
        "stock"
        in run_tool("check_design.py", path, "--mat", "12x24", "--usable-mm", 20, 589).stderr
    )


def test_coupon_is_measurable_and_preserves_existing_file(tmp_path: Path) -> None:
    path = tmp_path / "coupon.svg"
    first = run_tool("make_coupon.py", path)
    assert first.returncode == 0, first.stderr
    result = run_tool("check_design.py", path, "--size-mm", 60, 30)
    assert result.returncode == 0, result.stderr
    assert "hole diameter 1.600" in result.stdout and "bridge 1.800" in result.stdout
    assert "6 holes" in result.stdout
    assert ET.parse(path).getroot().get("width") == "60mm"
    path.write_text("existing version", encoding="utf-8")
    assert run_tool("make_coupon.py", path).returncode != 0
    assert path.read_text(encoding="utf-8") == "existing version"
