"""Tests for the vet side-effect checks: spec.json's candidate_cmd key."""
import dataclasses
import json

import pytest

from eval_harness import spec


_ABSENT = object()


# -- helpers ---------------------------------------------------------------


def _payload(**overrides):
    """A minimal spec payload valid for both shapes; pass _ABSENT to drop a key."""
    body = {
        "repo": "/repo/root",
        "first": "aaaaaaa",
        "last": "bbbbbbb",
        "raw_test_cmd": ["pytest", "-q"],
        "task_text": "make the failing tests pass",
    }
    for key, value in overrides.items():
        if value is _ABSENT:
            body.pop(key, None)
        else:
            body[key] = value
    return body


def _tdd_payload(**overrides):
    body = _payload(
        architecture="one module, no I/O",
        invariants=["pure functions only"],
        read_anchors=[
            {
                "path": "src/mod.py",
                "symbol": "parse",
                "start_line": 10,
                "end_line": 42,
            }
        ],
    )
    for key, value in overrides.items():
        if value is _ABSENT:
            body.pop(key, None)
        else:
            body[key] = value
    return body


def _body_for(shape, **overrides):
    return _tdd_payload(**overrides) if shape == "tdd" else _payload(**overrides)


def _write_spec(tmp_path, body, dir_name="7-fix-the-parser"):
    spec_dir = tmp_path / "tasks" / dir_name
    spec_dir.mkdir(parents=True)
    (spec_dir / "spec.json").write_text(json.dumps(body))
    return spec_dir


def _load(tmp_path, body, shape="description", dir_name="7-fix-the-parser"):
    return spec.load_spec(_write_spec(tmp_path, body, dir_name), shape)


# -- load_spec: candidate_cmd ----------------------------------------------


def test_candidate_cmd_is_the_last_field_and_defaults_to_an_empty_tuple():
    fields = dataclasses.fields(spec.Spec)

    assert [f.name for f in fields][-2:] == ["declared_kind", "candidate_cmd"]
    assert fields[-1].default == ()


# Every other optional command-like key is set, so an absent candidate_cmd
# cannot be filled in from oracle, pins, warmup, writable or kind.
_OTHER_OPTIONAL_KEYS = {
    "writable": ["src/a.py"],
    "oracle": ["tests/test_a.py"],
    "pins": ["docs/design.md"],
    "warmup": ["make", "deps"],
    "kind": "single-file",
}


@pytest.mark.parametrize("shape", ["description", "tdd"])
@pytest.mark.parametrize(
    "overrides", [{}, _OTHER_OPTIONAL_KEYS], ids=["minimal", "other-optional-keys"]
)
def test_spec_without_candidate_cmd_loads_an_empty_tuple(tmp_path, shape, overrides):
    loaded = _load(tmp_path, _body_for(shape, **overrides), shape=shape)

    assert loaded.candidate_cmd == ()


# Several unrelated lists, one of a single segment, so neither a hardcoded
# value, a copy of raw_test_cmd, nor a first- or last-element shortcut passes.
# Long, repeated, mixed-case and space-bearing arguments catch truncation,
# de-duplication, stripping and lowercasing.
@pytest.mark.parametrize("shape", ["description", "tdd"])
@pytest.mark.parametrize(
    "candidate",
    [
        ["make", "check"],
        ["uv", "run", "pytest", "-x", "tests/test_parser.py"],
        ["./scripts/smoke.sh"],
        ["pytest", "-q"],  # same as raw_test_cmd: still its own field
        ["uv", "run", "pytest", "-x", "-q", "--tb=short", "tests/a.py"],
        ["pytest", "-v", "-v", "-k", "a", "-k", "b"],
        ["./Run.sh", " --Flag ", "A B"],
    ],
)
def test_loads_candidate_cmd_as_a_tuple_in_order(tmp_path, shape, candidate):
    loaded = _load(tmp_path, _body_for(shape, candidate_cmd=candidate), shape=shape)

    assert isinstance(loaded.candidate_cmd, tuple)
    assert loaded.candidate_cmd == tuple(candidate)


@pytest.mark.parametrize("shape", ["description", "tdd"])
@pytest.mark.parametrize(
    "value",
    [
        [],  # empty list
        "make check",  # not a list
        5,  # not a list either
        {"cmd": "make"},  # nor is a mapping
        None,  # nor is null
        True,  # nor is a boolean
        False,
        1.5,  # nor is a float
        [""],  # only an empty string
        ["make", ""],  # empty string element
        ["make", 5],  # non-string element
        ["make", None],  # nor is null a string
        [["make"], "check"],  # nor is a nested list
        ["make", {"a": 1}],  # nor is a mapping
        ["make", True],  # nor is a boolean
        ["make", 1.5],  # nor is a float
        ["make", "", "check"],  # a bad middle element counts too
        ["make", 5, "check"],
    ],
    ids=[
        "empty-list",
        "non-list-str",
        "non-list-int",
        "non-list-dict",
        "null",
        "non-list-true",
        "non-list-false",
        "non-list-float",
        "only-empty-element",
        "empty-element",
        "int-element",
        "none-element",
        "nested-list-element",
        "dict-element",
        "bool-element",
        "float-element",
        "empty-middle-element",
        "int-middle-element",
    ],
)
def test_spec_rejects_malformed_candidate_cmd(tmp_path, shape, value):
    with pytest.raises(spec.SpecError) as exc_info:
        _load(tmp_path, _body_for(shape, candidate_cmd=value), shape=shape)

    message = str(exc_info.value)
    assert "candidate_cmd" in message
    # raw_test_cmd is valid here and shares the parsing rules; a message that
    # blames it (or warmup) points the author at the wrong key.
    assert "raw_test_cmd" not in message
    assert "warmup" not in message


@pytest.mark.parametrize("shape", ["description", "tdd"])
@pytest.mark.parametrize(
    "overrides,candidate",
    [
        (
            {
                "writable": ["src/a.py"],
                "oracle": ["tests/test_a.py"],
                "pins": ["docs/design.md"],
                "kind": "single-file",
            },
            ["make", "check"],
        ),
        (
            {
                "repo": "/home/me/proj",
                "first": "deadbee",
                "last": "f00dcaf",
                "raw_test_cmd": ["cargo", "test"],
                "task_text": "port the tokenizer to Rust",
                "warmup": ["cargo", "fetch"],
                "reading_budget_tokens": 4096,
            },
            ["cargo", "run", "--", "--dry-run"],
        ),
    ],
    ids=["pytest-with-overrides", "cargo-with-warmup"],
)
def test_adding_candidate_cmd_changes_no_other_parsed_field(
    tmp_path, shape, overrides, candidate
):
    body = _body_for(shape, **overrides)
    without = _load(tmp_path / "without", body, shape=shape)
    with_key = _load(tmp_path / "with", {**body, "candidate_cmd": candidate}, shape=shape)

    assert with_key.raw_test_cmd == tuple(body["raw_test_cmd"])
    assert with_key.candidate_cmd == tuple(candidate)
    assert dataclasses.replace(with_key, candidate_cmd=()) == without
