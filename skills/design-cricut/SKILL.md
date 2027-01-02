---
name: design-cricut
description: Use for any Cricut project, including cut-only vinyl, new designs, revisions, Design Space instructions, physical SVG sizing, pen and score layers, and checks before cutting on a Maker 5.
---

# Design for Cricut Maker 5

Produce a true-size design ready for the requested job. For an existing design, start with the source file and intended dimensions. Use metric units only in the artwork, preview, project README and reply. Use mm for details and cm for Design Space and mat sizes. Do not make or recommend test cuts, practice pieces or extra copies. Check the actual design in software before the user spends material.

## Dependencies

- Python 3.11+ generates the artwork. Run the checkers with `uv run --script` to resolve their declared Shapely dependency. With Shapely 2.1+ installed, `python3` also works. If neither route works, report geometry checks unavailable.
- Use an available SVG renderer for whole-design and detail previews. If rasterization is unavailable, supply the SVG preview and identify the visual check still needed.
- `backup-cricut-projects` skill (optional): step 7 points at its `compare` command to check a saved offline project against the export. Without it, read the project record by hand.
- Generate design files on disk without desktop control. Design Space handles import, operation assignment, Attach and native project saves.

## Choose the project repository before writing files

1. Use the user's destinations or an existing project location first. Otherwise try `git rev-parse --show-toplevel`. Search nearby checkouts and the user's configured source roots for Cricut project indexes, including other owners. Follow links between the design and backup repositories. Never assume a folder name or write a new project in the launch directory merely because it is current.
2. Read each candidate's `AGENTS.md` and `README.md`. Check its purpose, licence, Git remote and actual visibility. For GitHub, run `gh repo view --json nameWithOwner,visibility` inside the checkout. A directory name cannot establish privacy.
3. Use the public design repository only for original or licensed source the author can share under its terms. Keep Cricut fonts, library images, personal content, Design Space records and anything with uncertain distribution rights private. Verify a private remote before pushing these. Never use public storage as a fallback. If no suitable destination is identifiable, ask only for the missing location.
4. Follow the selected repository's category, file names, generator, checks and project index. Keep only the current design in the project folder. Report the project location. Verify the files and instructions at the agreed destination.

## Design and verify

1. Establish finished dimensions and units, stock and usable sheet size, load type, blade, pen tips and operations. Identify pieces to keep, remove or attach. Ask only for missing choices that affect construction. Read `~/.agents/skills/design-cricut/references/maker-5.md` for load limits and tool compatibility.
2. Choose material-specific feature limits and record them in the generator. Check bridges and counters on a stencil, weeding on vinyl, and fold direction and tab clearance on a scored box. Specify fit allowances separately for mating parts.
3. For a new composition, show a labelled preview before import. Give holes a visible backing colour. Distinguish cut, pen and score. Generate geometry in millimetres from named parameters. Keep the script. Use Git history for versions in a checkout.
4. Check the generator's geometry against the design intent. Check named load-bearing necks, slit rows, islands and small protrusions individually. For layered work check each piece, registration and assembled dimensions. Attach pen and score only to the material piece they belong to.
5. For each mat-cut piece, follow the export contract in `~/.agents/skills/design-cricut/references/svg-checks.md` and check the rounded file. Pass intended dimensions and usable stock in the actual orientation. Recheck after every resize. An unsupported input needs a measured export or an explicit partial result.

```bash
uv run --script ~/.agents/skills/design-cricut/scripts/check_design.py part.svg --size-mm 80 50 --usable-mm 190 270
```

6. Inspect the exported preview at full size and zoom in on difficult details. Measure the most fragile feature, closest pen line and critical folds or fits on the final design. Put the upload SVG, preview, generator and README directly in the project folder. Use one upload when possible. Keep analysis pieces out of the delivery. Avoid archives and extraction steps. Verify every local link against the files the recipient gets.
7. Read `~/.agents/skills/design-cricut/references/design-space.md` for every design. For a saved project, compare its source, dimensions, visible layers, operations and Attach groups with the SVG before using the SVG measurements. Report measured results, app evidence and any limits separately. Leave loading and starting the machine to its operator.

## Deliver the project README.md and the reply

For every design and revision, including cut-only projects, give the complete numbered procedure in **both** places. Write it once in the project's `README.md`, beside the upload files. Use Simplified Technical English. Follow the layer table and steps in the Design Space reference. Include each Operation, each pen colour and tip or “no pen”, the exact Attach sets or why to skip Attach, and the expected preview before starting the machine.

Run this check on the actual upload SVGs together. Use the project folder as the working directory. Supply only the files to upload.

```bash
uv run --script ~/.agents/skills/design-cricut/scripts/check_instructions.py sheet.svg
```

Fix omissions and rerun after changes. For unsupported files or an unavailable checker, compare every layer and step by hand and report the limit. Read the result as someone with only the project folder. Verify the colours, tools, placement, copy count and stop conditions against the design. Give direct links to the upload and README. Give the checked settings and all steps directly in the final reply, even after a small edit. A link or a summary alone is incomplete.
