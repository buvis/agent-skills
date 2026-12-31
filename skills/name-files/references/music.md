# Music library

Apply to the artist tree under the music root or an equivalent supplied folder.
Rename files in place. Report directory problems separately. Never edit tags,
transcode, merge releases or move files between folders.

## Scope and exceptions

- Skip root entries `&ME`, `-_import_-` and all `000-*`. Never create these as artists.
- Compilations belong in `000-compilations`, never under Various Artists.
  Soundtracks belong in `000-soundtracks` unless an existing composer folder applies.
- Leave `01-N`, `_/[0000]`, bare year folders (including `[0000]` and
  `David Bowie/[2016]`), empty titles such as `00 -.flac` and unusual DJ
  credits alone. Preserve existing underscore separators. Get explicit direction
  before correcting exceptions.
- Report `_LIDARR_ADDITIONS` as pending import. Its nested albums, disc folders
  and artist-prefixed filenames are staging data. Import needs separate
  authorization to flatten into the normal layout.

## Layout

Use exactly `Artist/[YYYY] Title/files`. Match the full artist credit exactly,
including case, leading The and collaboration wording such as `A feat. B`,
`A & B`, `with`, `vs`, `presents` or `b2b`. Never create a spelling variant.

Use the edition's four-digit release year, or `[0000]` only when unknown.
Follow it with one space and the published title. Keep edition and remix
qualifiers in parentheses. Keep editions separate. Never add a repeated year,
sequence number or release-type tag. Singles, EPs and live releases follow
the same rule.

## Filenames

- Prefer embedded title, track and disc tags. Use an unambiguous numbered
  filename only for missing fields. Confirm a lone disc prefix against release
  evidence. Never infer order alphabetically. Resolve conflicts before applying.
- Use `07 - Swing on This.flac` for one disc and `02-05 - Title.mp3` for
  multiple discs. Pad both numbers to two digits. Keep all discs together.
  Omit artist and album prefixes. Preserve published case and version text
  such as `(live)` or `(demo)`.
- Lowercase extensions. Supported audio is mp3, flac, m4a, wav and wv.
  Keep one front cover as `cover.jpg` or `cover.png`. Confirm that front,
  folder or cover artwork is the front. Preserve existing numbered duplicates
  such as `cover.1.jpg`. Optional rip logs use `Title.log` without the year.
- Replace each of `/ : ? " * < > | \` and a final period with `_`.
  Collapse whitespace to one space and trim both ends. Preserve internal
  periods, accents, apostrophes, commas, parentheses, ampersands, ! and +.
  Examples include `AC_DC`, `Gold_ Greatest Hits` and `Born in the U.S.A_`.
