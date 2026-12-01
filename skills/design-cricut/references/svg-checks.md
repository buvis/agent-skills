# Export and measurement

The checker accepts a flat SVG for one connected piece on one mat. Export separate analysis files for multiple pieces or colours. Preserve their physical scale and check the laid-out job in Design Space. Other SVG constructs may import there. The checker refuses geometry it cannot interpret.

- Give the root an SVG namespace, explicit width and height in mm, cm or in, and a proportional four-number viewBox. A matching mm viewBox makes one coordinate unit one millimetre. The checker also handles nonzero origins and inch-sized exports.
- Use only direct path children. Expand fonts, shapes, transforms, clips and styles in the generator. Flatten curves with a documented error smaller than the clearance allowance (for example 0.015 mm). Use explicit absolute M and L commands with two coordinates each. Close every cut ring with Z.
- Give the cut path ID `cut`, a hex fill, no stroke and nonzero winding. Put its outer ring first and wind each hole the opposite way. Put each pen colour on a separate `pen-<name>` path. Give each score pass ID `score` or `score-<name>`. Use a hex stroke, fill none and open subpaths for both. Encode the real pen tip diameter in stroke-width in viewBox units. Use centreline lettering for drawn text.
- Set `--hole-mm`, `--bridge-mm`, `--edge-mm` and `--ink-mm` to the chosen floors. Leave enough design margin for flattening and rounding. The checker compares unrounded measurements. It exits nonzero for unsupported files, invalid topology, size or clearance failures.
- Size is the bounding box of the actual cut silhouette. The intended-size comparison allows 0.05 mm export error. Usable stock and mat limits apply in the supplied orientation. Spacing checks use boundary distances in mm. Hole numbers start at one after the outline in path order. Opposite winding makes holes visible under the nonzero fill rule.
- The hole metric is the smallest of the largest inscribed circle diameters (0.001 mm search tolerance). A wide hole with a fine tip can pass. Inward buffering by half the bridge floor detects a solid that splits or disappears. Thin branches that vanish while the body stays connected still need local width checks.
- Pen clearance subtracts half the nominal round tip diameter from the centreline distance to every cut edge. Score lines may meet an edge. Verify fold intent and tool-specific clearance separately. Inspect repeated passes, tips, score depth, blade kerf and ink bleeding on a physical coupon.

Generate a baseline coupon for cardstock with:

```bash
python3 ~/.agents/skills/design-cricut/scripts/make_coupon.py coupon-v1.svg
uv run --script ~/.agents/skills/design-cricut/scripts/check_design.py coupon-v1.svg --size-mm 60 30
```

It measures 60 × 30 mm. From left to right, the three slot-width/bridge pairs are 1.6/1.8, 2.0/2.2 and 2.4/2.6 mm. Set the open line to Pen with a 0.4 mm tip. Its centre sits 2 mm inside the top and side reference edges. Measure the finished piece and pen offsets. Test the actual project's worst features at their final size before committing a full sheet.
