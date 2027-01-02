# Design Space handoff

For an existing project, open My Stuff > My Projects and match its full name. A desktop project may be cloud-only or saved offline. On macOS an observed offline layout is `~/.cricut-design-space/LocalData/<account>/Canvas/<id>/`, with `Details`, `JSON` and `Preview.png`. Read the matching record locally. Treat its structure as version-specific. The documented authoring route is SVG upload followed by a save in Design Space. Editing the cache can interfere with sync. [Offline projects](https://help.cricut.com/hc/en-us/articles/360033894014-Design-Space-Offline-Feature) · [Upload images](https://help.cricut.com/hc/en-us/articles/360009556313-How-to-upload-images-into-Design-Space)

With the `backup-cricut-projects` skill installed, run its `compare` command on the offline project and the export. It checks the source, layer names, operations, hidden layers, Attach, mirror and size, and it documents the record fields. Without it, read the record by hand. The offline record is a snapshot: a later save in Design Space does not update it. Before the check, the user turns "Save for Offline" off and on again for a changed project.

Where available, compare the saved source name, layer IDs, operation assignments, visible and active contours, contour counts, per-layer bounds, scale, mirror and attachment to the export. An edited, resized or untraceable source needs a fresh check. Say exactly which geometry was measured and which facts the saved record corroborates.

## Write the project README.md first

Write for a beginner who receives only the folder. Use relative links. Give the machine, platform, files, sizes, material, tools and supplies. Use the same settings and complete procedure in the reply. Write one action per sentence, at most 20 words. Use the control names on the user's platform. Put each warning before the step that can waste material.

Use one table with this header. Replace the examples with one row per actual layer. Link the file by name. Copy the SVG path ID into Layer. Identify the shape in words because Design Space can rename layers or show all strokes in black.

| File | Layer | Shape | Operation | Colour or tool | Attach |
|---|---|---|---|---|---|
| [Star](star.svg) | cut | Star | Basic Cut | Black vinyl | None |
| [Pair](pair.svg) | cut-left | Left star | Basic Cut | Black vinyl | Pair |
| [Pair](pair.svg) | cut-right | Right star | Basic Cut | Black vinyl | Pair |
| [Card](card.svg) | cut | Card outline | Basic Cut | White card | Card |
| [Card](card.svg) | pen-blue | Greeting | Pen | Blue 0.4 mm | Card |
| [Card](card.svg) | score | Centre fold | Score | Scoring tool | Card |

Use plain cells. Give each Attach set a name. Use `None` for a separate cut. The checker reads the flat SVGs in the project folder. It checks the layer list, operations, tip sizes, Attach sets and presence of controls in numbered steps. Check the actual pen colours, instructions and physical layout yourself.

Use the words **Upload**, **Operation**, the operation names, **Make**, **Mirror**, **preview** and **Stop** in the numbered steps. Write **Click Attach** (or **Tap Attach**) for a set and **Skip Attach** for a separate cut. Repeat each pen colour and tip together, as in “Select Blue 0.4 mm.”

## Give the complete steps in both places

Turn the following into one numbered procedure for the actual project. Supply the choices, names and expected results at the step that uses them. Include the settings in the steps even when they appear in the table.

1. Open a new Canvas. Select the machine. Give the **Upload** sequence and exact filename. Check units before entering a size. On desktop, if needed, open the top-right profile menu. Select **Settings → Canvas → Units → Metric**. Turn on **Operation Type** if the layer labels are hidden. [Design Space settings](https://help.cricut.com/hc/en-us/articles/360023589934) Check the imported width and height in cm. Explain how to lock the proportions and correct the size. Record the actual size when available.
2. Open **Layers**. Give the expected number of visible layers. Explain when to **Ungroup**. Match the small picture to each shape. Select each layer and set **Operation** explicitly. For cuts choose **Basic Cut** and the material colour. For a cut-only job, tell the user to leave the pen holder empty.
3. For each pen layer, name its drawing. Choose **Operation → Pen**. Click the colour square beside **Operation**. Select the exact tip and pen colour. Repeat for each pen. Give the physical pen to insert at each prompt. Set each fold line to **Score** separately. Name the scoring tool. [Set Operation](https://help.cricut.com/hc/en-us/articles/26922998476183)
4. Name the layers to select together. On desktop, select the first layer and hold **Shift** to select the others. Click **Attach** in **Layers**. Verify the contents of each Attach set. Attach drawing and score lines to their own cut piece. Attach cuts that must keep their spacing. Keep different materials and independent pieces separate. For a single layer, say to skip Attach and explain why. [Use Attach](https://help.cricut.com/hc/en-us/articles/360009380514)
5. Save the project. Keep the previous version until the new one checks out. Click **Make**. Give the load type, mat size when used, copy count and **Mirror** setting. Describe each expected preview, including orientation, position, number of mats and tools. Say when to **stop**, how to return to the Canvas and what to fix.
6. Give the material setting, pressure, tool, sheet position and side facing up. Explain how to load, start, change tools and unload for that machine. On Maker 5, warn before pressing **Go/Pause**. The first press loads the mat and starts the job. [Use Maker 5](https://help.cricut.com/hc/en-us/articles/42865106448279)
7. Include only the requested pieces. Check the final job on screen before the first button press. Give the finishing steps, such as removing excess vinyl, transferring, folding or assembling. End with a check of the finished piece.
