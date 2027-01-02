# agent-skills

Portable personal skills for AI coding assistants. They reach each assistant through braid, the composer in [buvis-gems](https://github.com/buvis/gems).

`~/.agents/skills` is the generated discovery view, not the canonical Git
source. A skill is a directory containing `SKILL.md`; supporting `scripts/`,
`references/`, and `assets/` stay beside it.

## Install

If braid came from this repository (0.2.0 or earlier), first follow the upgrade steps under the braid entry in CHANGELOG.md. Without them, `braid` fails with `ModuleNotFoundError` and `uv tool install buvis-gems` fails with `Executable already exists: braid`.

If ~/.config/buvis/buvis-braid.yaml already exists, add - ~/git/src/github.com/buvis/agent-skills to its existing sources list before you run the commands below; appending a second sources: key makes the YAML invalid.

```bash
git clone https://github.com/buvis/agent-skills ~/git/src/github.com/buvis/agent-skills
uv tool install buvis-gems
mkdir -p ~/.config/buvis
test -e ~/.config/buvis/buvis-braid.yaml || printf 'sources:\n  - ~/git/src/github.com/buvis/agent-skills\n' > ~/.config/buvis/buvis-braid.yaml
braid --dry-run
braid
braid --check
```

braid usage, flags, machine-local sources, Kiro enrollment and Windows behavior are documented in buvis-gems (docs/source/tools/braid.rst).

## Source and overlay architecture

Do **not** make `~/.agents` a submodule of the home dotfiles repository. Keep
each ownership/security domain in its own normal checkout and compose them into
`~/.agents/skills` with per-skill symlinks:

```text
~/git/src/github.com/buvis/agent-skills/       # public personal source
~/git/src/<employer>/agent-skills/             # private internal source

~/.agents/skills/
├── create-prd -> <personal-source>/skills/create-prd
├── company-release -> <work-source>/skills/company-release
└── ...
```

braid reads source repositories from the sources list in ~/.config/buvis/buvis-braid.yaml; machine-only sources go in ~/.local/.config/buvis/buvis-braid.yaml. Use the key `sources+:` there; a plain `sources:` replaces the shared list.

The dotfiles repository should track only bootstrap/composition configuration,
not a submodule gitlink for `~/.agents`. This avoids a second parent commit
whenever the public skill repository advances.

Maintenance rules:

- Edit a skill in its owning source checkout. Existing links reflect content
  edits immediately; recomposition is needed only after adding, removing, or
  renaming a skill.
- Commit and push personal changes in the public `agent-skills` repository.
  Pull on another machine only to receive changes made elsewhere.
- Keep employer skills in a separate internal repository. Never copy them into,
  or create tracked links from, the public checkout.
- Prefer repository-scoped employer skills (`<work-repo>/.agents/skills`) when
  they apply only to that repository. Put a work skill in the global union only
  when it genuinely applies across work projects.
- The composer must reject duplicate skill names by default. Resolve a
  collision by renaming or by an explicit machine-local precedence rule; never
  depend on an assistant's host-specific discovery order.
- A generated-state manifest must record every link the composer owns. Cleanup
  may remove only those recorded links, never arbitrary files under
  `~/.agents/skills`.

`braid` discovers every configured source, rejects duplicate skill names before
writing, composes per-skill links under `~/.agents/skills`, and then projects
eligible skills to Claude. Enrolled Kiro installations get their own per-skill
links to that view. Codex and the default Copilot CLI profile read it directly.

## How each assistant sees skills

| Assistant | Personal discovery path | Setup | Verified |
|---|---|---|---|
| Claude Code | `~/.claude/skills` | Run `braid`; it creates per-skill links. | Yes - `braid --check` reports zero drift and the links resolve. |
| GitHub Copilot CLI | `~/.agents/skills`, `~/.copilot/skills` | Native with the default home. Project paths include `.github/skills`, `.agents/skills` and `.claude/skills`. | `copilot skill list` shows shared skills as personal by default or custom after registration. |
| Gemini CLI | `~/.agents/skills` | Native, no extra link. `gemini skills list --all` shows what it found; `gemini skills disable <name>` hides one per host. | Yes - `gemini skills list --all` returns the union, each entry located under `~/.agents/skills/`. |
| Codex | `~/.agents/skills` | Native, no extra link. | Yes - the CLI has no `skill list`, so a `codex exec` session was asked to name what it sees; it returned the union exactly, and none of `docs/plugin-skills/`. |
| Kiro | `~/.kiro/skills` | Enroll with `braid --kiro`; use `--kiro-agent NAME` for selected custom agents. | Paths and `skill://` resources follow Kiro documentation; live discovery still requires a Kiro session. |
| Goose | unknown | Not investigated. | No - not installed here. |

`braid --check` verifies the links. When a launcher sets `COPILOT_HOME` to a
directory other than `~/.copilot`, Copilot CLI skips `~/.agents/skills` by
default. To share skills with that profile, [register the directory](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#skill-locations)
once. Run both commands through the same launcher you use for work.

```bash
copilot skill add "$HOME/.agents/skills"
copilot skill list
```

Check that a shared skill such as `create-prd` appears under `Custom skills`.
Start a new session to pick up the change. Future `braid` updates use the same
directory.

`copilot skill disable` and `gemini skills disable` apply locally. Keep
documentation copies of plugin skills in `docs/plugin-skills/` so no host
offers them as runnable skills.

Do not link all of `~/.agents/skills` over `~/.claude/skills`: Claude-only
skills and plugin-owned skills also live there. `braid` links one skill at a
time, preserves destination-only entries, and skips names in
`.braidignore` policy files.

`~/.codex/skills` has a different job. Codex and its installers use it for
Codex-owned/system skills (notably `~/.codex/skills/.system`) and other
Codex-specific installations. Do not make it the shared source and do not
symlink it wholesale. User-authored cross-agent skills belong in
`~/.agents/skills`.

## .braidignore

`.braidignore` is intentional policy, not an error list. braid loads it from
~/.agents, every source repository, each file listed under `policies` in
`buvis-braid.yaml`, and each file passed with `--policy`. It holds exactly one
class of name: a skill Claude gets from a plugin, where a standalone copy would
become a duplicate unnamespaced command. Those copies still run on Codex and
Copilot, so they stay in the union view and are skipped only on the way to
`~/.claude/skills`.

It is not a way to hide a skill from Codex or Copilot. Those exclusions leave
the shared directory intact.

## Updating a skill

1. Resolve `~/.agents/skills/<name>` to its owning source checkout and edit the
   source, not the generated link farm.
2. If a newer standalone Claude definition exists, merge it into that source
   directory, keep its resources together, and replace avoidable host tool
   names with capability language (for example, “ask the user” or “spawn a
   sub-agent”).
3. If host coupling is real, keep it explicit in the `compatibility` frontmatter
   field. Do not pretend Claude hooks, Codex session storage, or a proprietary
   sub-agent API is portable.
4. Validate with the public repository's validator, then run `braid --check`.
5. Commit and push in the owning source repository. Recompose only if skill
   membership or names changed.

The current tree uses these compatibility classes:

- **Portable** — instructions and resources use ordinary filesystem, Git, or
  language tooling and can be followed by any capable assistant.
- **Portable compatibility copy** — the skill is owned by a Claude plugin, but
  a standalone copy remains under `~/.agents` for agents without that plugin.
  It is skipped when projecting back to Claude.
- **Documentation copy** — the prose of a plugin skill whose scripts, CLI, or
  agents stayed in the plugin. It is a specification, not a runnable procedure,
  so it lives in `docs/plugin-skills/` and no host discovers it.
- **Personal runtime** — callable from another assistant, but depends on this
  author's Claude/autoclaude files, wrappers, quotas, or review protocol.
- **Codex-specific / Claude-specific** — depends on that host's config,
  transcript format, hook lifecycle, or tool names. The frontmatter says so, and
  a skill that only Claude can run is kept out of `skills/` rather than ignored,
  since `.braidignore` cannot hide it from Codex or Copilot.

## Plugins: reuse versus port

A plugin is a package around skills and possibly agents, hooks, MCP servers,
commands, or executables. Sharing its `skills/` directory is not the same as
sharing the whole plugin.

- Reuse the same package when it implements the Agent Plugins 1.0/Open Plugin
  conventions supported by the target host and keeps host-specific behavior in
  namespaced adapters.
- Reuse portable `SKILL.md` content and MCP server definitions directly where
  the host supports them.
- Port the manifest and integration layer when the package is a legacy Claude
  plugin. Claude hook events, tool names, permissions, commands, agents, and
  `${CLAUDE_PLUGIN_ROOT}` are not automatically meaningful to another host.
- A recognized manifest is only an installability signal; test hooks, agents,
  resource paths, and permissions on every target.

GitHub Copilot recognizes several plugin manifest locations, including
`.claude-plugin/plugin.json`, and supports Agent Plugins. Kiro supports Agent
Plugins 1.0. Codex has its own plugin packaging and can reuse portable skills,
MCP, and host adapters, but a legacy Claude bundle is not automatically a Codex
plugin.

Current local policy:

| Claude plugin | Treatment outside Claude |
|---|---|
| `git-ferry` | Keep its six skills as standalone compatibility copies in `~/.agents`; skip them in `braid`. |
| `strunk` | Keep the language/testing skills as standalone compatibility copies; skip them in `braid`. |
| `claude-checkup` | Claude owns the audits and they need its config layout, so the copies here are documentation only and sit in `docs/plugin-skills/`. |
| `aegis` | `gateguard` documents a Claude hook and does nothing without it, so it is a documentation copy in `docs/plugin-skills/`. No cross-host behavior without a hook adapter. |
| `autopilot` | Use `drive-autopilot 00042-export.md` outside Claude Code with the installed runtime. Use `drive-autopilot resume` in a fresh session at each handoff. `drive-autopilot status` reads local state without the runtime. Phase documentation stays under `docs/plugin-skills/`. The standalone helpers `use-codex`, `use-gemini` and `use-sonnet` remain compatibility copies. |
| `warden` | Already carries Codex and Copilot adapters in addition to Claude integration; continue moving it toward one multi-host plugin. |
| `loupe` | Hook-heavy Claude plugin; port the hook/event adapter before reuse. |
| `agoge` | Claude agent pack; its prompts are reusable, but agent declarations and orchestration need host adapters. |
| `frontend-design` | Treat as vendor/plugin-owned; install the host's corresponding plugin or keep a separate portable skill. |

For a new cross-host plugin, prefer one repository with portable `skills/` and
MCP definitions at the root, plus small `.claude-plugin`, `.codex-plugin`, and
other host adapters. Do not maintain divergent copies of the skill prose unless
the behavior truly differs.

## References

- [OpenAI: Build skills](https://learn.chatgpt.com/docs/build-skills)
- [OpenAI: Plugins](https://learn.chatgpt.com/docs/plugins)
- [Claude Code: skills and symlink discovery](https://code.claude.com/docs/en/slash-commands)
- [GitHub Copilot: agent skills](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills)
- [GitHub Copilot: plugins](https://docs.github.com/en/copilot/concepts/agents/about-plugins)
- [GitHub Copilot: plugin manifest reference](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference)
- [Kiro: skills](https://kiro.dev/docs/skills/)
- [Kiro: Agent Plugins support](https://kiro.dev/blog/powers-supports-plugins/)
- [Agent Plugins specification](https://agent-plugins.org/)
