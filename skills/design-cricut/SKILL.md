---
name: design-cricut
description: Use when designing or checking a Cricut Maker 5 cut file, sizing a physical SVG, combining cut, pen and score layers, or validating an existing design before cutting material in Design Space.
---

# Design for Cricut Maker 5

Produce a true-size design the user can regenerate, inspect and trial on their own stock. For an existing design, start with the source file and the intended dimensions.

## Dependencies

- Python 3.10+ generates the artwork and coupon. Run the checker with `uv run --script` to resolve its declared Shapely dependency. With Shapely 2.1+ installed, `python3` also works. If neither route works, report geometry checks unavailable.
- Use an available SVG renderer for whole-design and detail previews. If rasterization is unavailable, supply the SVG preview and identify the visual check still needed.
- `backup-cricut-projects` skill (optional): step 7 points at its `compare` command to check a saved offline project against the export. Without it, read the project record by hand.
- Generate design files on disk without desktop control. Design Space handles import, operation assignment, Attach and native project saves. If the app is unavailable, provide the operation map and import steps.

## Design and verify

1. Establish finished dimensions and units, stock and usable sheet size, load type, blade, pen tips and operations. Identify pieces to keep, remove or attach. Ask only for missing choices that affect construction. Read `~/.agents/skills/design-cricut/references/maker-5.md` for load limits and tool compatibility.
2. Choose material-specific feature limits and record them in the generator. Check bridges and counters on a stencil, weeding on vinyl, and fold direction and tab clearance on a scored box. Specify fit allowances separately for mating parts.
3. For a new composition, show a labelled preview before import. Give holes a visible backing colour. Distinguish cut, pen and score. Generate geometry in millimetres from named parameters. Keep the script and version the outputs.
4. Check the generator's geometry against the design intent. Check named load-bearing necks, slit rows, islands and small protrusions individually. For layered work check each piece, registration and assembled dimensions. Attach pen and score only to the material piece they belong to.
5. For each mat-cut piece, follow the export contract in `~/.agents/skills/design-cricut/references/svg-checks.md` and check the rounded file. Pass intended dimensions and usable stock in the actual orientation. Recheck after every resize. An unsupported input needs a measured export or an explicit partial result.

```bash
uv run --script ~/.agents/skills/design-cricut/scripts/check_design.py part.svg --mat 12x12 --size-mm 80 50 --usable-mm 190 270
```

6. Inspect the exported preview at full size and zoom in on difficult details. Deliver the SVG, preview, generator, measured results, operation map and same-scale test coupon. Include the project's most fragile feature, closest pen line and any critical fold or fit. For unfamiliar cardstock, use the standard coupon command in that export reference.
   A design is not done without an instructions file in its own output folder: `README.md`, unless the repository names another file. Write it as "Instructions file" in `~/.agents/skills/design-cricut/references/design-space.md` says. After every change of a layer, update it and repeat the layer colours in your reply.
7. For a saved project, compare its source, dimensions, visible layers, operations and Attach groups with the SVG before using the SVG measurements. Follow `~/.agents/skills/design-cricut/references/design-space.md` for local project lookup and the import handoff. Report file checks, app evidence and physical trials separately. Leave loading and starting the machine to its operator.
