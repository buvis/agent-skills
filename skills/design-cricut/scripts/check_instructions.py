# /// script
# requires-python = ">=3.11"
# dependencies = ["shapely>=2.1,<3"]
# ///
"""Check the project README against the upload SVGs and print it for the operator."""

import argparse
import math
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote, urlsplit

from check_design import SVG, View, read_layer

HEADER = "| File | Layer | Shape | Operation | Colour or tool | Attach |"
OPERATIONS = {"cut": "Basic Cut", "pen": "Pen", "score": "Score"}


@dataclass(frozen=True)
class Layer:
    operation: str
    tool: str
    attach: str


def read_table(guide: str) -> dict[tuple[str, str], Layer]:
    lines = guide.splitlines()
    if lines.count(HEADER) != 1:
        raise ValueError(f"README.md needs one layer table starting with {HEADER}")
    start = lines.index(HEADER) + 1
    if start >= len(lines) or not re.fullmatch(r"\|(?: *-{3,} *\|){6}", lines[start]):
        raise ValueError("use six Markdown separator cells below the layer headings")
    layers = {}
    for line in lines[start + 1 :]:
        if not line.startswith("|"):
            break
        cells = [cell.strip() for cell in line.removeprefix("|").removesuffix("|").split("|")]
        if len(cells) != 6 or not all(cells):
            raise ValueError(f"fill in all six layer cells: {line}")
        file, name, _, operation, tool, attach = cells
        link = re.fullmatch(r"\[[^]]+\]\(([^/\\]+\.svg)\)", file)
        if not link:
            raise ValueError(f"use a local SVG link in the File column: {file}")
        key = (link[1], name)
        if key in layers:
            raise ValueError(f"duplicate row for {link[1]} layer {name}")
        layers[key] = Layer(operation, tool, attach)
    return layers


def check_pen(tool: str, tip: float, name: str) -> None:
    match = re.fullmatch(r"([A-Za-z].*?) (\d+(?:\.\d+)?) mm", tool)
    if not match or not math.isclose(float(match[2]), tip, abs_tol=0.001):
        raise ValueError(f"{name}: give the pen colour and tip, e.g. Blue {tip:g} mm")


def check_upload(path: Path, layers: dict[tuple[str, str], Layer]) -> set[tuple[str, str]]:
    root = ET.parse(path).getroot()
    if not all(root.get(key, "").endswith(("mm", "cm")) for key in ("width", "height")):
        raise ValueError(f"{path.name}: export both dimensions in metric units (mm or cm)")
    view = View.read(root)
    if not len(root):
        raise ValueError(f"{path.name}: no layers")
    seen = set()
    groups: dict[str, list[Layer]] = {}
    for node in root:
        name = node.get("id", "")
        kind = name.partition("-")[0]
        if node.tag != SVG + "path" or kind not in OPERATIONS:
            raise ValueError(f"{path.name}: unsupported layer {name!r}")
        key = (path.name, name)
        if key in seen:
            raise ValueError(f"{path.name}: duplicate layer {name}")
        seen.add(key)
        layer = layers.get(key)
        if layer is None:
            raise ValueError(f"{path.name}: missing row for {name}")
        if layer.operation != OPERATIONS[kind]:
            raise ValueError(f"{path.name}: set {name} to {OPERATIONS[kind]}")
        if kind == "pen":
            _, _, tip = read_layer(node, view)
            check_pen(layer.tool, tip, name)
        if layer.attach != "None":
            groups.setdefault(layer.attach, []).append(layer)
        elif kind != "cut":
            raise ValueError(f"{path.name}: Attach {name} to its cut piece")
    for group, members in groups.items():
        materials = {item.tool for item in members if item.operation == "Basic Cut"}
        if len(members) < 2 or len(materials) != 1:
            raise ValueError(f"{path.name}: check Attach set {group} and its cut material")
    return seen


def check_steps(guide: str, layers: list[Layer]) -> None:
    numbered = re.findall(r"^\d+\. .*(?:\n +.+)*", guide, re.MULTILINE)
    if len(numbered) < 2:
        raise ValueError("README.md needs numbered steps from upload to the finished piece")
    steps = "\n".join(numbered).replace("**", "")
    required = {"Upload", "Operation", "Make", "Mirror", "preview", "Stop"}
    for layer in layers:
        required.add(layer.operation)
        if layer.operation == "Pen":
            required.update(("colour", layer.tool))
        if layer.attach == "None":
            required.add("Skip Attach")
        elif not re.search(r"\b(click|tap) Attach\b", steps, re.IGNORECASE):
            raise ValueError("README.md: say which layers to select and where to click Attach")
    for term in sorted(required):
        if not re.search(rf"\b{re.escape(term)}\b", steps, re.IGNORECASE):
            raise ValueError(f"README.md: include {term} in the numbered steps")


def check_assets(folder: Path, guide: str) -> None:
    # Exclude HTML attributes such as width="520" and quoted layer names such as "1".
    text = re.sub(r"<[^>]+>", "", guide)
    nonmetric = (
        r'(?<!["“\d.])\d+(?:[.,]\d+)?[ -]*(?:inch(?:es)?\b|feet\b|ft\b|["″”]'
        r"|in\b(?=[.,)]| +(?:mat|wide|long|high)|$))"
    )
    if re.search(nonmetric, text, re.IGNORECASE | re.MULTILINE):
        raise ValueError("README.md: use metric dimensions in mm or cm")
    if re.search(r"\b(?:unzip|ZIP file)\b|\.zip\b", guide, re.IGNORECASE):
        raise ValueError("README.md: link the individual files directly instead of a ZIP")
    if re.search(r"\b(?:test[ -]cuts?|practice cuts?|coupons?)\b", guide, re.IGNORECASE):
        raise ValueError("README.md: remove the test cut and check the final design in software")
    links = re.findall(r'\]\(([^)]+)\)|\bsrc=["\']([^"\']+)["\']', guide)
    for markdown, image in links:
        target = urlsplit(markdown or image)
        if target.scheme in {"http", "https"} or not target.path:
            continue
        name = unquote(target.path)
        if target.scheme or Path(name).name != name or not (folder / name).is_file():
            raise ValueError(f"README.md: put {name} directly in the project folder")


def check_instructions(files: list[Path]) -> str:
    if len({path.parent.resolve() for path in files}) != 1:
        raise ValueError("check one project folder at a time")
    guide = files[0].with_name("README.md").read_text(encoding="utf-8")
    check_assets(files[0].parent, guide)
    layers = read_table(guide)
    expected = set().union(*(check_upload(path, layers) for path in files))
    if extra := layers.keys() - expected:
        raise ValueError(f"README.md lists unused layers: {sorted(extra)}")
    check_steps(guide, list(layers.values()))
    return guide


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("uploads", nargs="+", type=Path, help="all current SVGs beside README.md")
    args = parser.parse_args()
    try:
        guide = check_instructions(args.uploads)
    except (OSError, ET.ParseError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print(guide, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
