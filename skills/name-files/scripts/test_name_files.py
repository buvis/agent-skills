import subprocess
import sys
import wave
from pathlib import Path

import pytest
from music_names import clean, plan_music
from mutagen.id3 import TIT2, TPOS, TRCK
from mutagen.wave import WAVE
from name_files import apply


def track(path, title=None, number="1", disc=None):
    with wave.open(str(path), "wb") as stream:
        stream.setparams((1, 2, 8000, 0, "NONE", "NONE"))
        stream.writeframes(bytes(80))
    if title is not None:
        audio = WAVE(path)
        audio.add_tags()
        audio.tags.add(TIT2(text=title))
        audio.tags.add(TRCK(text=number))
        if disc:
            audio.tags.add(TPOS(text=disc))
        audio.save()
    return path


def run(folder, *args, status=0):
    result = subprocess.run(
        [sys.executable, str(Path(__file__).with_name("name_files.py")), str(folder), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == status, result.stdout + result.stderr
    return result.stdout + result.stderr


def test_preview_apply_and_recheck_preserve_identity(tmp_path):
    folder = tmp_path / "The Band" / "[2001] Live"
    folder.mkdir(parents=True)
    first = track(folder / "bad.WAV", " A/B:  Sigur Rós? (live).", "3/10", "1/2")
    track(folder / "other.wav", "Two", "1", "2")
    (folder / "Front.JPEG").write_bytes(b"art")
    (folder / "rip.LOG").touch()
    target = folder / "01-03 - A_B_ Sigur Rós_ (live)_.wav"
    inode = first.stat().st_ino
    assert target.name in run(tmp_path, "--level", "library", status=1)
    assert first.exists()
    assert "renamed=4" in run(tmp_path, "--level", "library", "--apply")
    assert target.stat().st_ino == inode
    assert (folder / "02-01 - Two.wav").exists()
    assert (folder / "cover.jpg").read_bytes() == b"art"
    assert (folder / "Live.log").exists()
    assert "renamed=0" in run(folder)


def test_swapped_names_and_untagged_track(tmp_path):
    a = track(tmp_path / "01 - A.wav", "B", "2")
    b = track(tmp_path / "02 - B.wav", "A", "1")
    track(tmp_path / "3 - Song.WAV")
    old = a.read_bytes(), b.read_bytes()
    run(tmp_path, "--apply")
    assert (b.read_bytes(), a.read_bytes()) == old
    assert (tmp_path / "03 - Song.wav").exists()


@pytest.mark.parametrize(
    "bad", ["other.txt", "cover.png", "CD1", "link", "unknown.wav", "00 -.wav"]
)
def test_unresolved_sibling_blocks_all_writes(tmp_path, bad):
    (tmp_path / "Front.jpg").touch()
    path = tmp_path / bad
    if bad == "link":
        path.symlink_to(tmp_path / "Front.jpg")
    elif bad == "CD1":
        path.mkdir()
    elif bad.endswith(".wav"):
        track(path)
    else:
        path.touch()
    assert "INCOMPLETE" in run(tmp_path, "--apply", status=2)
    assert (tmp_path / "Front.jpg").exists()


def test_duplicate_and_missing_disc_stop_before_rename(tmp_path):
    track(tmp_path / "a.wav", "One")
    b = track(tmp_path / "b.wav", "Two")
    assert "duplicate" in run(tmp_path, "--apply", status=2)
    track(b, "Two", disc="2/2")
    assert "missing disc" in run(tmp_path, "--apply", status=2)


@pytest.mark.parametrize(
    "name", ["000-mixes", "&ME", "-_import_-", "_LIDARR_ADDITIONS", "01-N", "[0000]", "[2016]"]
)
def test_direct_selection_cannot_bypass_protection(tmp_path, name):
    folder = tmp_path / name
    folder.mkdir()
    (folder / "front.jpg").touch()
    run(folder, "--apply", status=2)
    assert (folder / "front.jpg").exists()


def test_failed_verification_restores_names(tmp_path):
    path = tmp_path / "Front.jpg"
    path.touch()
    with pytest.raises(OSError, match="verification"):
        apply(plan_music(tmp_path, "album"), lambda staging: {})
    assert list(tmp_path.iterdir()) == [path]


def test_late_collision_never_overwrites(tmp_path):
    path = tmp_path / "Front.jpg"
    path.write_bytes(b"original")
    plan = plan_music(tmp_path, "album")
    (tmp_path / "cover.jpg").write_bytes(b"new")
    with pytest.raises(FileExistsError):
        apply(plan, lambda staging: {})
    assert path.read_bytes() == b"original"
    assert (tmp_path / "cover.jpg").read_bytes() == b"new"


def test_character_rules():
    assert clean('A & B "x"*<>|\\.') == "A & B _x_______"


def test_wavpack_tag_aliases(tmp_path, monkeypatch):
    from types import SimpleNamespace

    import mutagen

    audio = SimpleNamespace(tags={"track": "3/7", "disc": "1/2", "title": "Song"})
    monkeypatch.setattr(mutagen, "File", lambda *args, **kwargs: audio)
    path = tmp_path / "unknown.wv"
    path.touch()
    assert plan_music(tmp_path, "album")[path].name == "01-03 - Song.wv"


def test_exclusions_and_symlinked_ancestor(tmp_path):
    blocked = tmp_path / "000-mixes"
    album = blocked / "Artist" / "[2000] Title"
    album.mkdir(parents=True)
    (album / "front.jpg").touch()
    alias = tmp_path / "Alias"
    alias.symlink_to(blocked)
    run(alias / "Artist" / album.name, "--apply", status=2)
    assert (album / "front.jpg").exists()


def test_wave_info_without_id3_uses_probe(tmp_path, monkeypatch):
    import music_names

    path = track(tmp_path / "unknown.wav")
    monkeypatch.setattr(music_names.shutil, "which", lambda tool: tool)
    result = subprocess.CompletedProcess(
        [], 0, stdout=b'{"format":{"tags":{"title":"Song","track":"5"}}}'
    )
    monkeypatch.setattr(music_names.subprocess, "run", lambda *args, **kwargs: result)
    assert plan_music(tmp_path, "album")[path].name == "05 - Song.wav"


def test_interrupt_during_install_restores_whole_batch(tmp_path, monkeypatch):
    import os

    folder = tmp_path / "[2001] Live"
    folder.mkdir()
    original = {"Front.jpg": b"art", "rip.log": b"log"}
    for name, data in original.items():
        (folder / name).write_bytes(data)
    link = os.link

    def interrupt(source, target):
        if target.name == "Live.log":
            raise KeyboardInterrupt
        link(source, target)

    monkeypatch.setattr(os, "link", interrupt)
    with pytest.raises(KeyboardInterrupt):
        apply(plan_music(folder, "album"), lambda staging: {})
    assert {p.name: p.read_bytes() for p in folder.iterdir()} == original


def test_library_skips_only_excluded_trees(tmp_path):
    for artist in ("000-mixes", "&ME", "-_import_-", "The Band"):
        album = tmp_path / artist / "[2000] Songs"
        album.mkdir(parents=True)
        (album / "front.jpg").touch()
    assert "renamed=1" in run(tmp_path, "--level", "library", "--apply")
    assert len(list(tmp_path.rglob("front.jpg"))) == 3


def test_tagged_rip_artifact_requires_review(tmp_path):
    track(tmp_path / "00 -.wav", "Unknown")
    run(tmp_path, "--apply", status=2)
