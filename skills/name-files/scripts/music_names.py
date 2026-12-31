"""Derive flat album filenames from local evidence."""

import json
import re
import shutil
import subprocess
import unicodedata
from pathlib import Path

import mutagen
from mutagen.id3 import ID3

AUDIO = {".mp3", ".flac", ".m4a", ".wav", ".wv"}
TRACK = re.compile(r"(?:(\d{1,2})-)?(\d{1,2})\s*-\s*(.+)", re.ASCII)


def clean(value):
    name = re.sub(r'[/:"?*<>|\\\x00-\x1f]', "_", " ".join(value.split()))
    if not name:
        raise ValueError("empty name")
    return name.removesuffix(".") + "_" if name.endswith(".") else name


def read_tags(path):
    audio = mutagen.File(path, easy=True)
    if audio is None:
        raise ValueError("unrecognized audio")
    tags = audio.tags or {}
    if not tags and path.suffix.lower() == ".wav" and shutil.which("ffprobe"):
        probe = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format_tags", "-of", "json", str(path)],
            capture_output=True,
            check=False,
        )
        if probe.returncode:
            raise ValueError(f"cannot read WAV tags: {probe.stderr!r}")
        tags = json.loads(probe.stdout).get("format", {}).get("tags", {})
    fields = {
        "title": "TIT2",
        "tracknumber": "TRCK",
        "discnumber": "TPOS",
        "disctotal": "",
        "totaldiscs": "",
    }
    result = {}
    for key, frame in fields.items():
        value = tags.get(frame if isinstance(tags, ID3) else key)
        if value is None and key in ("tracknumber", "discnumber"):
            value = tags.get(key.removesuffix("number"))
        if isinstance(value, list):
            if len(value) != 1:
                raise ValueError(f"ambiguous {key}")
            value = value[0]
        if value is not None:
            result[key] = str(value).strip()
    return result


def number(value):
    match = re.fullmatch(r"0*([1-9][0-9]?)(?:/([0-9]+))?", value)
    if not match:
        raise ValueError(f"missing or invalid number {value!r}")
    n, total = match.groups()
    if total and int(total) < int(n):
        raise ValueError(f"inconsistent number {value!r}")
    return int(n), int(total or 0)


def identify_track(path):
    if re.fullmatch(r"(?:[0-9]{1,2}-)?[0-9]{1,2}\s*-\s*", path.stem):
        raise ValueError("review empty-title rip artifact")
    tags = read_tags(path)
    found = TRACK.fullmatch(path.stem)
    disc, track, title = found.groups() if found else (None, "", "")
    n, _ = number(tags.get("tracknumber", track))
    if "title" not in tags and " - " in title:
        raise ValueError("ambiguous title without tags")
    title = clean(tags.get("title", title))
    raw = tags.get("discnumber", disc)
    d, count = number(raw) if raw else (0, 0)
    totals = {number(tags[k])[0] for k in ("disctotal", "totaldiscs") if k in tags}
    return d, n, title, totals | ({count} if count else set())


def name_tracks(paths):
    tracks = {}
    for path in paths:
        try:
            tracks[path] = identify_track(path)
        except (ValueError, mutagen.MutagenError) as error:
            raise ValueError(f"{path.name}: {error}") from error
    totals = {t for *_, counts in tracks.values() for t in counts}
    highest = max((d for d, *_ in tracks.values()), default=0)
    if len(totals) > 1 or (totals and highest > max(totals)):
        raise ValueError("inconsistent disc totals")
    multi = max(totals or {highest}) > 1 or (
        not totals and any(re.match(r"01-[0-9]", p.stem) for p in paths)
    )
    names = {}
    slots = set()
    for path, (disc, track, title, _) in tracks.items():
        if multi and not disc:
            raise ValueError(f"missing disc for {path}")
        prefix = f"{disc:02}-" if multi else ""
        slot = f"{prefix}{track:02}"
        if slot in slots:
            raise ValueError(f"duplicate track {slot}")
        slots.add(slot)
        names[path] = f"{slot} - {title}{path.suffix.lower()}"
    return names


def name_album(folder, staging):
    files = sorted(p for p in folder.iterdir() if p != staging)
    if not files:
        raise ValueError(f"empty album {folder}")
    names = {}
    tracks = []
    for path in files:
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"expected regular file {path}")
        ext = path.suffix.lower()
        if ext in AUDIO:
            tracks.append(path)
        elif ext in {".jpg", ".jpeg", ".png"} and re.fullmatch(
            r"cover(?:\.[0-9]+)?|front|folder", path.stem, re.I
        ):
            stem = path.stem.lower()
            names[path] = (stem if stem.startswith("cover") else "cover") + (
                ".png" if ext == ".png" else ".jpg"
            )
        elif ext == ".log" and re.fullmatch(r"\[[0-9]{4}\] .+", folder.name):
            names[path] = clean(folder.name[7:]) + ".log"
        else:
            raise ValueError(f"unresolved file {path}")
    if sum(name in {"cover.jpg", "cover.png"} for name in names.values()) > 1:
        raise ValueError(f"multiple front covers in {folder}")
    return names | name_tracks(tracks)


def albums(folder: Path, level):
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError(f"expected directory {folder}")
    if any(reserved(p) for p in (*folder.parts, *folder.resolve().parts)):
        raise ValueError(f"protected path {folder}")
    if level == "album":
        if re.fullmatch(r"\[[0-9]{4}\]", folder.name):
            raise ValueError(f"protected placeholder {folder}")
        yield folder
        return
    for child in sorted(folder.iterdir()):
        if level == "library" and excluded(child.name):
            print(f"EXCLUDED {child}")
            continue
        if clean(child.name) != child.name:
            raise ValueError(f"invalid directory name {child}")
        if level == "artist" and not re.fullmatch(r"\[[0-9]{4}\] .+", child.name):
            raise ValueError(f"review album directory {child}")
        yield from albums(child, "artist" if level == "library" else "album")


def excluded(name):
    return name.casefold() in {"&me", "-_import_-"} or name.startswith("000-")


def reserved(name):
    return excluded(name) or name.casefold() in {
        "various artists",
        "_lidarr_additions",
        "01-n",
        "_",
    }


def plan_music(folder, level, staging=None):
    plan = {}
    for album in albums(folder, level):
        try:
            names = name_album(album, (staging or {}).get(album))
        except (ValueError, mutagen.MutagenError) as error:
            raise ValueError(f"{album}: {error}") from error
        keys = {unicodedata.normalize("NFC", n).casefold() for n in names.values()}
        if len(keys) != len(names):
            raise ValueError(f"filename collision in {album}")
        for path, name in names.items():
            plan[path] = (
                path
                if unicodedata.normalize("NFC", path.name) == unicodedata.normalize("NFC", name)
                else album / name
            )
    if not plan:
        raise ValueError("no files to check")
    return plan
