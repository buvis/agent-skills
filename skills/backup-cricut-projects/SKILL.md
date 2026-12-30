---
name: backup-cricut-projects
description: Use when backing up or listing Cricut Design Space projects, deciding which projects may go in a public repository, or checking a saved project against its SVG source. Triggers on "backup cricut projects", "cricut public repo".
argument-hint: "<path/to/private-backup-repo>"
---

# Back up Cricut projects

Design Space keeps projects in the Cricut cloud and has no export. A project that the user saves for offline use also lands on disk. This skill copies those folders to a private repository, lists them, marks the ones made only from the user's own uploads, and checks a saved project against its SVG source.

## Dependencies

- Python 3.11+, standard library only.
- Design Space desktop with the projects saved for offline use. Only the user can do that save. Without it the script stops with "save the projects for offline use".
- A private Git repository for the copy. Never use a public one.
- `design-cricut` skill: not invoked. `compare` expects the SVG export contract that it defines (path IDs `cut`, `pen-<name>`, `score`; absolute `M`, `L`, `Z`). A file outside that contract stops `compare` with an error.

## Inputs

Use the backup repository path from the request or the conversation. If none is known, ask for one path and wait. Verify that it exists and that its remote, if any, is private.

## Workflow

1. Ask the user which projects are new or changed since the last backup. The user sets "Save for Offline" on each one in Design Space:
   - New project: turn it on. A project without it is only in the cloud and is not copied.
   - Changed project: turn it off, then turn it on again. A normal save goes only to the cloud. The offline copy stays as it was at the last turn-on.
   - Tell the user to keep Design Space open until step 2 is done. After a close and open, Design Space can show all projects as cloud only again. The next offline save then removes the older project folders from the disk. The backup keeps what it copied before.
2. Copy and list:

```bash
python3 ~/.agents/skills/backup-cricut-projects/scripts/cricut_projects.py backup ~/path/to/private-repo
```

   The command copies `Canvas`, `Images` and `metadata.db` to `design-space/`, writes `PROJECTS.md` and prints one `BACKUP:` line. It adds and updates. It never deletes and never copies the login files. Exit code 2 with `cannot read project` means that the list is written, but the named project has no data in it and shows `no` under `Public`: report it.
3. Read `PROJECTS.md`. Report the projects, each hidden layer and the `Public` column. The script cannot see a stale offline copy. For each project that the user changed, check that `Changed` shows the date and time of that change (UTC). An older time means a stale copy: go back to step 1.
4. For each project that has an SVG source, compare:

```bash
python3 ~/.agents/skills/backup-cricut-projects/scripts/cricut_projects.py compare ~/path/to/private-repo/design-space "project name" ~/path/to/source.svg
```

   Paste the output. It checks the source, layer names, operations, hidden layers, Attach, Union or Difference, mirror, the place and size of each layer, and the total size.
   - `RESULT: PASS` (exit 0): the saved project agrees with the file in every check above. The shapes are encrypted, so a different shape of the same size also passes. Look at `Preview.png` before you say that the project is the file.
   - `RESULT: FAIL` (exit 1): name the failed check and tell the user to make the project again from the file. A hidden layer fails because the machine skips it: ask if the user hid it on purpose.
   - Exit 2: there is no result. The SVG is outside the export contract, or the project cannot be read or found. Do not report a pass.
   - An `INFO` line that the upload name is not the file name is not a failure. It means that only the checks above link the project to this revision of the file.
5. Commit in the backup repository. Push only to a private remote.

## Public or private

`Public: yes` means that every layer comes from a vector upload of the account owner and the project has no text. The check fails closed: a Cricut image, a Cricut font, any text, an unknown source type or an unknown object type gives `no` with the reason.

- A `yes` permits publishing the design, not the project file. Publish the original file of the upload. If the original is lost, the design cannot be published: the shapes in the project file are encrypted.
- Before publishing, look at `Preview.png`. The script cannot see a name, a face or other personal content in a drawing.
- Never publish anything from `design-space/`. Each project file holds the account ID. Cricut images and fonts are licensed content.

## Limits

- Do not try to decrypt `layerData`. Read `~/.agents/skills/backup-cricut-projects/references/project-format.md` for the readable fields and the restore notes.
- The backup is a record, not a restore. Design Space deletes a copied-back project that the Cricut cloud does not know (tested, see the reference). Say so when you report a backup. A lost project is made again: from its source file, or from `Preview.png` and `PROJECTS.md`.
- Cricut does not document the format. When a field is missing, report it and update the reference. Do not guess.
