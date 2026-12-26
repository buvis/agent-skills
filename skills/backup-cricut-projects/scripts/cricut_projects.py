#!/usr/bin/env python3
"""Back up, list and check Cricut Design Space projects that are saved for offline use."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from typing import NoReturn

LOCAL_DATA = Path.home() / ".cricut-design-space" / "LocalData"
# Never copy UserSessionData: it holds the login.
COPIED = ("Canvas", "Images", "metadata.db")
HEADER = "# Design Space projects"
PT_TO_MM = 25.4 / 72
UNIT_MM = {"mm": 1.0, "cm": 10.0, "in": 25.4, "pt": PT_TO_MM, "px": 25.4 / 96}
TOLERANCE_MM = 0.2
NUMBER = r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?"
IDENTITY = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
# Record types that cannot hold content of their own. Any other type makes a project private.
PLAIN_GROUPS = {"GROUP", "ATTACH", "UNION", "DIFFERENCE", "LAYER"}


def stop(message: str) -> NoReturn:
    """End a run that has no result. Exit code 1 is only for a project that differs from its file."""
    print(message, file=sys.stderr)
    sys.exit(2)


def find_groups(node):
    """Yield every group record below a node, at any depth and under any key."""
    if isinstance(node, dict):
        if "groupType" in node:
            yield node
        for value in node.values():
            yield from find_groups(value)
    elif isinstance(node, list):
        for value in node:
            yield from find_groups(value)


def read_matrix(group: dict) -> tuple[float, ...]:
    transform = group.get("groupTransform") or {}
    return tuple(float(transform.get(key, default)) for key, default in zip("abcdef", IDENTITY))


def chain_matrix(parent: tuple[float, ...], child: tuple[float, ...]) -> tuple[float, ...]:
    """Matrix of a child in the coordinates of the Canvas: the child first, then the parent."""
    a, b, c, d, e, f = parent
    g, h, i, j, k, m = child
    return (a * g + c * h, b * g + d * h, a * i + c * j, b * i + d * j, a * k + c * m + e, b * k + d * m + f)


def walk_layers(group: dict, matrix=IDENTITY, hidden=False, mirrored=False, parents=()):
    """Yield each layer with the matrix, the hidden state and the mirror state that its parents give it."""
    matrix = chain_matrix(matrix, read_matrix(group))
    hidden = hidden or not group.get("groupVisible", True)
    mirrored = mirrored or bool(group.get("groupMirrorHorizontal") or group.get("groupMirrorVertical"))
    kind = group.get("groupType")
    if kind == "LAYER":
        size = group.get("layerNativeSize") or group.get("groupNativeSize") or {}
        yield {
            "name": group.get("layerName") or "",
            "operation": group.get("layerOutputType") or "?",
            "visible": not hidden,
            "mirrored": mirrored or matrix[0] < 0 or matrix[3] < 0,
            "colour": (group.get("layerStroke") or {}).get("strokeColor") or "",
            "matrix": matrix,
            "native": (float(size.get("width", 0)), float(size.get("height", 0))),
            "parents": parents,
        }
        return
    for child in group.get("groupGroups") or []:
        yield from walk_layers(child, matrix, hidden, mirrored, parents + (kind,))


def measure_top(top: list[dict]) -> tuple[tuple[float, float] | None, str]:
    """Size in mm of the one object on the Canvas, or the reason why there is no single size."""
    if len(top) != 1:
        return None, f"{len(top)} objects"
    a, b, c, d, _, _ = read_matrix(top[0])
    if abs(b) > 1e-9 or abs(c) > 1e-9:
        return None, "rotated"
    size = top[0].get("groupNativeSize") or {}
    return (size.get("width", 0) * abs(a) * PT_TO_MM, size.get("height", 0) * abs(d) * PT_TO_MM), ""


def read_project(folder: Path) -> dict:
    details = json.loads((folder / "Details").read_text(encoding="utf-8"))
    canvas = json.loads((folder / "JSON").read_text(encoding="utf-8"))
    root = canvas["canvasRootGroup"]
    groups = list(find_groups(root))
    # Every layer record, also the result that a Union or Difference keeps beside its parts.
    records = [g for g in groups if g["groupType"] == "LAYER"]
    layers = list(walk_layers(root))
    sources = sorted(
        {
            (d.get("imageSourceType") or "?", d.get("imageSourceName") or "?")
            for record in records
            for d in record.get("layerImageDetails") or []
        }
    )
    texts = [(g.get("textValue") or "", g.get("textFontFamilyName") or "?") for g in groups if g["groupType"] == "TEXT"]
    meta = canvas.get("metaData") or {}

    # Fail closed: only a vector upload of the account owner counts as the owner's own design.
    reasons = [
        f"Cricut content: {name}" if kind == "CRICUT" else f"source type {kind}: {name}"
        for kind, name in sources
        if kind != "USER_VECTOR"
    ]
    reasons += [f"text in font {font}" for _, font in texts]
    known = PLAIN_GROUPS | ({"TEXT", "GLYPH"} if texts else set())
    reasons += [f"object type {kind}" for kind in sorted({str(g["groupType"]) for g in groups} - known)]
    unsourced = sum(1 for record in records if not record.get("layerImageDetails"))
    if unsourced:
        reasons.append(f"{unsourced} layers without a source")
    if not records:
        reasons.append("no layers")
    # An upload has a negative image ID. A positive ID is an image of the Cricut library.
    if any(not isinstance(i, int) or i > 0 for i in (meta.get("images") or {}).get("ids") or []):
        reasons.append("Cricut image IDs in the project metadata")
    if (meta.get("fonts") or {}).get("ids"):
        reasons.append("font IDs in the project metadata")

    size_mm, size_note = measure_top(root.get("groupGroups") or [])
    return {
        "id": str(details.get("canvasId", folder.name)),
        "name": details.get("name") or canvas.get("projectName") or "",
        # Details holds the time of the offline save; the project file holds the last change.
        "changed": str(canvas.get("lastModified") or details.get("lastModified") or "")[:16].replace("T", " "),
        "size_mm": size_mm,
        "size_note": size_note,
        "layers": layers,
        "uploads": [name for kind, name in sources if kind == "USER_VECTOR"],
        "sources": sources,
        "attached_all": sum(1 for g in groups if g["groupType"] == "ATTACH") == 1
        and all("ATTACH" in layer["parents"] for layer in layers),
        "reasons": sorted(set(reasons)),
    }


def load_projects(folder: Path) -> tuple[list[dict], list[tuple[Path, str]]]:
    """Return the projects by name, and the folder and the error of each one that cannot be read."""
    canvas = folder / "Canvas"
    if not canvas.is_dir():
        stop(f"no Canvas folder in {folder}")
    found, unreadable = [], []
    for project in sorted(canvas.iterdir()):
        if not (project / "JSON").is_file():
            continue
        try:
            found.append(read_project(project))
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
            unreadable.append((project, f"cannot read project {project.name}: {error!r}"))
    if not found and not unreadable:
        stop(f"no project in {canvas}: save the projects for offline use in Design Space first")
    return sorted(found, key=lambda project: project["name"].lower()), unreadable


def render_markdown(projects: list[dict], unreadable: list[tuple[Path, str]] = ()) -> str:
    lines = [
        HEADER,
        "",
        "Written by `cricut_projects.py`. Do not edit.",
        "Public `yes`: every layer comes from a vector upload of the account owner, and the project has no text.",
        "",
        "| Project | ID | Changed (UTC) | Size (mm) | Layers | Made from | Public |",
        "|---|---|---|---|---|---|---|",
    ]
    for project in projects:
        size = "{:.2f} x {:.2f}".format(*project["size_mm"]) if project["size_mm"] else project["size_note"]
        counts = Counter(layer["operation"] for layer in project["layers"])
        layers = ", ".join(f"{n} {operation}" for operation, n in sorted(counts.items()))
        hidden = [layer["name"] or "unnamed" for layer in project["layers"] if not layer["visible"]]
        layers += f" (hidden: {', '.join(hidden)})" if hidden else ""
        made_from = ", ".join(f"{name} ({kind})" for kind, name in project["sources"])
        public = "yes" if not project["reasons"] else "no: " + "; ".join(project["reasons"])
        cells = [project["name"], project["id"], project["changed"], size, layers, made_from, public]
        lines.append("| " + " | ".join(str(cell).replace("|", "\\|") for cell in cells) + " |")
    lines += [f"| ? | {folder.name} | ? | ? | ? | ? | no: the project cannot be read |" for folder, _ in unreadable]
    return "\n".join(lines) + "\n"


def find_account_dir(source: Path) -> Path:
    if not source.is_dir():
        stop(f"no Design Space data in {source}")
    if (source / "Canvas").is_dir():
        return source
    accounts = [p for p in sorted(source.iterdir()) if p.name.isdigit() and (p / "Canvas").is_dir()]
    if len(accounts) != 1:
        stop(f"found {len(accounts)} account folders in {source}: pass one as --source")
    return accounts[0]


def back_up(source: Path, dest: Path) -> None:
    if not dest.is_dir():
        stop(f"backup folder does not exist: {dest}")
    index = dest / "PROJECTS.md"
    if index.exists() and not index.read_text(encoding="utf-8").startswith(HEADER):
        stop(f"{index} is not a list that this tool wrote: move it first")
    account = find_account_dir(source)
    target = dest / "design-space"
    target.mkdir(exist_ok=True)
    for name in COPIED:  # adds and updates, never deletes
        item = account / name
        if item.is_dir():
            shutil.copytree(item, target / name, dirs_exist_ok=True)
        elif item.is_file():
            shutil.copy2(item, target / name)
    projects, unreadable = load_projects(target)
    index.write_text(render_markdown(projects, unreadable), encoding="utf-8")
    public = sum(1 for project in projects if not project["reasons"])
    print(f"BACKUP: {len(projects)} projects in {target}, {public} public-eligible, list in {index}")
    if unreadable:
        stop("\n".join(f"{error} in {folder}" for folder, error in unreadable))


def expect_operation(name: str) -> str | None:
    if name == "cut":
        return "CUT"
    if name.startswith("pen-"):
        return "DRAW"
    if name == "score" or name.startswith("score-"):
        return "SCORE"  # ponytail: no score layer seen in a real project file yet, check the first one
    return None


def read_length_mm(value: str | None) -> float:
    match = re.fullmatch(rf"\s*({NUMBER})\s*([a-z]*)\s*", value or "")
    if not match or match.group(2) not in UNIT_MM:
        raise ValueError("the SVG needs a width and a height in mm, cm, in, pt or px")
    length = float(match.group(1)) * UNIT_MM[match.group(2)]
    if length <= 0:
        raise ValueError("the SVG needs a width and a height above zero")
    return length


def read_svg(path: Path) -> tuple[dict[str, tuple[float, float, float, float]], float]:
    """Return the box of each path in SVG units and the mm for one unit. Refuse a file outside the contract."""
    root = ET.parse(path).getroot()
    view = [float(v) for v in (root.get("viewBox") or "").replace(",", " ").split()]
    if len(view) != 4 or min(view[2:]) <= 0:
        raise ValueError("the SVG needs a four-number viewBox")
    scale_x = read_length_mm(root.get("width")) / view[2]
    scale_y = read_length_mm(root.get("height")) / view[3]
    if abs(scale_x - scale_y) > 0.001 * scale_x:
        raise ValueError("width, height and viewBox are not proportional")
    boxes = {}
    for element in root:
        tag, name = element.tag.rsplit("}", 1)[-1], element.get("id") or ""
        if tag != "path" or element.get("transform") or expect_operation(name) is None or name in boxes:
            raise ValueError(
                f"element {tag} {name!r} is outside the export contract: only direct path children "
                "with the unique IDs cut, pen-<name> or score, and no transform"
            )
        data = element.get("d") or ""
        numbers = [float(n) for n in re.findall(NUMBER, data)]
        if re.search(r"[^MLZ0-9eE.,\s+-]", data) or not numbers or len(numbers) % 2:
            raise ValueError(f"path {name!r} needs absolute M, L and Z commands with coordinate pairs")
        xs, ys = numbers[0::2], numbers[1::2]
        boxes[name] = (min(xs), min(ys), max(xs), max(ys))
    if not boxes:
        raise ValueError("the SVG has no path")
    return boxes, scale_x


def compare_project(project: dict, svg: Path) -> list[tuple[bool, str]]:
    boxes, mm_per_unit = read_svg(svg)
    layers = project["layers"]
    names = sorted(layer["name"] for layer in layers)
    known = [layer for layer in layers if layer["name"] in boxes]
    wrong = [f"{la['name']} is {la['operation']}" for la in layers if expect_operation(la["name"]) not in (None, la["operation"])]
    hidden = [layer["name"] for layer in layers if not layer["visible"]]
    combined = [layer["name"] for layer in layers if not set(layer["parents"]) <= {"GROUP", "ATTACH"}]
    mirrored = [layer["name"] for layer in layers if layer["mirrored"]]

    # Design Space keeps each layer in the coordinates of the file. An untouched upload gives every
    # layer the same matrix: the scale of the file, no rotation, one position.
    scale = mm_per_unit / PT_TO_MM
    slack_pt, slack_unit = TOLERANCE_MM / PT_TO_MM, TOLERANCE_MM / mm_per_unit
    moved, resized = [], []
    for layer in known:
        a, b, c, d, e, f = layer["matrix"]
        anchor = known[0]["matrix"]
        straight = abs(b) < 1e-9 and abs(c) < 1e-9
        scaled = abs(a - scale) <= 0.001 * scale and abs(d - scale) <= 0.001 * scale
        placed = abs(e - anchor[4]) <= slack_pt and abs(f - anchor[5]) <= slack_pt
        if not (straight and scaled and placed):
            moved.append(layer["name"])
        x0, y0, x1, y1 = boxes[layer["name"]]
        if abs(layer["native"][0] - (x1 - x0)) > slack_unit or abs(layer["native"][1] - (y1 - y0)) > slack_unit:
            resized.append(layer["name"])

    svg_size = tuple(
        (max(box[i + 2] for box in boxes.values()) - min(box[i] for box in boxes.values())) * mm_per_unit for i in (0, 1)
    )
    size = project["size_mm"]
    size_ok = size is not None and all(abs(a - b) <= TOLERANCE_MM for a, b in zip(size, svg_size))
    size_text = "{:.2f} x {:.2f} mm".format(*size) if size else project["size_note"]
    return [
        (
            not project["reasons"] and len(project["uploads"]) == 1,
            f"source: one upload of the owner, found {project['uploads']}" + "".join(f"; {r}" for r in project["reasons"]),
        ),
        (names == sorted(boxes), f"layers: project {names}, file {sorted(boxes)}"),
        (not wrong, "operations: " + ("; ".join(wrong) or "each layer has the operation of its name")),
        (not hidden, "visible: " + (f"hidden {hidden}" if hidden else "all layers")),
        (len(layers) < 2 or project["attached_all"], "attach: all layers in one Attach set"),
        (not combined, "combine: " + (f"in a Union, Difference or other object {combined}" if combined else "no layer")),
        (not mirrored, "mirror: " + (f"on {mirrored}" if mirrored else "off")),
        (not moved, "placement: " + (f"moved, scaled or rotated {moved}" if moved else "each layer is at its place in the file")),
        (not resized, "layer sizes: " + (f"not the size of the path {resized}" if resized else "each layer has the size of its path")),
        (size_ok, f"size: project {size_text}, file {svg_size[0]:.2f} x {svg_size[1]:.2f} mm"),
    ]


def pick_project(projects: list[dict], wanted: str) -> dict:
    matches = [p for p in projects if wanted in (p["id"], p["name"])]
    if len(matches) != 1:
        stop(f"{len(matches)} projects match {wanted!r}; known: {[p['name'] for p in projects]}")
    return matches[0]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    backup = commands.add_parser("backup", help="copy the offline projects into DEST/design-space")
    backup.add_argument("dest", type=Path)
    backup.add_argument("--source", type=Path, default=LOCAL_DATA)
    report = commands.add_parser("report", help="list the projects in a folder that holds Canvas/")
    report.add_argument("folder", type=Path)
    compare = commands.add_parser("compare", help="check one project against its SVG source")
    compare.add_argument("folder", type=Path)
    compare.add_argument("project", help="project name or ID")
    compare.add_argument("svg", type=Path)
    args = parser.parse_args()

    if args.command == "backup":
        back_up(args.source.expanduser(), args.dest.expanduser())
        return 0
    projects, unreadable = load_projects(args.folder.expanduser())
    if unreadable:
        stop("\n".join(error for _, error in unreadable))
    if args.command == "report":
        print(render_markdown(projects), end="")
        return 0
    project = pick_project(projects, args.project)
    try:
        results = compare_project(project, args.svg.expanduser())
    except (ValueError, ET.ParseError, OSError) as error:
        print(f"cannot read {args.svg}: {error}", file=sys.stderr)
        return 2  # not a comparison result: exit code 1 means that the project differs from the file
    for passed, message in results:
        print(("PASS " if passed else "FAIL ") + message)
    for layer in project["layers"]:
        if layer["operation"] == "DRAW":
            print(f"INFO pen colour of {layer['name']}: {layer['colour']}")
    if project["uploads"] != [args.svg.stem]:
        print(f"INFO the upload name {project['uploads']} is not the file name {args.svg.stem!r}: the file may be a newer revision")
    print("INFO the shape of a path is not compared, only its place and size: look at Preview.png")
    passed = all(ok for ok, _ in results)
    print(f"RESULT: {'PASS' if passed else 'FAIL'} {project['name']} against {args.svg.name}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
