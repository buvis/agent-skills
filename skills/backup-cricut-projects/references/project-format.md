# Design Space project files

Observed on macOS with Design Space desktop in December 2026. Cricut does not document the format, so treat it as version-specific.

## Where the data is

| Path under `~/.cricut-design-space/` | Content |
|---|---|
| `LocalData/<account id>/Canvas/<project id>/` | One project saved for offline use: `Details`, `JSON`, `Preview.png`. Empty for cloud-only projects. |
| `LocalData/<account id>/Images/<image id>/` | `Data`, `Details`, `Preview.png` of images that projects use, uploads included. A partial cache. An upload with the image ID `-N` in the project is in the folder `4294967296 - N`. |
| `LocalData/<account id>/Fonts/`, `CanvasStorage/` | Font data for projects with text, and `.bin` files of opened canvases. Not copied. Not examined. |
| `LocalData/DataStorage/SaveLibrary/<uuid>/active` | Local save records of canvases, also of projects that are not offline. JSON with `metadata.projectName`, `previewBase64`, `protobufBase64`. Not copied. Use not verified. |
| `LocalData/<account id>/metadata.db` | Index of Design Space. Not readable as SQLite. |
| `LocalData/<account id>/UserSessionData/` | Login and session. Never copy it. |
| `UserData/` | Chromium profile: cookies, usage data, picture blobs. No projects. |
| `Logs/ds-log-*` | Machine jobs. No project names. |

## Readable fields

`Details` is JSON: `canvasId`, `name`, `lastModified` and `lastModifiedOffline` (both the time of the offline save, UTC).

The offline copy is a snapshot. Design Space writes it when the user turns on "Save for Offline". A later save changes only the cloud. To get the change on disk, the user turns "Save for Offline" off and on again (measured 2026-12-13: after the save the three files kept their old content, after off and on they held the change). No readable local file shows that the cloud is newer.

The offline copies are not a stable store (measured 2026-12-13). The user closed and opened Design Space, and all projects showed as cloud only again. At the next offline save, Design Space removed the six older project folders from `Canvas/` and kept only the new one. `Images/` kept its folders. Run the backup before the user closes Design Space.

`JSON` is the project:

| Field | Meaning |
|---|---|
| `projectName`, `lastModified` | Name and last change of the project (UTC) that this snapshot holds |
| `previewImage` | URL that holds the account ID |
| `metaData.images.ids`, `metaData.features` | Image IDs and features used. An upload has a negative ID, a Cricut library image a positive ID. |
| `canvasRootGroup` | Tree of records. Children are in `groupGroups`. A `UNION` or `DIFFERENCE` also keeps its result in `clientLayers`. |
| `groupType` | `GROUP`, `ATTACH`, `UNION`, `DIFFERENCE`, `TEXT`, `GLYPH`, `LAYER` |
| `groupNativeSize`, `groupTransform` | Size in the record's own units and matrix `a` to `f` that maps the record into its parent. The root has size 0: read its one child. |
| `groupVisible`, `groupMirrorHorizontal`, `groupMirrorVertical` | A hidden layer is not cut or drawn |
| `layerName` | For an SVG upload, the `id` of the path |
| `layerOutputType` | Operation: `CUT` or `DRAW` seen. Score is not seen yet. |
| `layerStroke.strokeColor` | Pen colour selected in Design Space |
| `layerImageDetails[].imageSourceType` | `USER_VECTOR` for an SVG upload, `CRICUT` for a library image or a Cricut font |
| `layerImageDetails[].imageSourceName` | Upload name, image name or font name |
| `textValue`, `textFontFamilyName`, `textFontIsSystem` | On a `TEXT` record |

## An SVG upload in the tree

An attached upload is saved as `ATTACH` > `GROUP` (the upload) > one `LAYER` for each path.

- The Canvas uses points (72 for each inch). The size of the `ATTACH` record is in points.
- The upload `GROUP` and its layers use the units of the SVG file. The group matrix holds the scale from SVG units to points and the position on the Canvas.
- Each layer keeps the coordinates of the file. `layerNativeSize` is the bounding box of its path. In an untouched upload all layers have the same matrix: scale 1, no rotation, and a shift of minus the top-left corner of the drawing.
- A layer that the user moved, scaled or rotated has a different matrix. This is how `compare` finds it.

Design Space crops an SVG upload to its drawn geometry. Compare the project size with the bounding box of the paths, not with the page size of the SVG.

## Not readable

`layerData` in the project and `imageLayerData` in `Images/<image id>/Data` hold the shapes as encrypted base64. This is true for the user's own uploads too. Do not try to decrypt them. To get a shape out of Cricut, use the original file.

## Restore

Not verified. The probable procedure: quit Design Space, copy `Canvas`, `Images` and `metadata.db` back to `LocalData/<account id>/`, start Design Space and sign in with the same account. Copy the current folders to a safe place first. The cloud copy of a project stays in the account during such a test.
