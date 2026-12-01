# /// script
# requires-python = ">=3.10"
# dependencies = ["shapely>=2.1,<3"]
# ///
"""Measure one cut piece and its attached pen and score paths from an exported SVG."""

import argparse
import math
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

from shapely import MultiLineString, Polygon, STRtree, maximum_inscribed_circle
from shapely.errors import GEOSException
from shapely.validation import explain_validity

SVG = "{http://www.w3.org/2000/svg}"
NUMBER = r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?"
SEPARATOR = r"(?:\s*,\s*|\s+)"
COMMAND = re.compile(rf"\s*(?:([ML])\s*({NUMBER}){SEPARATOR}({NUMBER})|(Z))\s*")
COLOR = re.compile(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})")
EPS = 1e-8  # mm, for floating-point roundoff only


def positive(value: str) -> float:
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise ValueError(f"expected a finite positive number, got {value}")
    return number


def to_mm(value: str) -> float:
    match = re.fullmatch(rf"({NUMBER})(mm|cm|in)", value)
    if not match:
        raise ValueError(f"expected a physical length in mm, cm or in, got {value!r}")
    return positive(match[1]) * {"mm": 1, "cm": 10, "in": 25.4}[match[2]]


def check_attributes(element: ET.Element, allowed: set[str]) -> None:
    extra = element.attrib.keys() - allowed
    if extra:
        raise ValueError(f"unsupported SVG attributes: {', '.join(sorted(extra))}")


@dataclass(frozen=True)
class View:
    x: float
    y: float
    width: float
    height: float
    scale: float

    @classmethod
    def read(cls, root: ET.Element) -> "View":
        if root.tag != SVG + "svg":
            raise ValueError("expected an SVG root with the SVG namespace")
        check_attributes(root, {"width", "height", "viewBox", "version"})
        width, height = (to_mm(root.get(key, "")) for key in ("width", "height"))
        parts = re.fullmatch(SEPARATOR.join([rf"({NUMBER})"] * 4), root.get("viewBox", "").strip())
        if not parts:
            raise ValueError("viewBox requires four finite numbers")
        x, y, w, h = map(float, parts.groups())
        if not all(map(math.isfinite, (x, y, w, h))) or min(w, h) <= 0:
            raise ValueError("invalid viewBox")
        sx, sy = width / w, height / h
        if not math.isclose(sx, sy, rel_tol=0.0001):
            raise ValueError("viewBox and physical aspect ratios disagree")
        # SVG's default meet scaling is uniform. Centering translates every path equally.
        return cls(x, y, w, h, min(sx, sy))

    def point(self, x: str, y: str) -> tuple[float, float]:
        dx, dy = float(x) - self.x, float(y) - self.y
        if not (0 <= dx <= self.width and 0 <= dy <= self.height):
            raise ValueError(f"path coordinate {x},{y} outside viewBox")
        return dx * self.scale, dy * self.scale


def read_subpaths(data: str, view: View, cut: bool) -> list[list[tuple[float, float]]]:
    paths = []
    points: list[tuple[float, float]] = []
    pos = 0
    while pos < len(data):
        match = COMMAND.match(data, pos)
        if not match:
            raise ValueError(f"unsupported path command or coordinate at character {pos}")
        command, x, y, close = match.groups()
        if command == "M":
            if points:
                if cut or len(points) < 2:
                    raise ValueError("expected a closed cut or a complete open stroke")
                paths.append(points)
            points = [view.point(x, y)]
        elif command == "L" and points:
            points.append(view.point(x, y))
        elif close and cut and len(points) >= 3:
            paths.append(points)
            points = []
        else:
            raise ValueError("cut paths must be closed and pen/score paths must be open")
        pos = match.end()
    if points:
        if cut or len(points) < 2:
            raise ValueError("incomplete stroke or unclosed cut path")
        paths.append(points)
    if not paths:
        raise ValueError("empty path")
    return paths


def read_layer(node: ET.Element, view: View) -> tuple[str, list, float]:
    if node.tag != SVG + "path" or len(node):
        raise ValueError("only flat SVG path elements are supported")
    name = node.get("id", "")
    cut = name == "cut"
    allowed = {"id", "d", "stroke", "fill"}
    tip = 0.0
    if cut:
        check_attributes(node, allowed | {"fill-rule"})
        if (
            not COLOR.fullmatch(node.get("fill", ""))
            or node.get("stroke", "none") != "none"
            or node.get("fill-rule", "nonzero") != "nonzero"
        ):
            raise ValueError("cut needs a solid fill, nonzero winding and no stroke")
    else:
        check_attributes(node, allowed | {"stroke-width", "stroke-linecap", "stroke-linejoin"})
        if not (
            re.fullmatch(r"pen-[\w-]+|score(?:-[\w-]+)?", name)
            and node.get("fill") == "none"
            and COLOR.fullmatch(node.get("stroke", ""))
        ):
            raise ValueError("expected a named pen or score path with a solid stroke and no fill")
        width = node.get("stroke-width", "" if name.startswith("pen-") else "1")
        if not re.fullmatch(NUMBER, width) or not (0 < float(width) < math.inf):
            raise ValueError(f"{name}: stroke-width must be a positive number in viewBox units")
        tip = float(width) * view.scale
    return name, read_subpaths(node.get("d", "").strip(), view, cut), tip


def read_material(paths: list) -> tuple[Polygon, list[Polygon]]:
    outer, *holes = (Polygon(coords) for coords in paths)
    sheet = Polygon(outer.exterior, [hole.exterior for hole in holes])
    if not sheet.is_valid:
        raise ValueError(f"invalid cut contours: {explain_validity(sheet)}")
    if any(hole.exterior.is_ccw == outer.exterior.is_ccw for hole in holes):
        raise ValueError("hole winding must oppose outline winding")
    return sheet, holes


def measure_cut(material: Polygon, holes: list[Polygon], args: argparse.Namespace) -> list[str]:
    errors = []
    x1, y1, x2, y2 = material.bounds
    size = (x2 - x1, y2 - y1)
    print(f"Cut outline {size[0]:.3f} x {size[1]:.3f} mm, {len(holes)} holes")
    if args.size_mm and any(
        abs(a - b) > 0.05 + EPS for a, b in zip(size, args.size_mm, strict=True)
    ):
        errors.append(f"outline differs from expected {args.size_mm} mm by over 0.05 mm")
    for label, limit in [
        ("mat", (292.1, 292.1 if args.mat == "12x12" else 596.9)),
        ("usable stock", args.usable_mm),
    ]:
        if limit and any(a > b + EPS for a, b in zip(size, limit, strict=True)):
            errors.append(f"outline exceeds {label} {limit} mm in this orientation")
    metrics = []
    if holes:
        diameters = [2 * maximum_inscribed_circle(h, tolerance=0.001).length for h in holes]
        edges = [material.exterior.distance(h) for h in holes]
        for label, values, floor in [
            ("hole diameter", diameters, args.hole_mm),
            ("edge", edges, args.edge_mm),
        ]:
            index, measured = min(enumerate(values, 1), key=lambda item: item[1])
            metrics.append((label, measured, floor, f"hole {index}"))
    if len(holes) > 1:
        indices, distances = STRtree(holes).query_nearest(
            holes, exclusive=True, return_distance=True
        )
        nearest = distances.argmin()
        first, second = sorted(indices[:, nearest] + 1)
        metrics.append(
            ("bridge", distances[nearest], args.bridge_mm, f"holes {first} and {second}")
        )
    for label, measured, floor, location in metrics:
        print(f"{label} {measured:.4f} mm (floor {floor:g} mm, {location})")
        if measured + EPS < floor:
            errors.append(f"{label} below {floor:g} mm")
    core = material.buffer(-args.bridge_mm / 2)
    if core.is_empty or core.geom_type != "Polygon":
        errors.append(f"material disappears or splits under {args.bridge_mm / 2:g} mm erosion")
    return errors


def measure_strokes(
    name: str, paths: list, tip: float, material: Polygon, clearance: float
) -> list[str]:
    lines = MultiLineString(paths)
    if any(line.length == 0 for line in lines.geoms):
        return [f"{name}: zero-length stroke"]
    unit = "stroke" if len(paths) == 1 else "strokes"
    print(f"{name}: {len(paths)} {unit}, {lines.length:.3f} mm")
    if not material.covers(lines):
        return [f"{name} leaves material"]
    if name.startswith("pen-"):
        # Round nib swept along the centreline. Stroke style in the preview is cosmetic.
        gap = material.boundary.distance(lines) - tip / 2
        print(f"{name}: ink clearance {gap:.4f} mm (floor {clearance:g} mm)")
        if gap + EPS < clearance:
            return [f"{name}: ink clearance below {clearance:g} mm"]
    return []


def check_design(args: argparse.Namespace) -> list[str]:
    root = ET.parse(args.svg).getroot()
    view = View.read(root)
    layers = [read_layer(node, view) for node in root]
    names = [name for name, _, _ in layers]
    if names.count("cut") != 1 or len(names) != len(set(names)):
        raise ValueError("require one cut path and unique layer IDs")
    _, contours, _ = layers[names.index("cut")]
    material, holes = read_material(contours)
    errors = measure_cut(material, holes, args)
    for name, paths, tip in layers:
        if name != "cut":
            errors.extend(measure_strokes(name, paths, tip, material, args.ink_mm))
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("svg", type=Path)
    parser.add_argument("--mat", choices=["12x12", "12x24"], default="12x12")
    parser.add_argument(
        "--size-mm",
        type=positive,
        nargs=2,
        metavar=("WIDTH", "HEIGHT"),
        help="expected finished outline, tolerance 0.05 mm",
    )
    parser.add_argument(
        "--usable-mm",
        type=positive,
        nargs=2,
        metavar=("WIDTH", "HEIGHT"),
        help="available stock after placement margins",
    )
    for name, value in [("hole", 1.6), ("bridge", 1.8), ("edge", 2.2), ("ink", 1.0)]:
        parser.add_argument(
            f"--{name}-mm",
            type=positive,
            default=value,
            help=f"minimum {name} in mm (cardstock starting value {value})",
        )
    args = parser.parse_args()
    try:
        problems = check_design(args)
    except (OSError, ET.ParseError, ValueError, GEOSException) as exc:
        problems = [f"cannot measure export: {exc}"]
    for problem in problems:
        print(f"FAIL: {problem}", file=sys.stderr)
    if not problems:
        print("PASS: measured SVG checks")
    return int(bool(problems))


if __name__ == "__main__":
    sys.exit(main())
