# Dispatch outside Claude Code

Keep control of the phase, state writes and decisions. Delegate individual assignments. Load each namespaced skill from the resolved package by name and follow its linked instructions even if the host has no skill tool. Translate tool names to equivalent capabilities. Keep all budgets, permission checks, stop conditions and evidence requirements.

## Before implementation

On first entry, give an isolated, read-only reviewer the raw PRD and repository access. Use high effort. Ask it to restate the intended behavior, map each acceptance criterion to an observable test, and identify conflicting requirements, scope gaps, missing dependencies and risks with citations. Verify findings. Record decisions and assumptions in the normal Autopilot audit and carry acceptance checks into planning. Pause for a material blocker. On resume, preserve settled decisions and completed work.

For full builds invoke `autopilot:design-solution` and `autopilot:plan-tasks` as the build gate directs. Preserve design review and plan checks. Apply `autopilot:work` to ready tasks in dependency order. Use its test author, implementor, adversary and patch reviewer at the prescribed steps. Keep task scope, test evidence, review and commits separate. Record attempts immediately via the task verbs. Verify the suite through `autopilot verify` at the work HEAD. Report passed, failed and skipped counts.

For code-selected solo or fast-track, use the matching lane runbook, including `autopilot:fast-track` where called. Preserve the solo zero-context pass, `lane-check` and escalation. Keep every fast-track reviewer per card. Use fresh reviewer contexts with only the card as Blake's specification. Never select a cheaper lane yourself.

## Match the role

- Use fresh native subagents with history inheritance disabled or independent, guarded CLI processes. Send the complete rendered persona and only the permitted task inputs. Give reviewers read-only access. Never resume a worker thread for review. Wait for every result.
- Follow the classifier, PRD tier floor and bounded model ladder. Haiku/low covers mechanical changes, Sonnet/medium routine work and Opus/high complex work. With a different provider, use an explicit supported equivalent at that tier and effort. Preserve named provider requirements. Reserve Fable rescue for explicit human authorization.
- When installed, use `~/.config/herdr-app/bin/agent-model.mjs ROLE` to resolve the actual model and effort before checking availability. For OpenAI workers use `autocodex.haiku`, `autocodex.sonnet` or `autocodex.opus`. Use `autocodex.escalation` only after the ladder permits it. Use `autocodex.review` for OpenAI review and `claude.opus`, `kiro.opus` or `copilot.opus` for Anthropic Opus review. Keep explicit overrides and required tier, effort and family. Stop on invalid settings.
- When `~/.config/herdr-app/bin/agent-off.mjs` is installed, run it with `sync` at entry. Before each dispatch, including retries and handoffs, run it with `check <agent> <model>`. Exit 75 means unavailable. Skip that route until reset. On a confirmed quota rejection, pipe only the provider notice to `notice <agent> <model>`, or use `record <agent> <model-or-> <reset-epoch-ms>` with `-` for an account limit. Never record prompts, ordinary output or permission errors. Try the next authorized route at the required tier and effort. Wait for the first reset only when none qualify.
- Check available models before dispatch. Record the role, task, attempt, actual launcher, model, effort, session and evidence location in the dispatch log or review. Keep logical tiers in their schema fields. Verify served models from host metadata. Never use auto or infer a family from a launcher.
- Stamp each attempt's `implementor` by the provider that served it: `codex` for OpenAI, `claude` for Anthropic, `gemini` for Google. A native subagent on an OpenAI host is `codex`, so the Codex implementor guard counts it. The guard cannot see in-session edits. A coordinator that Anthropic does not serve skips the rework micro lane and dispatches the task.
- Where the installed text falls back to a Claude subagent (Bob, Eve, design review), run an Anthropic-served reviewer. A native subagent of another provider is not that fallback. If no Anthropic route works, record the reviewer as unavailable.
- Preserve independent model families. For Anthropic reviewers use native Claude, Kiro or Copilot with an explicit Anthropic model at the required tier and high effort. Only native Claude has a launcher (`use-sonnet`). Build a Kiro or Copilot command from that CLI's own help: name the model, grant read-only tools, keep the prompt out of the argument list where the CLI allows, and confirm the served model in the output. On quota exhaustion try another authorized route for that family. Respect reset times, denials, recursion guards and retry limits. Never weaken permissions or count missing output as approval. If isolation, model choice or evidence cannot be established, use the installed pause procedure.

## Fresh completion review

Invoke `autopilot:review-work-completion` only from a fresh review session. A session that implemented this work must stop at handoff. On recovery, use the review gate's artifact checks before dispatch. Resume unfinished rework from its recorded IDs. Preserve the current review and ledger.

For each new full cycle use `review-stage` with the explicit resolved roster. Keep its preflight and telemetry. Replace only the staged Blake prompt with the stricter input below. Launch independent reviewers concurrently where possible. If slots are limited, keep prompts isolated across groups. Never pass sibling results.

- Alice receives the implementation context, diff, PRD, plan, tests and consensus rubric.
- Blake uses `autopilot:review-blindly` discipline on every cycle. Send only the following command's stdout as the prompt, with read-only repository access. Blake must locate the implementation independently. Exclude parent history, git history, state, plans, designs, diff, changed paths, test results and other reviews. Check for automatic context injection before launch. Discard a contaminated review.

```bash
python3 -IB ~/.agents/skills/drive-autopilot/scripts/prepare.py resume --blind
```

- Bob receives the assembled static review prompt with the doubt and de-slop appendix. Require all five doubt rules (D1-D5 in the current package) and the applicable consensus rubric. Preserve the Codex implementor guard, Eve or the documented substitute, and Carl when active. A host that blocks nested Codex can use an isolated native OpenAI reviewer at the required effort. Keep all other guard and fallback rules.

Validate raw outputs against each full rubric. Preserve evidence and actual reviewer names. Consolidate, verify and classify findings against the PRD. Use the installed review gate, `review-close`, cap checks and tail sweep. Run rework through the work procedure. A fresh session handles the next cycle or finalization. Never certify a missing lens, an unmet guard or a red suite.
