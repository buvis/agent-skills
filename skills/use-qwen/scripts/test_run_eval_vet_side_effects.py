"""Tests for the vet side-effect checks: spec.json's candidate_cmd key, the vetting record
keys, and the vet side_effects check."""
import dataclasses
import json
import shlex
import sys

import pytest

from eval_harness import attempt, records
from eval_harness import spec
from eval_harness_fixtures import (
    BROKEN_IMPL,
    FIXED_IMPL,
    IDENTITY,
    IMPL_NAME,
    ORACLE,
    TEST_NAME,
    _git,
)

# `scratch` is a fixture: pytest resolves it from this module's namespace.
from eval_harness_run_helpers import (
    PREDATES,
    _copy,
    _drop_keys,
    _engine,
    _new_bundle,
    _read_json,
    _run_direct,
    _stub_dispatch,
    scratch,
    shim,
    vetted,
)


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


def test_candidate_cmd_follows_declared_kind_and_defaults_to_an_empty_tuple():
    fields = dataclasses.fields(spec.Spec)
    names = [f.name for f in fields]
    at = names.index("candidate_cmd")

    assert names[at - 1] == "declared_kind"
    assert fields[at].default == ()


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


# -- vetting record: side_effects and coverage ------------------------------


_LEGACY_VETTING_KEYS = ("template_sha", "gate_bound_s", "warmup", "baseline", "necessity",
                        "canonical", "inputs_sha256", "shapes", "ready")
_NEW_VETTING_KEYS = ("side_effects", "coverage")
_SHA_A = "50007bceb1b4a897e980ee85187b1ff25602a85381aefaff57d9d9a3c746d01b"
_SHA_B = "7c35198f9d54758faeea295cec56bbd2b5598562f51adf8e2df3e08a991a5852"


def _result(rc=0, timed_out=False, first_failure=None, failure_kind=None, wall_s=1.5):
    return {"rc": rc, "timed_out": timed_out, "first_failure": first_failure,
            "failure_kind": failure_kind, "wall_s": wall_s}


def _failing(rc=1):
    return _result(rc=rc, first_failure="tests/test_a.py::test_x", failure_kind="test")


def _legacy_vetting(variant=0):
    """A minimal valid nine-key vetting record; two variants with distinct field values."""
    record = dict.fromkeys(_LEGACY_VETTING_KEYS)
    if variant == 0:
        record["warmup"] = [_result(rc=0)]
        record["baseline"] = _failing()
        record["necessity"] = {"src/a.py": {"result": _failing(), "holds": True}}
    else:
        record["warmup"] = []
        record["baseline"] = _failing(rc=2)
        record["necessity"] = {"src/a.py": {"result": _failing(rc=42), "holds": True},
                               "src/pkg/b.py": {"result": None, "holds": False}}
    return record


def _vetting(side_effects=None, coverage=None, variant=0):
    """A valid eleven-key vetting record."""
    return dict(_legacy_vetting(variant), side_effects=side_effects, coverage=coverage)


def _side_effects(**over):
    base = {"command": "candidate", "result": _result(rc=0), "stray": []}
    base.update(over)
    return base


def _side_effects_v2(**over):
    """The five-key side_effects block: no setup command, no refusal."""
    base = {"command": "candidate", "result": _result(rc=0), "stray": [], "setup": None,
            "refusal": None}
    base.update(over)
    return base


def _mutant(**over):
    base = {"mutant_sha256": _SHA_A, "result": _failing(), "killed": True}
    base.update(over)
    return base


def test_vetting_keys_append_side_effects_then_coverage():
    assert len(records.VETTING_KEYS) == 11
    assert tuple(records.VETTING_KEYS[:9]) == _LEGACY_VETTING_KEYS
    assert tuple(records.VETTING_KEYS[-2:]) == _NEW_VETTING_KEYS
    assert records.COMMAND_RESULT_KEYS == ("rc", "timed_out", "first_failure",
                                           "failure_kind", "wall_s")


@pytest.mark.parametrize("variant", [0, 1])
def test_legacy_vetting_record_still_validates(variant):
    record = _legacy_vetting(variant)
    assert set(record) == set(records.VETTING_KEYS) - set(_NEW_VETTING_KEYS)
    assert records.validate_record("vetting", record) is None


@pytest.mark.parametrize("variant", [0, 1])
def test_eleven_key_vetting_record_with_null_new_keys_validates(variant):
    record = _vetting(variant=variant)
    assert set(record) == set(records.VETTING_KEYS)
    assert records.validate_record("vetting", record) is None


@pytest.mark.parametrize("record", [
    # exactly one of the two new keys, null or well formed, is neither shape
    dict(_legacy_vetting(), side_effects=None),
    dict(_legacy_vetting(), coverage=None),
    dict(_legacy_vetting(), side_effects=_side_effects()),
    dict(_legacy_vetting(), coverage={"src/a.py": _mutant()}),
    dict(_legacy_vetting(1), side_effects=_side_effects(command="raw")),
    dict(_legacy_vetting(1), coverage={}),
    # an unknown key fails on either shape, including a near-miss spelling
    dict(_legacy_vetting(), unexpected_key=None),
    dict(_vetting(), unexpected_key=None),
    dict(_legacy_vetting(), side_effect=None, coverage=None),
    dict(_legacy_vetting(), side_effects=None, coverages=None),
    dict(_vetting(), side_effects_v2=None),
    # dropping a legacy key fails on either shape
    {k: v for k, v in _legacy_vetting().items() if k != "ready"},
    {k: v for k, v in _vetting().items() if k != "template_sha"},
    # nine known keys that are not the legacy nine
    dict({k: v for k, v in _legacy_vetting().items() if k not in ("ready", "template_sha")},
         side_effects=None, coverage=None),
    # the two new keys alone are not a vetting record
    dict.fromkeys(_NEW_VETTING_KEYS),
    {},
], ids=["only-side-effects-null", "only-coverage-null", "only-side-effects-set",
        "only-coverage-set", "only-side-effects-raw", "only-coverage-empty",
        "legacy-extra-key", "full-extra-key", "near-miss-side-effect", "near-miss-coverages",
        "full-plus-prefixed-key", "legacy-missing-ready", "full-missing-template-sha",
        "nine-known-keys-not-legacy", "new-keys-only", "empty"])
def test_vetting_record_with_any_other_key_set_is_refused(record):
    with pytest.raises(records.RecordError):
        records.validate_record("vetting", record)


@pytest.mark.parametrize("side_effects", [
    _side_effects(),
    _side_effects(command="raw"),
    _side_effects(result=_failing()),
    _side_effects(command="raw", result=_failing(rc=2), stray=["docs/x.md"]),
    _side_effects(result=_result(rc=None, timed_out=True, wall_s=600.0),
                  stray=["README.md", "docs/a.md", "src/pkg/deep/y.py"]),
])
def test_accepts_a_well_formed_side_effects_entry(side_effects):
    assert records.validate_record("vetting", _vetting(side_effects=side_effects)) is None
    assert records.validate_record(
        "vetting", _vetting(side_effects=side_effects, variant=1)) is None


@pytest.mark.parametrize("side_effects", [
    # not an object
    [], "candidate", ["candidate", _result(), []],
    # key set must be exactly the three legacy keys or the five current ones
    {"command": "candidate", "result": _result()},
    {"command": "candidate", "stray": []},
    {"result": _result(), "stray": []},
    dict(_side_effects(), note=None),
    {},
    # command is one of two exact words
    _side_effects(command="Candidate"), _side_effects(command="candidates"),
    _side_effects(command="raw_test_cmd"), _side_effects(command="ra"),
    _side_effects(command=""), _side_effects(command=None), _side_effects(command=0),
    _side_effects(command="cxx"), _side_effects(command="rat"),
    _side_effects(command="rotations"),
    # result is a valid command result
    _side_effects(result=None),
    _side_effects(result={k: v for k, v in _result().items() if k != "wall_s"}),
    _side_effects(result=dict(_result(), stdout=None)),
    _side_effects(result=_result(failure_kind="lint")),
    _side_effects(result=_result(rc="0")),
    _side_effects(result=_result(wall_s=-1.0)),
    _side_effects(result=_result(timed_out="no")),
    # stray is a list of repo-relative paths
    _side_effects(stray=None), _side_effects(stray="docs/x.md"),
    _side_effects(stray={"docs/x.md": True}),
    _side_effects(stray=["/docs/x.md"]), _side_effects(stray=["docs\\x.md"]),
    _side_effects(stray=[""]), _side_effects(stray=[42]), _side_effects(stray=[None]),
    _side_effects(stray=["docs/a.md", "/tmp/eval-harness/clone-3/docs/x.md"]),
    # every element is checked, not only the first and last; the second list
    # is sorted, so only the path rule can refuse it
    _side_effects(stray=["a.md", "/etc/x", "z.md"]),
    _side_effects(stray=["a.md", "docs\\x.md", "z.md"]),
    # stray is the sorted list
    _side_effects(stray=["z.md", "a.md"]),
], ids=lambda value: repr(value)[:60])
def test_refuses_a_malformed_side_effects_entry(side_effects):
    with pytest.raises(records.RecordError):
        records.validate_record("vetting", _vetting(side_effects=side_effects))


def test_side_effects_key_sets_are_the_five_keys_and_their_legacy_three():
    assert records._SIDE_EFFECTS_KEYS == ("command", "result", "stray", "setup", "refusal")
    assert records._LEGACY_SIDE_EFFECTS_KEYS == ("command", "result", "stray")


@pytest.mark.parametrize("side_effects", [
    _side_effects_v2(),
    _side_effects_v2(command="raw", result=_failing(rc=2), stray=["docs/x.md"]),
    _side_effects_v2(setup=_result(rc=0)),
    _side_effects_v2(setup=_failing(rc=3), stray=["README.md", "docs/a.md"]),
    # a refused probe never ran its command, so it has no result
    _side_effects_v2(result=None, refusal="candidate_cmd writes outside the clone"),
    _side_effects_v2(command="raw", result=None, refusal="setup failed"),
    # a refusal beside a result is still well formed
    _side_effects_v2(result=_result(rc=1), refusal="setup failed"),
    _side_effects_v2(result=_result(rc=None, timed_out=True, wall_s=600.0),
                     setup=_result(rc=0, wall_s=0.2)),
], ids=lambda value: repr(value)[:60])
def test_accepts_a_well_formed_five_key_side_effects_entry(side_effects):
    assert records.validate_record("vetting", _vetting(side_effects=side_effects)) is None
    assert records.validate_record(
        "vetting", _vetting(side_effects=side_effects, variant=1)) is None


@pytest.mark.parametrize("side_effects", [
    # four keys are neither shape, whichever new key is missing
    {k: v for k, v in _side_effects_v2().items() if k != "setup"},
    {k: v for k, v in _side_effects_v2().items() if k != "refusal"},
    dict(_side_effects_v2(), note=None),
    dict({k: v for k, v in _side_effects_v2().items() if k != "refusal"}, refusals=None),
    # command keeps its two exact words
    _side_effects_v2(command="cand"), _side_effects_v2(command="raws"),
    _side_effects_v2(command=None),
    # result is null only when the probe was refused
    _side_effects_v2(result=None),
    _side_effects_v2(result=None, setup=_result(rc=0)),
    _side_effects_v2(result=_result(failure_kind="lint")),
    _side_effects_v2(result={k: v for k, v in _result().items() if k != "wall_s"}),
    # setup is null or a command result
    _side_effects_v2(setup="make deps"), _side_effects_v2(setup=[]),
    _side_effects_v2(setup=0), _side_effects_v2(setup=_result(rc="0")),
    _side_effects_v2(setup={k: v for k, v in _result().items() if k != "rc"}),
    # refusal is null or a non-empty string
    _side_effects_v2(refusal=""), _side_effects_v2(refusal=7),
    _side_effects_v2(refusal=True), _side_effects_v2(refusal=["setup failed"]),
    _side_effects_v2(result=None, refusal=""),
    _side_effects_v2(result=None, refusal=False),
    # stray keeps its sorted relative path rule
    _side_effects_v2(stray=["z.md", "a.md"]), _side_effects_v2(stray=["/etc/x"]),
    _side_effects_v2(stray=None),
], ids=lambda value: repr(value)[:60])
def test_refuses_a_malformed_five_key_side_effects_entry(side_effects):
    with pytest.raises(records.RecordError):
        records.validate_record("vetting", _vetting(side_effects=side_effects))


_REFUSAL = "candidate_cmd writes outside the clone"


# A valid refusal excuses a null result, never a bad value in any other field.
@pytest.mark.parametrize("override, field", [
    ({"command": "cand", "result": None}, "command"),
    ({"command": "Raw"}, "command"),
    ({"command": None, "result": None}, "command"),
    ({"stray": ["/etc/x"], "result": None}, "stray"),
    ({"stray": ["z.md", "a.md"]}, "stray"),
    ({"stray": None, "result": None}, "stray"),
    ({"setup": 7, "result": None}, "setup"),
    ({"setup": "make deps"}, "setup"),
    ({"result": "x"}, "result"),
    ({"result": _result(failure_kind="lint")}, "result"),
], ids=lambda value: repr(value)[:60])
def test_a_refusal_does_not_excuse_a_bad_field(override, field):
    side_effects = _side_effects_v2(refusal=_REFUSAL, **override)
    with pytest.raises(records.RecordError) as exc:
        records.validate_record("vetting", _vetting(side_effects=side_effects))
    # the field path, before the value's repr: the whole block's repr names every key
    assert field in str(exc.value).split(": ", 1)[0], str(exc.value)


@pytest.mark.parametrize("coverage", [
    {},
    {"accept-null-corrections": _mutant()},
    {"accept-null-corrections": _mutant(killed=False, result=_result(rc=0))},
    {"accept-null-corrections": _mutant(),
     "takeover-at-exact-max-age": _mutant(mutant_sha256=_SHA_B, killed=False,
                                          result=_result(rc=None, timed_out=True))},
    {"accept-null-corrections": _mutant(mutant_sha256="0" * 64, result=_failing(rc=2)),
     "takeover-at-exact-max-age": _mutant(mutant_sha256="0123456789abcdef" * 4)},
])
def test_accepts_a_well_formed_coverage_map(coverage):
    assert records.validate_record("vetting", _vetting(coverage=coverage)) is None
    assert records.validate_record("vetting", _vetting(coverage=coverage, variant=1)) is None


@pytest.mark.parametrize("entry", [
    None, [], _SHA_A,
    # key set must be exactly mutant_sha256, result, killed
    {k: v for k, v in _mutant().items() if k != "killed"},
    {k: v for k, v in _mutant().items() if k != "result"},
    {k: v for k, v in _mutant().items() if k != "mutant_sha256"},
    dict(_mutant(), survived=False),
    {},
    # mutant_sha256 is exactly 64 lowercase hex characters
    _mutant(mutant_sha256=_SHA_A.upper()),
    _mutant(mutant_sha256=_SHA_A[:-1] + "A"),
    _mutant(mutant_sha256=_SHA_A[:63]),
    _mutant(mutant_sha256=_SHA_A + "0"),
    _mutant(mutant_sha256=_SHA_A[:63] + "g"),
    _mutant(mutant_sha256=" " + _SHA_A[1:]),
    _mutant(mutant_sha256=_SHA_A[:63] + "\n"),
    _mutant(mutant_sha256="sha256:" + _SHA_A),
    _mutant(mutant_sha256=""), _mutant(mutant_sha256=None), _mutant(mutant_sha256=0),
    _mutant(mutant_sha256="0x" + _SHA_A[:62]),
    _mutant(mutant_sha256=_SHA_A[:32] + "_" + _SHA_A[33:]),
    # result is a valid command result
    _mutant(result=None),
    _mutant(result={k: v for k, v in _failing().items() if k != "rc"}),
    _mutant(result=dict(_failing(), stderr=None)),
    _mutant(result=_result(rc=1, failure_kind="lint")),
    # killed is a bool
    _mutant(killed=None), _mutant(killed=1), _mutant(killed=0), _mutant(killed="yes"),
    # killed is true exactly when the result is a real, untimed test failure
    _mutant(killed=True, result=_result(rc=0)),
    _mutant(killed=True, result=_result(rc=None, timed_out=True)),
    _mutant(killed=False, result=_failing()),
    _mutant(killed=False, result=_failing(rc=2)),
], ids=lambda value: repr(value)[:60])
def test_refuses_a_malformed_coverage_entry(entry):
    with pytest.raises(records.RecordError):
        records.validate_record("vetting", _vetting(coverage={"accept-null-corrections": entry}))
    # a bad entry beside a good one still fails, whichever comes first
    for coverage in ({"accept-null-corrections": _mutant(), "takeover-at-exact-max-age": entry},
                     {"takeover-at-exact-max-age": entry, "accept-null-corrections": _mutant()}):
        with pytest.raises(records.RecordError):
            records.validate_record("vetting", _vetting(coverage=coverage))


@pytest.mark.parametrize("coverage", [
    [], [_mutant()], "src/a.py", _mutant(), 0,
], ids=["empty-list", "list-of-entries", "str", "bare-entry", "int"])
def test_refuses_a_coverage_value_that_is_not_a_map(coverage):
    with pytest.raises(records.RecordError):
        records.validate_record("vetting", _vetting(coverage=coverage))


def test_both_new_keys_set_together_validate():
    record = _vetting(side_effects=_side_effects(stray=["docs/x.md"]),
                      coverage={"accept-null-corrections": _mutant(),
                                "takeover-at-exact-max-age": _mutant(
                                    mutant_sha256=_SHA_B, killed=False, result=_result(rc=0))})
    assert records.validate_record("vetting", record) is None
    broken = dict(record, side_effects=_side_effects(command="cand"))
    with pytest.raises(records.RecordError):
        records.validate_record("vetting", broken)


# -- vet: the side_effects check ---------------------------------------------


def _py(code):
    """One shell segment that runs `code` with this interpreter."""
    return shlex.quote(sys.executable) + " -c " + shlex.quote(code)


WRITE_README = _py("open('README.md', 'w').write('changed\\n')")
WRITE_MARKER = _py("open('candidate_marker.txt', 'w').write('x')")
WRITE_IGNORED = _py(
    "import os; os.makedirs('ignored', exist_ok=True); open('ignored/out.txt', 'w').write('x')"
)
STRAY_LINE = "1-calc: the side_effects check failed; see vetting.json"


def _repo_with_readme_and_gitignore(root):
    """The fixture task, plus a tracked `README.md` and a `.gitignore` listing `ignored/`."""
    _git(root, *IDENTITY, "init")
    (root / IMPL_NAME).write_text(BROKEN_IMPL, encoding="utf-8", newline="")
    (root / TEST_NAME).write_text(ORACLE, encoding="utf-8", newline="")
    (root / "README.md").write_text("docs\n", encoding="utf-8")
    (root / ".gitignore").write_text("ignored/\n", encoding="utf-8")
    _git(root, "add", IMPL_NAME, TEST_NAME, "README.md", ".gitignore")
    _git(root, *IDENTITY, "commit", "-m", "base")
    first = _git(root, "rev-parse", "HEAD")
    (root / IMPL_NAME).write_text(FIXED_IMPL, encoding="utf-8", newline="")
    _git(root, "add", IMPL_NAME)
    _git(root, *IDENTITY, "commit", "-m", "task")
    last = _git(root, "rev-parse", "HEAD")
    return {"repo": root, "first": first, "last": last, "impl": IMPL_NAME, "test": TEST_NAME}


def _vet_one(scratch, name, bound=1800.0, **spec_kwargs):
    bundle = _new_bundle(
        scratch, name, {"1-calc": spec_kwargs}, build=_repo_with_readme_and_gitignore
    )
    task = bundle.root / "tasks" / "1-calc"
    rc = attempt.vet(bundle.root, bound)
    return rc, task, _read_json(task / "vetting.json")


def test_vet_fails_when_the_test_command_edits_a_tracked_file_outside_writable(scratch, capsys):
    rc, task, record = _vet_one(scratch, "se-tracked", segments=(WRITE_README,))

    assert rc == 1
    assert STRAY_LINE in capsys.readouterr().err
    assert not (task / "ready").exists()
    assert record["ready"] is False
    assert record["side_effects"]["stray"] == ["README.md"]
    assert record["side_effects"]["command"] == "raw"
    assert record["necessity"] == {}


def test_vet_lists_every_stray_path_sorted_and_not_the_writable_or_oracle_files(scratch, capsys):
    both = _py(
        "open('z_last.txt', 'w').write('x'); open('README.md', 'w').write('y'); "
        "open('calc.py', 'a').write('# edit\\n')"
    )

    rc, _task, record = _vet_one(scratch, "se-sorted", segments=(both,))

    assert rc == 1
    assert STRAY_LINE in capsys.readouterr().err
    assert record["side_effects"]["stray"] == ["README.md", "z_last.txt"]


def test_vet_probes_candidate_cmd_instead_of_raw_test_cmd_when_it_is_set(scratch, capsys):
    rc, task, record = _vet_one(scratch, "se-candidate", candidate_cmd=[WRITE_MARKER])

    assert rc == 1
    assert STRAY_LINE in capsys.readouterr().err
    assert not (task / "ready").exists()
    assert record["side_effects"]["command"] == "candidate"
    assert record["side_effects"]["stray"] == ["candidate_marker.txt"]


def test_vet_probes_candidate_cmd_so_a_stray_raw_command_alone_does_not_fail(scratch, capsys):
    rc, task, record = _vet_one(
        scratch, "se-candidate-clean", segments=(WRITE_README,), candidate_cmd=["true"]
    )

    assert rc == 0, capsys.readouterr().err
    assert (task / "ready").exists()
    assert record["side_effects"]["command"] == "candidate"
    assert record["side_effects"]["stray"] == []


def test_vet_runs_raw_test_cmd_and_records_a_full_row_when_no_candidate_cmd_is_set(
    scratch, capsys
):
    rc, task, record = _vet_one(scratch, "se-raw")

    assert rc == 0, capsys.readouterr().err
    assert (task / "ready").exists()
    side_effects = record["side_effects"]
    # Contract change (PRD 00230 task 5): side_effects grew `setup` and `refusal`.
    assert set(side_effects) == {"command", "result", "stray", "setup", "refusal"}
    assert side_effects["setup"] is None and side_effects["refusal"] is None
    assert side_effects["command"] == "raw"
    assert side_effects["stray"] == []
    assert side_effects["result"]["rc"] == 0
    assert side_effects["result"]["timed_out"] is False
    # the default behavior's mutant breaks the oracle, so it is killed
    assert set(record["coverage"]) == {"break-add"}
    assert record["coverage"]["break-add"]["killed"] is True
    records.validate_record("vetting", record)


def test_vet_ignores_gitignored_output_the_test_command_writes(scratch, capsys):
    rc, task, record = _vet_one(scratch, "se-ignored", segments=(WRITE_IGNORED,))

    assert rc == 0, capsys.readouterr().err
    assert (task / "ready").exists()
    assert record["side_effects"]["stray"] == []


def test_vet_does_not_fail_the_check_on_a_nonzero_exit_that_touches_no_file(scratch, capsys):
    rc, task, record = _vet_one(scratch, "se-exit", candidate_cmd=["exit 3"])

    assert rc == 0, capsys.readouterr().err
    assert (task / "ready").exists()
    assert record["side_effects"]["command"] == "candidate"
    assert record["side_effects"]["result"]["rc"] == 3
    assert record["side_effects"]["stray"] == []


@pytest.mark.slow
def test_vet_fails_the_side_effects_check_when_the_command_times_out(scratch, capsys):
    rc, task, record = _vet_one(scratch, "se-timeout", bound=3.0, candidate_cmd=["sleep 60"])

    assert rc == 1
    assert STRAY_LINE in capsys.readouterr().err
    assert not (task / "ready").exists()
    assert record["side_effects"]["result"]["timed_out"] is True
    assert record["side_effects"]["stray"] == []
    assert record["necessity"] == {}


def test_vet_leaves_side_effects_and_coverage_null_when_an_earlier_check_fails(scratch, capsys):
    rc, task, record = _vet_one(scratch, "se-earlier", warmup=["exit 1"])

    assert rc == 1
    assert "the warmup check failed" in capsys.readouterr().err
    assert not (task / "ready").exists()
    assert "side_effects" in record and "coverage" in record
    assert record["side_effects"] is None
    assert record["coverage"] is None
    assert len(record) == len(records.VETTING_KEYS) == 11


# -- run: a vetting that predates the new checks is refused --------------------

@pytest.mark.parametrize(
    "dropped", [("side_effects",), ("side_effects", "coverage")], ids=["one-key", "both-keys"]
)
def test_run_refuses_vetting_without_side_effects(
    tmp_path, vetted, shim, capsys, monkeypatch, dropped
):
    root = _copy(vetted.root, tmp_path.resolve() / "bundle")
    record = _drop_keys(root, *dropped)
    dispatches = _stub_dispatch(monkeypatch)

    rc = _run_direct(root, "legacy", [_engine(shim, "pass")], "description")

    err = capsys.readouterr().err
    assert rc == 1
    assert f"run refused: {PREDATES}" in err, err
    assert not (root / "runs" / "legacy").exists()
    assert dispatches == []
    assert (root / "tasks" / "1-calc" / "ready").exists()  # the seal itself is intact
    if len(dropped) == 2:  # the legacy nine-key record still validates
        assert set(record) == set(records.VETTING_KEYS) - {"side_effects", "coverage"}
        assert records.validate_record("vetting", record) is None


def test_run_admits_a_freshly_vetted_eleven_key_record(tmp_path, vetted, shim, capsys, monkeypatch):
    root = _copy(vetted.root, tmp_path.resolve() / "bundle")
    record = _read_json(root / "tasks" / "1-calc" / "vetting.json")
    _stub_dispatch(monkeypatch)

    rc = _run_direct(root, "fresh", [_engine(shim, "pass")], "description")

    assert record["side_effects"] is not None and record["coverage"] is not None
    assert rc == 0, capsys.readouterr().err
    assert (root / "runs" / "fresh").is_dir()
