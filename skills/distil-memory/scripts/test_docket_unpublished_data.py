"""Tests for docket.py: unpublished() and _has_kept_entries_for_store() on a
queue dict already loaded, and `unpublished --store` reading the queue once."""

import builtins
import copy
import io
import os
from pathlib import Path

import docket

import pytest

from test_docket_unpublished import V1, V2, _id, _kept, _project, _publish, _queue_kept, _queue_of, _update


BROKEN_TEXT = "Body only, no frontmatter.\n"


def _run_unpublished(store, queue_path):
    return docket.main(["unpublished", "--store", str(store), "--queue", str(queue_path)])


# _has_kept_entries_for_store(): any kept entry of this store counts, wherever
# it sits in the queue and however the store or transcript is spelled.


def test_has_kept_entries_for_store_is_true_when_this_stores_kept_entry_precedes_another_stores(tmp_path):
    queue_path, _ = _queue_of(tmp_path, [("proj", "kept"), ("proj-other", "kept")])
    data = docket.load(path=queue_path)

    assert docket._has_kept_entries_for_store(str(tmp_path / "proj" / "memory"), data) is True


def test_has_kept_entries_for_store_matches_this_store_spelled_another_way(tmp_path):
    queue_path, _ = _queue_of(tmp_path, [("proj-other", "kept"), ("proj", "kept"), ("proj-other", "kept")])
    (tmp_path / "proj" / "sub").mkdir()
    data = docket.load(path=queue_path)

    assert docket._has_kept_entries_for_store(str(tmp_path / "proj" / "sub" / ".." / "memory"), data) is True


def test_has_kept_entries_for_store_matches_a_home_relative_transcript_to_the_store_beside_it(
    tmp_path, isolate_home
):
    home = tmp_path / "fake-operator-7f3"
    isolate_home(home)
    queue_path = tmp_path / "queue.json"
    project = _project(home / ".claude" / "projects")
    other = _project(tmp_path, "elsewhere")
    entry = _kept(project, 4, "home-fact")
    entry["transcript"] = "~/.claude/projects/proj/session.jsonl"
    _queue_kept(queue_path, [entry])
    data = docket.load(path=queue_path)

    assert docket._has_kept_entries_for_store(str(project / "memory"), data) is True
    assert docket._has_kept_entries_for_store(str(other / "memory"), data) is False


def test_main_unpublished_prints_no_warning_for_a_published_store_spelled_another_way(
    tmp_path, monkeypatch, capsys
):
    monkeypatch.chdir(tmp_path)
    queue_path, records = _queue_of(tmp_path, [("proj", "kept")])
    _publish(records[0], tmp_path / "proj" / "memory")
    (tmp_path / "proj" / "sub").mkdir()
    store = tmp_path / "proj" / "sub" / ".." / "memory"
    capsys.readouterr()

    exit_code = _run_unpublished(store, queue_path)

    assert exit_code == 0
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""


# unpublished(store, data=...): the same answers as from a path.


def test_unpublished_with_given_data_lists_a_superseding_owner_at_its_own_queue_position(tmp_path):
    queue_path = tmp_path / "queue.json"
    project = _project(tmp_path)
    a1 = _kept(project, 3, "widget-fact", file_text=V1)
    b1 = _kept(project, 2, "other-fact")
    a2 = _update(project, 1, V2, V1)
    _queue_kept(queue_path, [a1, b1, a2])
    data = docket.load(path=queue_path)

    assert docket.unpublished(project / "memory", data=data) == [_id(b1), _id(a2)]


def _queue_with_a_published_and_a_faulty_kept_entry(tmp_path, fault):
    queue_path = tmp_path / "queue.json"
    project = _project(tmp_path)
    store = project / "memory"
    published = _kept(project, 1, "published-fact")
    if fault == "kindless":
        faulty = {k: v for k, v in _kept(project, 2, "kindless-fact").items() if k != "kind"}
    else:
        faulty = _kept(project, 2, "broken-fact", file_text=BROKEN_TEXT)
    _queue_kept(queue_path, [published, faulty])
    _publish(published, store)
    if fault == "bad-frontmatter":
        (store / "broken-fact.md").write_text(BROKEN_TEXT)
    return queue_path, store, _id(faulty)


@pytest.mark.parametrize("fault", ["kindless", "bad-frontmatter"])
def test_unpublished_with_given_data_lists_a_kept_entry_with_a_faulty_envelope_without_raising(
    tmp_path, fault
):
    queue_path, store, faulty_id = _queue_with_a_published_and_a_faulty_kept_entry(tmp_path, fault)
    data = docket.load(path=queue_path)

    assert docket.unpublished(store, data=data) == [faulty_id]


def test_main_unpublished_lists_a_kindless_kept_entry_and_exits_one_without_a_traceback(
    tmp_path, monkeypatch, capsys
):
    monkeypatch.chdir(tmp_path)
    queue_path, store, faulty_id = _queue_with_a_published_and_a_faulty_kept_entry(tmp_path, "kindless")
    capsys.readouterr()

    exit_code = _run_unpublished(store, queue_path)

    assert exit_code == 1
    captured = capsys.readouterr()
    assert captured.out == f"{faulty_id}\n"
    assert "Traceback" not in captured.err


def test_unpublished_leaves_the_given_queue_data_unchanged(tmp_path):
    queue_path = tmp_path / "queue.json"
    project = _project(tmp_path)
    published = _kept(project, 1, "published-fact")
    missing = _kept(project, 2, "missing-fact")
    _queue_kept(queue_path, [published, missing])
    _publish(published, project / "memory")
    data = docket.load(path=queue_path)
    before = copy.deepcopy(data)

    assert docket.unpublished(project / "memory", data=data) == [_id(missing)]
    assert data == before


# One queue read per command, counted at the file itself: every open of the
# queue path through builtins.open or io.open (which Path.open uses).


def _count_queue_opens(monkeypatch, queue_path):
    target, opens = Path(queue_path).resolve(), []
    for module in (builtins, io):
        real_open = module.open

        def counting_open(file, *args, _real_open=real_open, **kwargs):
            if isinstance(file, (str, os.PathLike)) and Path(file).resolve() == target:
                opens.append(file)
            return _real_open(file, *args, **kwargs)

        monkeypatch.setattr(module, "open", counting_open)
    return opens


@pytest.mark.parametrize(
    "spec, publish",
    [([], False), ([("proj-other", "kept")], False), ([("proj", "kept")], True), ([("proj", "kept")], False)],
    ids=["no-kept-entries", "kept-for-another-store", "own-published", "own-unpublished"],
)
def test_main_unpublished_opens_the_queue_file_exactly_once(
    tmp_path, monkeypatch, capsys, spec, publish
):
    monkeypatch.chdir(tmp_path)
    queue_path, records = _queue_of(tmp_path, spec)
    store = tmp_path / "proj" / "memory"
    if publish:
        _publish(records[0], store)
    opens = _count_queue_opens(monkeypatch, queue_path)
    docket.load(path=queue_path)
    opens_per_load = len(opens)
    opens.clear()
    capsys.readouterr()

    _run_unpublished(store, queue_path)

    assert opens_per_load == 1
    assert len(opens) == 1


def test_main_unpublished_takes_a_symlink_to_a_store_directory_as_a_directory(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    queue_path, records = _queue_of(tmp_path, [("proj", "kept")])
    _publish(records[0], tmp_path / "proj" / "memory")
    link = tmp_path / "store-link"
    try:
        os.symlink(tmp_path / "proj" / "memory", link, target_is_directory=True)
    except (OSError, NotImplementedError) as error:
        pytest.skip(f"symlinks unsupported here: {error}")
    capsys.readouterr()

    _run_unpublished(link, queue_path)

    err = capsys.readouterr().err
    assert "is not a directory" not in err
    assert "does not exist" not in err
    assert "Traceback" not in err


@pytest.mark.parametrize("probe", ["exists", "is_dir"])
def test_unpublished_handles_a_store_probe_error(tmp_path, monkeypatch, capsys, probe):
    queue_path, _ = _queue_of(tmp_path, [])
    store = tmp_path / "store"
    store.mkdir()
    real_probe = getattr(Path, probe)

    def fail_store_probe(path: Path) -> bool:
        if path == store:
            raise OSError("probe denied")
        return real_probe(path)

    monkeypatch.setattr(Path, probe, fail_store_probe)

    assert _run_unpublished(store, queue_path) == 1
    assert f"cannot check the store {store}: probe denied" in capsys.readouterr().err
