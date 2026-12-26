# Design Space handoff

For an existing project, open My Stuff > My Projects and match its full name. A desktop project may be cloud-only or saved offline. On macOS an observed offline layout is `~/.cricut-design-space/LocalData/<account>/Canvas/<id>/`, with `Details`, `JSON` and `Preview.png`. Read the matching record locally. Treat its structure as version-specific. The documented authoring route is SVG upload followed by a save in Design Space. Editing the cache can interfere with sync. [Offline projects](https://help.cricut.com/hc/en-us/articles/360033894014-Design-Space-Offline-Feature) · [Upload images](https://help.cricut.com/hc/en-us/articles/360009556313-How-to-upload-images-into-Design-Space)

With the `backup-cricut-projects` skill installed, run its `compare` command on the offline project and the export. It checks the source, layer names, operations, hidden layers, Attach, mirror and size, and it documents the record fields. Without it, read the record by hand. The offline record is a snapshot: a later save in Design Space does not update it. Before the check, the user turns "Save for Offline" off and on again for a changed project.

Where available, compare the saved source name, layer IDs, operation assignments, visible and active contours, contour counts, per-layer bounds, scale, mirror and attachment to the export. An edited, resized or untraceable source needs a fresh check. Say exactly which geometry was measured and which facts the saved record corroborates.

1. Select Maker 5 on the Canvas. Upload the approved SVG and confirm its finished outline size. Record the actual import size.
2. Identify layers by name, shape and intended operation. Assign each cut, pen or score operation and its tool or pen colour. Inspect the thumbnails and count the layers.
3. Attach each set of draw and score lines to the matching cut piece. Keep different materials separate. Inspect the mat layout, sheet orientation, operation order and number of loads. [Use Attach](https://help.cricut.com/hc/en-us/articles/360009380514-How-to-use-Attach-in-Design-Space)
4. Save the named project. For a revision, keep the old version until the replacement checks out.
5. Hand off the same-stock coupon and the tool list. The operator selects material, loads tools and starts the cut. Maker 5 Load & Go can start cutting on its first button press. [Maker 5 FAQ](https://help.cricut.com/hc/en-us/articles/42954702029207)

## Instructions file

Every design folder has one, also a design with cuts only. It holds:

- the file to upload, its size in Design Space, the material and the pens
- one table with a row for each layer: layer name, operation, pen or material colour, what it draws or cuts
- numbered steps from upload to the finished piece

## Pen or score layers

When the SVG has pen or score layers, always include these steps in the reply and in the instructions file. Upload can show every stroke in black, so the user needs to know what each layer draws. Fill in one line for each layer with its colour and its elements. A link to the file does not replace the layer colours in the reply.

1. In the Layers panel, select all the line layers. Hold Shift to add a layer.
2. Set Operation to **Pen** (or **Score** for a score layer).
3. Click one line layer. The Canvas highlights its lines.
4. Click the colour square next to Operation. Select the pen for these lines:
   - **<colour>:** <what this layer draws>
5. Do steps 3 and 4 for each other pen layer.
6. Select all. Click **Attach**. Attach keeps the layers in their places. Expected result: the Layers panel shows one Attach set.
7. Click **Make**. Expected result: the mat shows all lines on their piece. If the layers are spread over the mat, go back to the Canvas and do step 6 again.

Write for a beginner. Put these steps in the list itself, not only behind a link.
