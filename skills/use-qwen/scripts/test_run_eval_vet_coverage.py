"""Tests for the coverage vet check and the spec.json `behaviors` it reads."""
import dataclasses
import hashlib
import json
import re
import runpy
from pathlib import Path

import pytest

from eval_harness import attempt, records, spec
from eval_harness_fixtures import IDENTITY, _git
from eval_harness_run_helpers import (
    NO_BEHAVIORS,
    PREDATES,
    _copy,
    _diff_to,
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

_DIR = "7-fix-the-parser"


# -- helpers ---------------------------------------------------------------


def _payload(**overrides):
    """A minimal description-shape payload; pass _ABSENT to drop a key.

    `warmup` is set so the blame check has a second distinctive sibling that
    is valid in every spec built here.
    """
    body = {
        "repo": "/repo/root",
        "first": "aaaaaaa",
        "last": "bbbbbbb",
        "raw_test_cmd": ["pytest", "-q"],
        "warmup": ["uv", "sync", "--frozen"],
        "task_text": "make the failing tests pass",
    }
    for key, value in overrides.items():
        if value is _ABSENT:
            body.pop(key, None)
        else:
            body[key] = value
    return body


def _tdd_payload(**overrides):
    return _payload(
        architecture="one module, no I/O",
        invariants=["pure functions only"],
        read_anchors=[
            {"path": "src/mod.py", "symbol": "parse", "start_line": 10, "end_line": 42}
        ],
        **overrides,
    )


def _behavior(**overrides):
    """One valid behavior entry; pass _ABSENT to drop a key."""
    entry = {
        "id": "make-tests-pass",
        "text": "make the failing tests pass",
        "mutant": "mutants/make-tests-pass.patch",
    }
    for key, value in overrides.items():
        if value is _ABSENT:
            entry.pop(key, None)
        else:
            entry[key] = value
    return entry


def _write_spec(tmp_path, body, dir_name=_DIR):
    """Write spec.json, plus a patch file for every string `mutant` it names.

    The mutant files exist on disk (where they land inside tmp_path) so a
    rejection comes from the shape of `behaviors`, not from a missing file.
    """
    spec_dir = tmp_path / "tasks" / dir_name
    spec_dir.mkdir(parents=True)
    (spec_dir / "spec.json").write_text(json.dumps(body))
    behaviors = body.get("behaviors")
    for entry in behaviors if isinstance(behaviors, list) else []:
        mutant = entry.get("mutant") if isinstance(entry, dict) else None
        if not (isinstance(mutant, str) and mutant):
            continue
        target = (spec_dir / mutant).resolve()
        if target.is_relative_to(tmp_path.resolve()):
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("--- a/src/mod.py\n+++ b/src/mod.py\n")
    return spec_dir


def _load(tmp_path, body, shape="description", dir_name=_DIR):
    return spec.load_spec(_write_spec(tmp_path, body, dir_name), shape)


def _assert_blames_behaviors(exc_info):
    """The message names `behaviors` and none of its valid siblings."""
    message = str(exc_info.value)
    assert "behaviors" in message
    for other in ("raw_test_cmd", "warmup"):
        assert other not in message, (
            f"{other!r} is valid in this spec, but the message blames it too: "
            f"{message!r}"
        )


def _assert_loaded(loaded, behaviors):
    assert isinstance(loaded.behaviors, tuple)
    assert len(loaded.behaviors) == len(behaviors)
    for got, want in zip(loaded.behaviors, behaviors):
        assert isinstance(got, spec.Behavior)
        assert got.id == want["id"]
        assert got.text == want["text"]
        assert Path(got.mutant) == Path(want["mutant"])


# -- Behavior and Spec.behaviors -------------------------------------------


def test_behavior_is_a_frozen_record_of_id_text_and_mutant():
    behavior = spec.Behavior(
        id="retry-on-429", text="retry on 429", mutant="mutants/retry.patch"
    )

    assert (behavior.id, behavior.text) == ("retry-on-429", "retry on 429")
    assert Path(behavior.mutant) == Path("mutants/retry.patch")
    with pytest.raises(dataclasses.FrozenInstanceError):
        behavior.id = "something-else"


def test_spec_behaviors_field_follows_candidate_cmd_and_defaults_empty():
    fields = dataclasses.fields(spec.Spec)
    names = [field.name for field in fields]

    assert names.index("behaviors") == names.index("candidate_cmd") + 1
    assert fields[names.index("behaviors")].default == ()


@pytest.mark.parametrize("shape", ["description", "tdd"])
def test_spec_without_behaviors_loads_an_empty_tuple(tmp_path, shape):
    body = _tdd_payload() if shape == "tdd" else _payload()

    loaded = _load(tmp_path, body, shape=shape)

    assert loaded.behaviors == ()


# Rows share no id, text or mutant, and differ in length, so a loader that
# answers from constants, keeps only the first or last entry, or reorders
# entries fails at least one row. The third row's ids share prefixes and its
# mutants share stems, so prefix or substring matching cannot pass for the
# uniqueness check, and `a.patch.patch` still ends in `.patch`.
@pytest.mark.parametrize(
    "task_text,behaviors",
    [
        (
            "accept null corrections, and take over at exact max age",
            [
                {
                    "id": "accept-null-corrections",
                    "text": "accept null corrections",
                    "mutant": "mutants/accept-null.patch",
                },
                {
                    "id": "takeover-at-exact-max-age",
                    "text": "take over at exact max age",
                    "mutant": "mutants/takeover.patch",
                },
            ],
        ),
        (
            "retry on 429",
            [
                {
                    "id": "retry-on-429",
                    "text": "retry on 429",
                    "mutant": "mutants/retry-429.patch",
                },
            ],
        ),
        (
            "accept null, accept null corrections, then accept null corrections twice",
            [
                {"id": "accept-null", "text": "accept null", "mutant": "mutants/a.patch"},
                {
                    "id": "accept-null-corrections",
                    "text": "accept null corrections",
                    "mutant": "mutants/ab.patch",
                },
                {
                    "id": "accept-null-corrections-2",
                    "text": "accept null corrections twice",
                    "mutant": "mutants/a.patch.patch",
                },
            ],
        ),
    ],
    ids=["two-behaviors", "one-behavior", "shared-prefixes"],
)
def test_spec_loads_each_behavior_in_order(tmp_path, task_text, behaviors):
    body = _payload(task_text=task_text, behaviors=behaviors)

    loaded = _load(tmp_path, body)

    _assert_loaded(loaded, behaviors)


def test_spec_loads_behaviors_in_a_tdd_spec(tmp_path):
    behaviors = [
        _behavior(id="v2-api-stays-stable", mutant="mutants/v2-api.patch"),
        _behavior(id="2fa-login-required", mutant="mutants/2fa.patch"),
    ]

    loaded = _load(tmp_path, _tdd_payload(behaviors=behaviors), shape="tdd")

    _assert_loaded(loaded, behaviors)


def test_spec_reads_behaviors_from_the_spec_dir_it_was_given(tmp_path):
    first = [_behavior(id="first-task-rule", mutant="mutants/first.patch")]
    second = [_behavior(id="second-task-rule", mutant="mutants/second.patch")]
    first_dir = _write_spec(tmp_path, _payload(behaviors=first), "3-first")
    second_dir = _write_spec(tmp_path, _payload(behaviors=second), "4-second")

    _assert_loaded(spec.load_spec(second_dir, "description"), second)
    _assert_loaded(spec.load_spec(first_dir, "description"), first)


# -- behaviors: rejection --------------------------------------------------


# Every bad row has a good twin of the same shape in the happy-path tests
# above: kebab ids with digits and shared prefixes load, so a check that only
# knows these bad ids cannot stand in for the kebab-case rule; and
# `mutants/<name>.patch` paths load, so neither can a check that rejects every
# mutant.
MALFORMED_BEHAVIORS = {
    "empty-list": [],
    "explicit-null": None,
    "non-list-str": "make-tests-pass",
    "non-list-int": 5,
    "non-list-dict": _behavior(),
    "non-object-str-entry": [_behavior(), "make-tests-pass"],
    "non-object-int-entry": [5],
    "non-object-null-entry": [None],
    "non-object-list-entry": [["make-tests-pass", "text", "mutants/a.patch"]],
    "missing-id": [_behavior(id=_ABSENT)],
    "missing-text": [_behavior(text=_ABSENT)],
    "missing-mutant": [_behavior(mutant=_ABSENT)],
    "empty-entry": [{}],
    "extra-key": [_behavior(note="why this matters")],
    "extra-key-severity": [_behavior(severity="high")],
    "extra-key-on-second-entry": [
        _behavior(),
        _behavior(id="second-rule", mutant="mutants/second.patch", weight=1),
    ],
    "duplicate-id": [
        _behavior(id="accept-null-corrections", mutant="mutants/one.patch"),
        _behavior(id="accept-null-corrections", mutant="mutants/two.patch"),
    ],
    "duplicate-id-not-adjacent": [
        _behavior(id="retry-on-429", mutant="mutants/one.patch"),
        _behavior(id="keep-v2-stable", mutant="mutants/two.patch"),
        _behavior(id="retry-on-429", mutant="mutants/three.patch"),
    ],
    "id-uppercase": [_behavior(id="Accept-null-corrections")],
    "id-underscore": [_behavior(id="accept_null_corrections")],
    "id-space": [_behavior(id="accept null corrections")],
    "id-double-hyphen": [_behavior(id="accept--null-corrections")],
    "id-leading-hyphen": [_behavior(id="-accept-null-corrections")],
    "id-trailing-hyphen": [_behavior(id="accept-null-corrections-")],
    "id-non-ascii": [_behavior(id="accept-null-correctíons")],
    "id-dot": [_behavior(id="accept-null.corrections")],
    "id-trailing-newline": [_behavior(id="accept-null-corrections\n")],
    "id-leading-tab": [_behavior(id="\taccept-null")],
    "id-empty": [_behavior(id="")],
    "id-int": [_behavior(id=429)],
    "id-null": [_behavior(id=None)],
    "text-empty": [_behavior(text="")],
    "text-int": [_behavior(text=5)],
    "text-null": [_behavior(text=None)],
    "text-list": [_behavior(text=["make the failing tests pass"])],
    "mutant-int": [_behavior(mutant=5)],
    "mutant-null": [_behavior(mutant=None)],
    "mutant-empty": [_behavior(mutant="")],
    "mutant-outside-mutants": [_behavior(mutant="src/make-tests-pass.patch")],
    "mutant-at-task-root": [_behavior(mutant="make-tests-pass.patch")],
    "mutant-dir-name-prefix": [_behavior(mutant="mutantsx/make-tests-pass.patch")],
    "mutant-dir-name-suffix": [_behavior(mutant="old-mutants/make-tests-pass.patch")],
    "mutant-nested-mutants": [_behavior(mutant="src/mutants/make-tests-pass.patch")],
    "mutant-wrong-suffix": [_behavior(mutant="mutants/make-tests-pass.diff")],
    "mutant-patch-not-last": [_behavior(mutant="mutants/make-tests-pass.patch.orig")],
    "mutant-patch-without-dot": [_behavior(mutant="mutants/make-tests-passpatch")],
    "mutant-absolute": [_behavior(mutant="/mutants/make-tests-pass.patch")],
    "mutant-parent-escape": [_behavior(mutant="../mutants/make-tests-pass.patch")],
    "mutant-escape-from-mutants": [_behavior(mutant="mutants/../../evil.patch")],
    "mutant-escape-to-task-root": [_behavior(mutant="mutants/../evil.patch")],
    # A task-relative path in this harness never holds a backslash.
    "mutant-backslash-escape": [_behavior(mutant="mutants/..\\..\\evil.patch")],
    "mutant-backslash-separator": [_behavior(mutant="mutants\\make-tests-pass.patch")],
}


@pytest.mark.parametrize(
    "behaviors", list(MALFORMED_BEHAVIORS.values()), ids=list(MALFORMED_BEHAVIORS)
)
def test_spec_rejects_malformed_behaviors(tmp_path, behaviors):
    with pytest.raises(spec.SpecError) as exc_info:
        _load(tmp_path, _payload(behaviors=behaviors))

    _assert_blames_behaviors(exc_info)


def test_spec_rejects_malformed_behaviors_with_an_absolute_path_into_mutants(
    tmp_path,
):
    # The absolute path names the very file a relative `mutants/...` would,
    # and the file exists: only "task-relative" can reject it.
    absolute = tmp_path / "tasks" / _DIR / "mutants" / "make-tests-pass.patch"
    behaviors = [_behavior(mutant=str(absolute))]

    with pytest.raises(spec.SpecError) as exc_info:
        _load(tmp_path, _payload(behaviors=behaviors))

    assert absolute.is_file()
    _assert_blames_behaviors(exc_info)


def test_spec_rejects_malformed_behaviors_in_a_tdd_spec_too(tmp_path):
    behaviors = [_behavior(), _behavior(mutant="mutants/other.patch")]

    with pytest.raises(spec.SpecError) as exc_info:
        _load(tmp_path, _tdd_payload(behaviors=behaviors), shape="tdd")

    _assert_blames_behaviors(exc_info)


# -- vet: the coverage check -------------------------------------------------

BASE_CORRECTIONS = "def apply(corrections):\n    return corrections\n"
CANONICAL_CORRECTIONS = (
    "def apply(corrections):\n"
    "    if corrections is None or isinstance(corrections, str):\n"
    '        raise TypeError("corrections must be a list")\n'
    "    return list(corrections)\n"
)
# Asserts only that a string is rejected and a list is kept: no `None` case, no message check.
CORRECTIONS_ORACLE = (
    "import pytest\n\nfrom corrections import apply\n\n\n"
    "def test_apply_rejects_a_string():\n"
    "    with pytest.raises(TypeError):\n"
    '        apply("fix the typo")\n\n\n'
    "def test_apply_keeps_a_list_of_corrections():\n"
    '    assert apply(["a", "b"]) == ["a", "b"]\n'
)
CORRECTIONS_TASK_TEXT = (
    "reject a string as corrections, reject null as corrections, "
    "say that corrections must be a list, and keep a list of corrections"
)
# id -> (behavior text, the canonical file after the mutation). Two survive the oracle
# (null, message); two break a thing it asserts (string, list).
MUTANT_EDITS = {
    "accept-null-corrections": (
        "reject null as corrections",
        # dropping the guard alone leaves `list(None)`, still a TypeError: return for `None`
        CANONICAL_CORRECTIONS.replace("corrections is None or ", "").replace(
            "list(corrections)", "list(corrections or ())"
        ),
    ),
    "reject-string-corrections": (
        "reject a string as corrections",
        CANONICAL_CORRECTIONS.replace(" or isinstance(corrections, str)", ""),
    ),
    "reword-error-message": (
        "say that corrections must be a list",
        CANONICAL_CORRECTIONS.replace("must be a list", "must be a sequence"),
    ),
    "keep-list-of-corrections": (
        "keep a list of corrections",
        CANONICAL_CORRECTIONS.replace("return list(corrections)", "return None"),
    ),
}
# A patch against a file the canonical tree does not have: it cannot apply.
UNAPPLIABLE_PATCH = (
    "diff --git a/no_such_file.py b/no_such_file.py\n"
    "--- a/no_such_file.py\n+++ b/no_such_file.py\n"
    "@@ -1 +1 @@\n-old\n+new\n"
)
COVERAGE_LINE = "1-calc: the coverage check failed; see vetting.json"
SHA256_HEX = re.compile(r"^[0-9a-f]{64}$")


def _corrections_repo(root):
    """Base: `apply` accepts anything and nothing tests it; the task commit makes it validate
    `corrections` and adds an oracle that checks strings and lists, never `None`."""
    _git(root, *IDENTITY, "init")
    (root / "corrections.py").write_text(BASE_CORRECTIONS, encoding="utf-8", newline="")
    _git(root, "add", "corrections.py")
    _git(root, *IDENTITY, "commit", "-m", "base: apply() accepts anything")
    first = _git(root, "rev-parse", "HEAD")
    (root / "corrections.py").write_text(CANONICAL_CORRECTIONS, encoding="utf-8", newline="")
    (root / "test_corrections.py").write_text(CORRECTIONS_ORACLE, encoding="utf-8", newline="")
    _git(root, "add", "corrections.py", "test_corrections.py")
    _git(root, *IDENTITY, "commit", "-m", "task: apply() validates corrections")
    last = _git(root, "rev-parse", "HEAD")
    return {"repo": root, "first": first, "last": last}


def _corrections_bundle(scratch, name, ids, extra_patches=None, **spec_kwargs):
    """A bundle whose behaviors are `ids` (keys of MUTANT_EDITS, in spec order); an id in
    `extra_patches` ({id: patch text}) gets that text as its mutant file instead."""
    patches = extra_patches or {}
    behaviors = [
        {"id": bid, "text": MUTANT_EDITS[bid][0], "mutant": f"mutants/{bid}.patch"}
        for bid in ids
    ]
    bundle = _new_bundle(
        scratch, name,
        {"1-calc": dict(task_text=CORRECTIONS_TASK_TEXT, behaviors=behaviors, **spec_kwargs)},
        build=_corrections_repo,
    )
    task = bundle.root / "tasks" / "1-calc"
    (task / "mutants").mkdir()
    for bid in ids:
        patch = patches[bid].encode() if bid in patches else _diff_to(
            bundle.infos["1-calc"], "corrections.py", MUTANT_EDITS[bid][1]
        )
        (task / "mutants" / f"{bid}.patch").write_bytes(patch)
    bundle.task = task
    return bundle


def test_the_null_mutant_accepts_null_where_the_canonical_code_rejects_it(tmp_path):
    def apply_of(source):
        (tmp_path / "corrections.py").write_text(source, encoding="utf-8")
        return runpy.run_path(str(tmp_path / "corrections.py"))["apply"]

    with pytest.raises(TypeError):
        apply_of(CANONICAL_CORRECTIONS)(None)
    # a mutant that still raised TypeError for `None` would survive an oracle that tests `None`
    assert apply_of(MUTANT_EDITS["accept-null-corrections"][1])(None) == []


def test_vet_fails_the_coverage_check_when_the_oracle_survives_a_mutant(scratch, capsys):
    ids = ["accept-null-corrections", "reject-string-corrections"]
    bundle = _corrections_bundle(scratch, "cov-survives", ids)

    rc = attempt.vet(bundle.root, 1800.0)

    assert rc == 1
    assert COVERAGE_LINE in capsys.readouterr().err
    assert not (bundle.task / "ready").exists()
    record = _read_json(bundle.task / "vetting.json")
    records.validate_record("vetting", record)
    assert record["ready"] is False
    # the oracle never says what `None` does, so that mutant lives; the string one dies
    assert record["coverage"]["accept-null-corrections"]["killed"] is False
    assert record["coverage"]["reject-string-corrections"]["killed"] is True
    assert record["coverage"]["accept-null-corrections"]["result"]["rc"] == 0
    assert record["coverage"]["reject-string-corrections"]["result"]["rc"] != 0
    assert record["necessity"] == {}


def test_vet_fails_the_coverage_check_for_a_spec_without_behaviors(scratch, capsys):
    bundle = _new_bundle(scratch, "cov-none", {"1-calc": {"behaviors": NO_BEHAVIORS}})
    task = bundle.root / "tasks" / "1-calc"
    assert "behaviors" not in _read_json(task / "spec.json")

    rc = attempt.vet(bundle.root, 1800.0)

    assert rc == 1
    assert COVERAGE_LINE in capsys.readouterr().err
    assert not (task / "ready").exists()
    record = _read_json(task / "vetting.json")
    records.validate_record("vetting", record)
    assert record["coverage"] == {}
    assert record["necessity"] == {}
    assert record["ready"] is False


def test_vet_records_every_surviving_mutant_and_does_not_stop_at_the_first(scratch, capsys):
    ids = ["accept-null-corrections", "reject-string-corrections", "reword-error-message"]
    bundle = _corrections_bundle(scratch, "cov-every", ids)

    rc = attempt.vet(bundle.root, 1800.0)

    assert rc == 1
    assert COVERAGE_LINE in capsys.readouterr().err
    coverage = _read_json(bundle.task / "vetting.json")["coverage"]
    # every behavior ran, including the survivor after the killed one (vetting.json is
    # written with sorted keys, so key order says nothing)
    assert set(coverage) == set(ids)
    assert [coverage[bid]["killed"] for bid in ids] == [False, True, False]
    assert set(coverage["reword-error-message"]) == {"mutant_sha256", "result", "killed"}


def test_vet_records_an_unappliable_mutant_as_not_killed_with_the_failed_apply(scratch, capsys):
    ids = ["accept-null-corrections", "reject-string-corrections"]
    patches = {"accept-null-corrections": UNAPPLIABLE_PATCH}
    bundle = _corrections_bundle(scratch, "cov-unappliable", ids, extra_patches=patches)

    rc = attempt.vet(bundle.root, 1800.0)

    assert rc == 1
    assert COVERAGE_LINE in capsys.readouterr().err
    coverage = _read_json(bundle.task / "vetting.json")["coverage"]
    entry = coverage["accept-null-corrections"]
    assert entry["killed"] is False
    assert isinstance(entry["result"]["rc"], int) and entry["result"]["rc"] != 0
    # the next behavior still ran, on a clean clone
    assert coverage["reject-string-corrections"]["killed"] is True
    assert entry["mutant_sha256"] == hashlib.sha256(UNAPPLIABLE_PATCH.encode()).hexdigest()


@pytest.mark.parametrize("missing_index", [0, 1, 2], ids=["first", "middle", "last"])
def test_vet_records_a_missing_mutant_file_as_not_killed_and_still_runs_the_others(
    scratch, capsys, missing_index
):
    ids = ["reword-error-message", "reject-string-corrections", "keep-list-of-corrections"]
    bundle = _corrections_bundle(scratch, f"cov-missing-{missing_index}", ids)
    missing = ids[missing_index]
    (bundle.task / "mutants" / f"{missing}.patch").unlink()

    rc = attempt.vet(bundle.root, 1800.0)

    assert rc == 1
    assert COVERAGE_LINE in capsys.readouterr().err
    assert not (bundle.task / "ready").exists()
    record = _read_json(bundle.task / "vetting.json")
    records.validate_record("vetting", record)
    assert record["ready"] is False
    coverage = record["coverage"]
    assert set(coverage) == set(ids)
    entry = coverage[missing]
    assert set(entry) == {"mutant_sha256", "result", "killed"}
    assert entry["killed"] is False
    assert isinstance(entry["result"]["rc"], int) and entry["result"]["rc"] != 0
    assert entry["mutant_sha256"] == hashlib.sha256(b"").hexdigest()
    for bid in ids:
        if bid == "reword-error-message" or bid == missing:
            continue
        other = coverage[bid]
        mutant_bytes = (bundle.task / "mutants" / f"{bid}.patch").read_bytes()
        assert other["killed"] is True
        assert other["mutant_sha256"] == hashlib.sha256(mutant_bytes).hexdigest()


def test_vet_passes_when_every_mutant_is_killed_and_hashes_each_mutant_file(scratch, capsys):
    ids = ["reject-string-corrections", "keep-list-of-corrections"]
    bundle = _corrections_bundle(scratch, "cov-killed", ids)

    rc = attempt.vet(bundle.root, 1800.0)

    assert rc == 0, capsys.readouterr().err
    assert (bundle.task / "ready").exists()
    record = _read_json(bundle.task / "vetting.json")
    records.validate_record("vetting", record)
    coverage = record["coverage"]
    assert set(coverage) == set(ids)
    hashes = []
    for bid in ids:
        entry = coverage[bid]
        assert entry["killed"] is True
        assert SHA256_HEX.match(entry["mutant_sha256"])
        mutant_bytes = (bundle.task / "mutants" / f"{bid}.patch").read_bytes()
        assert entry["mutant_sha256"] == hashlib.sha256(mutant_bytes).hexdigest()
        hashes.append(entry["mutant_sha256"])
    assert hashes[0] != hashes[1]
    assert record["necessity"] != {}


def test_vet_leaves_coverage_null_when_an_earlier_check_fails(scratch, capsys):
    bundle = _corrections_bundle(
        scratch, "cov-earlier", ["reject-string-corrections"], warmup=["exit 1"]
    )

    rc = attempt.vet(bundle.root, 1800.0)

    assert rc == 1
    assert "the warmup check failed" in capsys.readouterr().err
    record = _read_json(bundle.task / "vetting.json")
    assert record["coverage"] is None
    assert not (bundle.task / "ready").exists()


# -- run: a vetting without coverage is refused --------------------------------


def test_run_refuses_vetting_without_coverage(tmp_path, vetted, shim, capsys, monkeypatch):
    root = _copy(vetted.root, tmp_path.resolve() / "bundle")
    record = _drop_keys(root, "coverage")
    assert record["side_effects"] is not None  # only coverage goes missing
    dispatches = _stub_dispatch(monkeypatch)

    rc = _run_direct(root, "legacy", [_engine(shim, "pass")], "description")

    err = capsys.readouterr().err
    assert rc == 1
    assert f"run refused: {PREDATES}" in err, err
    assert not (root / "runs").exists()
    assert dispatches == []
    assert (root / "tasks" / "1-calc" / "ready").exists()
