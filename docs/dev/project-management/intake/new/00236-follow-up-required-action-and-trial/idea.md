# follow-up: name the required action of the user, and keep a repeatable trial

Status: intake, not yet specced. Recorded 2026-12-25.

Source: the session that rewrote `skills/follow-up/SKILL.md` on 2026-12-24 and
2026-12-25 (commits `da4857b`, `92587c8`, `b7f2186`, `1b81a24`), and the
questions of the user after its third real run.

## Idea (from the session)

Three changes to the follow-up skill. They were not made at once, because
another session had uncommitted changes in `skills/follow-up/SKILL.md` (the
wait checks).

1. A wait for the user is a required action. The third real run reported
   `Required: none` while the current step of the plan waited for the user (to
   start a server). The user then asked why the plan waits. Rule to add to
   step 9 of the skill: when the current step, or an open step above it, waits
   for the user, the report gives its action under `Required`, with the
   command of its `Do:` line and what its wait check says now.
   Done 2026-12-25: step 9 of the skill has this rule (the `lazy` change). A
   trial run on a fixture reproduced the defect before the fix.
2. A repeatable trial. The skill is prose. It changed five times in two days,
   and a sixth change is in work. Each change came after one real run showed a
   defect: the order of the steps, long lines, labels, scope, text that breaks
   on a copy, waits. Each change was checked in a scratch repository that was
   thrown away. Keep that trial:
   - a fixture: a plan with known faults, and a final report with one item of
     each kind;
   - a prompt for a fresh agent that follows the skill on the fixture;
   - a checker in code for the result: the labels read in order, no open step
     line is over 100 characters, `plan.mjs check` passes, the pointer is on
     the first open step, no step is deleted, and each item has exactly one
     outcome line.
   The agent run is on demand. It is not a part of `uv run pytest`. The
   checker has its own tests.
3. Less hand work. The plan command of herdr-app has no `move`, no append
   below a heading and no fault for a long step line (handed over to a
   herdr-app session on 2026-12-25). When it has them, take the hand procedure
   for a move and the `rg` search for long lines out of the skill.

Order: change 1 is small and independent. Change 2 comes before the next large
change to the skill text. Change 3 comes after the herdr-app change.
