"""Write a 60 x 30 mm cardstock test coupon with three graded pairs of slots."""

import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def build_coupon() -> ET.Element:
    root = ET.Element(
        "svg", xmlns="http://www.w3.org/2000/svg", width="60mm", height="30mm", viewBox="0 0 60 30"
    )
    contours = ["M0 0 L60 0 L60 30 L0 30 Z"]
    for left, width, bridge in [(6, 1.6, 1.8), (23, 2.0, 2.2), (40, 2.4, 2.6)]:
        for x in (left, left + width + bridge):
            right = x + width
            contours.append(f"M{x:g} 10 L{x:g} 20 L{right:g} 20 L{right:g} 10 Z")
    ET.SubElement(root, "path", id="cut", fill="#ffffff", d=" ".join(contours))
    ET.SubElement(
        root,
        "path",
        id="pen-reference",
        fill="none",
        stroke="#111111",
        d="M2 8 L2 2 L58 2 L58 8",
        attrib={"stroke-width": "0.4"},
    )
    return root


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        with args.output.open("xb") as stream:
            ET.ElementTree(build_coupon()).write(stream, encoding="utf-8", xml_declaration=True)
    except OSError as exc:
        parser.exit(1, f"Could not write coupon: {exc}\n")
    print("60 x 30 mm; left to right slot/bridge (mm): 1.6/1.8, 2.0/2.2, 2.4/2.6")
    return 0


if __name__ == "__main__":
    sys.exit(main())
