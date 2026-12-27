"""Exercise the project commands on synthetic Design Space project folders."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parent / "cricut_projects.py"
POINTS_PER_MM = 72 / 25.4
SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="40mm" height="20mm" viewBox="0 0 40 20">'
    '<path id="cut" fill="#ffffff" d="M0 0 L40 0 L40 20 L0 20 Z"/>'
    '<path id="pen-blue" fill="none" stroke="#0000ff" stroke-width="0.4" d="M2 3 L38 3"/></svg>'
)
# One inch is 72 units, and the drawing is smaller than the page.
INCH_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="2in" height="1in" viewBox="0 0 144 72">'
    '<path id="cut" fill="#ffffff" d="M36 18 L108 18 L108 54 L36 54 Z"/></svg>'
)


def run_projects_tool(*args: object) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True, check=False
    )


def make_matrix(a: float = 1, b: float = 0, c: float = 0, d: float = 1, e: float = 0, f: float = 0) -> dict:
    return {"a": a, "b": b, "c": c, "d": d, "e": e, "f": f}


def make_layer(name: str, operation: str, size: tuple[float, float] = (40, 20), **changes: object) -> dict:
    layer = {
        "groupType": "LAYER",
        "groupVisible": True,
        "layerName": name,
        "layerOutputType": operation,
        "layerStroke": {"strokeColor": "#0000FF"},
        "layerNativeSize": {"width": size[0], "height": size[1]},
        "groupTransform": make_matrix(),
        "layerImageDetails": [{"imageSourceType": "USER_VECTOR", "imageSourceName": "my-upload"}],
    }
    return {**layer, **changes}


def make_own_layers(**pen_changes: object) -> list[dict]:
    return [make_layer("cut", "CUT"), make_layer("pen-blue", "DRAW", size=(36, 0), **pen_changes)]


def make_canvas(
    layers: list[dict] | None = None,
    upload: dict | None = None,
    top: dict | None = None,
    meta: dict | None = None,
) -> dict:
    """Build the tree that Design Space saves for one attached SVG upload: Attach set, upload group, layers."""
    upload_group = {
        "groupType": "GROUP",
        "groupTransform": make_matrix(a=POINTS_PER_MM, d=POINTS_PER_MM, e=36, f=36),
        "groupGroups": make_own_layers() if layers is None else layers,
        **(upload or {}),
    }
    top_group = {
        "groupType": "ATTACH",
        "groupNativeSize": {"width": 40 * POINTS_PER_MM, "height": 20 * POINTS_PER_MM},
        "groupTransform": make_matrix(),
        "groupGroups": [upload_group],
        **(top or {}),
    }
    return {
        "lastModified": "2026-01-02T03:04:05",
        "metaData": {"images": {"ids": [-1]}, **(meta or {})},
        "canvasRootGroup": {"groupType": "GROUP", "groupGroups": [top_group]},
    }


def write_project(account: Path, canvas_id: int, name: str, canvas: dict | None = None) -> None:
    folder = account / "Canvas" / str(canvas_id)
    folder.mkdir(parents=True)
    (folder / "Details").write_text(json.dumps({"canvasId": canvas_id, "name": name}), encoding="utf-8")
    (folder / "JSON").write_text(json.dumps({"projectName": name, **(canvas or make_canvas())}), encoding="utf-8")


def read_public_cell(tmp_path: Path, name: str) -> str:
    result = run_projects_tool("report", tmp_path)
    assert result.returncode == 0, result.stderr
    row = next(line for line in result.stdout.splitlines() if line.startswith(f"| {name} |"))
    return row.split(" | ")[-1].rstrip(" |")


def test_a_project_from_one_own_vector_upload_is_public(tmp_path: Path) -> None:
    write_project(tmp_path, 1, "own")

    assert read_public_cell(tmp_path, "own") == "yes"


@pytest.mark.parametrize(
    ("canvas", "reason"),
    [
        (
            make_canvas([make_layer("", "CUT", layerImageDetails=[{"imageSourceType": "CRICUT", "imageSourceName": "T-rex"}])]),
            "Cricut content: T-rex",
        ),
        (
            make_canvas([make_layer("cut", "CUT"), {"groupType": "TEXT", "textValue": "A name", "textFontFamilyName": "Some Font"}]),
            "text in font Some Font",
        ),
        (
            make_canvas([make_layer("cut", "CUT", layerImageDetails=[{"imageSourceType": "USER_PURCHASED", "imageSourceName": "x"}])]),
            "source type USER_PURCHASED: x",
        ),
        (make_canvas([make_layer("cut", "CUT", layerImageDetails=[{"imageSourceType": None, "imageSourceName": None}])]), "source type ?"),
        (make_canvas([make_layer("cut", "CUT", layerImageDetails=[])]), "1 layers without a source"),
        (make_canvas([]), "no layers"),
        (make_canvas([make_layer("cut", "CUT"), {"groupType": "MONOGRAM", "textValue": "AB"}]), "object type MONOGRAM"),
        (make_canvas(meta={"images": {"ids": [-1, 123456]}}), "Cricut image IDs in the project metadata"),
        (make_canvas(meta={"fonts": {"ids": [238]}}), "font IDs in the project metadata"),
    ],
    ids=["cricut-image", "text", "unknown-user-source", "source-without-type", "no-source", "no-layers", "unknown-object", "cricut-image-id", "font-id"],
)
def test_a_project_with_anything_but_own_vector_uploads_is_private(tmp_path: Path, canvas: dict, reason: str) -> None:
    write_project(tmp_path, 1, "other", canvas)

    cell = read_public_cell(tmp_path, "other")

    assert cell.startswith("no: ")
    assert reason in cell


def test_backup_copies_projects_but_never_the_login_files(tmp_path: Path) -> None:
    account = tmp_path / "LocalData" / "123"
    write_project(account, 1, "own")
    (account / "UserSessionData").mkdir()
    (account / "UserSessionData" / "LoggedInUserData").write_text("login", encoding="utf-8")
    dest = tmp_path / "repo"
    dest.mkdir()

    result = run_projects_tool("backup", dest, "--source", tmp_path / "LocalData")

    assert result.returncode == 0, result.stderr
    assert (dest / "design-space" / "Canvas" / "1" / "JSON").is_file()
    assert not (dest / "design-space" / "UserSessionData").exists()
    assert "| own |" in (dest / "PROJECTS.md").read_text(encoding="utf-8")


def test_backup_keeps_a_project_that_is_gone_from_design_space(tmp_path: Path) -> None:
    account = tmp_path / "LocalData" / "123"
    write_project(account, 1, "kept")
    write_project(account, 2, "stays")
    dest = tmp_path / "repo"
    dest.mkdir()
    run_projects_tool("backup", dest, "--source", tmp_path / "LocalData")
    for name in ("Details", "JSON"):
        (account / "Canvas" / "1" / name).unlink()
    (account / "Canvas" / "1").rmdir()

    result = run_projects_tool("backup", dest, "--source", tmp_path / "LocalData")

    assert result.returncode == 0, result.stderr
    assert (dest / "design-space" / "Canvas" / "1" / "JSON").is_file()
    assert "| kept |" in (dest / "PROJECTS.md").read_text(encoding="utf-8")


def test_backup_lists_an_unreadable_project_as_private_and_updates_the_rest(tmp_path: Path) -> None:
    account = tmp_path / "LocalData" / "123"
    write_project(account, 1, "own")
    write_project(account, 2, "broken")
    dest = tmp_path / "repo"
    dest.mkdir()
    run_projects_tool("backup", dest, "--source", tmp_path / "LocalData")
    cricut_layer = make_layer("cut", "CUT", layerImageDetails=[{"imageSourceType": "CRICUT", "imageSourceName": "T-rex"}])
    (account / "Canvas" / "1" / "JSON").write_text(json.dumps(make_canvas([cricut_layer])), encoding="utf-8")
    (account / "Canvas" / "2" / "JSON").write_text('{"projectName": ', encoding="utf-8")

    result = run_projects_tool("backup", dest, "--source", tmp_path / "LocalData")

    assert result.returncode == 2
    assert "cannot read project 2" in result.stderr
    assert "Traceback" not in result.stderr
    rows = (dest / "PROJECTS.md").read_text(encoding="utf-8").splitlines()[7:]
    assert len(rows) == 2
    assert "Cricut content: T-rex" in rows[0]
    assert rows[1].startswith("| ? | 2 |") and rows[1].endswith("| no: the project cannot be read |")


def test_the_list_names_hidden_layers_and_the_time_of_the_change(tmp_path: Path) -> None:
    write_project(tmp_path, 1, "own", make_canvas(make_own_layers(groupVisible=False)))

    result = run_projects_tool("report", tmp_path)

    assert "1 CUT, 1 DRAW (hidden: pen-blue)" in result.stdout
    assert "| 2026-01-02 03:04 |" in result.stdout


def test_backup_does_not_overwrite_a_list_that_it_did_not_write(tmp_path: Path) -> None:
    write_project(tmp_path / "LocalData" / "123", 1, "own")
    dest = tmp_path / "repo"
    dest.mkdir()
    (dest / "PROJECTS.md").write_text("# My notes\n", encoding="utf-8")

    result = run_projects_tool("backup", dest, "--source", tmp_path / "LocalData")

    assert result.returncode != 0
    assert (dest / "PROJECTS.md").read_text(encoding="utf-8") == "# My notes\n"
    assert not (dest / "design-space").exists()


@pytest.mark.parametrize("source", ["LocalData", "missing"], ids=["no-offline-project", "no-design-space-data"])
def test_backup_stops_when_there_is_nothing_to_copy(tmp_path: Path, source: str) -> None:
    (tmp_path / "LocalData" / "123" / "Canvas").mkdir(parents=True)
    dest = tmp_path / "repo"
    dest.mkdir()

    result = run_projects_tool("backup", dest, "--source", tmp_path / source)

    assert result.returncode != 0
    assert "Traceback" not in result.stderr
    assert not (dest / "PROJECTS.md").exists()


def test_a_project_that_cannot_be_read_stops_the_run_with_its_name(tmp_path: Path) -> None:
    write_project(tmp_path, 1, "own")
    (tmp_path / "Canvas" / "1" / "Details").unlink()

    result = run_projects_tool("report", tmp_path)

    assert result.returncode != 0
    assert "cannot read project 1" in result.stderr
    assert "Traceback" not in result.stderr


def test_compare_passes_when_the_project_agrees_with_its_svg(tmp_path: Path) -> None:
    write_project(tmp_path, 1, "own")
    svg = tmp_path / "design.svg"
    svg.write_text(SVG, encoding="utf-8")

    result = run_projects_tool("compare", tmp_path, "own", svg)

    assert result.returncode == 0, result.stdout + result.stderr
    assert "FAIL" not in result.stdout
    assert "RESULT: PASS own against design.svg" in result.stdout
    assert "INFO pen colour of pen-blue: #0000FF" in result.stdout
    assert "INFO the shape of a path is not compared" in result.stdout
    assert "INFO the upload name ['my-upload'] is not the file name 'design'" in result.stdout


def test_compare_measures_the_drawing_in_its_units_and_not_the_page(tmp_path: Path) -> None:
    cut = make_layer("cut", "CUT", size=(72, 36), groupTransform=make_matrix(e=-36, f=-18))
    canvas = make_canvas([cut], upload={"groupTransform": make_matrix(e=36, f=36)}, top={"groupNativeSize": {"width": 72, "height": 36}})
    write_project(tmp_path, 1, "inch", canvas)
    svg = tmp_path / "inch.svg"
    svg.write_text(INCH_SVG, encoding="utf-8")

    result = run_projects_tool("compare", tmp_path, "inch", svg)

    assert result.returncode == 0, result.stdout + result.stderr
    assert "PASS size: project 25.40 x 12.70 mm, file 25.40 x 12.70 mm" in result.stdout


@pytest.mark.parametrize(
    ("canvas", "failed_check"),
    [
        (make_canvas([make_layer("cut", "CUT"), make_layer("pen-blue", "CUT", size=(36, 0))]), "FAIL operations"),
        (make_canvas([make_layer("cut", "DRAW"), make_layer("pen-blue", "DRAW", size=(36, 0))]), "FAIL operations"),
        (make_canvas(make_own_layers(groupVisible=False)), "FAIL visible"),
        (make_canvas(top={"groupVisible": False}), "FAIL visible"),
        (make_canvas([make_layer("cut", "CUT")]), "FAIL layers"),
        (make_canvas(make_own_layers(layerImageDetails=[{"imageSourceType": "CRICUT", "imageSourceName": "T-rex"}])), "FAIL source"),
        (make_canvas(make_own_layers(layerImageDetails=[{"imageSourceType": "USER_VECTOR", "imageSourceName": "other"}])), "FAIL source"),
        (make_canvas(top={"groupType": "GROUP"}), "FAIL attach"),
        (make_canvas(upload={"groupType": "UNION"}), "FAIL combine"),
        (make_canvas(top={"groupMirrorHorizontal": True}), "FAIL mirror"),
        (make_canvas(upload={"groupTransform": make_matrix(a=-POINTS_PER_MM, d=POINTS_PER_MM)}), "FAIL mirror"),
        (make_canvas(make_own_layers(groupTransform=make_matrix(e=5))), "FAIL placement"),
        (make_canvas(make_own_layers(groupTransform=make_matrix(a=0.5, d=0.5))), "FAIL placement"),
        (make_canvas(upload={"groupTransform": make_matrix(a=2, b=2, c=-2, d=2)}), "FAIL placement"),
        (make_canvas([make_layer("cut", "CUT", size=(40, 12)), make_layer("pen-blue", "DRAW", size=(36, 0))]), "FAIL layer sizes"),
        (make_canvas(top={"groupNativeSize": {"width": 40 * POINTS_PER_MM, "height": 15 * POINTS_PER_MM}}), "FAIL size"),
        (make_canvas(top={"groupNativeSize": {"width": 30 * POINTS_PER_MM, "height": 20 * POINTS_PER_MM}}), "FAIL size"),
    ],
    ids=[
        "pen-layer-set-to-cut",
        "cut-layer-set-to-draw",
        "hidden-layer",
        "hidden-attach-set",
        "missing-layer",
        "cricut-content",
        "two-uploads",
        "not-attached",
        "united",
        "mirror-flag",
        "flipped",
        "moved-layer",
        "scaled-layer",
        "rotated",
        "changed-outline",
        "resized-height",
        "resized-width",
    ],
)
def test_compare_fails_when_the_project_drifts_from_its_svg(tmp_path: Path, canvas: dict, failed_check: str) -> None:
    write_project(tmp_path, 1, "own", canvas)
    svg = tmp_path / "design.svg"
    svg.write_text(SVG, encoding="utf-8")

    result = run_projects_tool("compare", tmp_path, "own", svg)

    assert result.returncode == 1
    assert failed_check in result.stdout
    assert "RESULT: FAIL" in result.stdout


@pytest.mark.parametrize(
    "svg_text",
    [
        SVG.replace("L38 3", "C38 3 38 3 38 3"),
        SVG.replace('id="pen-blue"', 'id="outline"'),
        SVG.replace('id="pen-blue"', 'id="cut"'),
        SVG.replace('<path id="pen-blue"', '<path transform="scale(2)" id="pen-blue"'),
        SVG.replace("</svg>", '<rect width="5" height="5"/></svg>'),
        SVG.replace('<path id="cut"', '<g><path id="cut"').replace("</svg>", "</g></svg>"),
        SVG.replace('height="20mm"', 'height="10mm"'),
        SVG.replace("L38 3", "L38"),
        SVG.replace('width="40mm" height="20mm"', 'width="0mm" height="0mm"'),
    ],
    ids=["curve", "unknown-id", "duplicate-id", "transform", "other-shape", "nested-group", "not-proportional", "odd-coordinates", "zero-size"],
)
def test_compare_refuses_an_svg_outside_the_export_contract(tmp_path: Path, svg_text: str) -> None:
    write_project(tmp_path, 1, "own")
    svg = tmp_path / "design.svg"
    svg.write_text(svg_text, encoding="utf-8")

    result = run_projects_tool("compare", tmp_path, "own", svg)

    assert result.returncode == 2
    assert "Traceback" not in result.stderr
    assert "cannot read" in result.stderr
    assert "RESULT" not in result.stdout


def test_compare_without_a_result_never_exits_like_a_project_that_differs(tmp_path: Path) -> None:
    write_project(tmp_path, 1, "own")
    svg = tmp_path / "design.svg"
    svg.write_text(SVG, encoding="utf-8")

    wrong_name = run_projects_tool("compare", tmp_path, "other", svg)
    (tmp_path / "Canvas" / "1" / "JSON").write_text("{", encoding="utf-8")
    truncated = run_projects_tool("compare", tmp_path, "own", svg)

    for result in (wrong_name, truncated):
        assert result.returncode == 2
        assert "RESULT" not in result.stdout
        assert "Traceback" not in result.stderr
