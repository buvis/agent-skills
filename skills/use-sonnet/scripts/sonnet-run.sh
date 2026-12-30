#!/bin/bash
# Run Claude Sonnet via the native `claude` CLI (headless `-p`).
# Previously routed through the `copilot` CLI, which billed Copilot credits for
# a model Claude already provides. `claude -p` is foreground-blocking and free
# of Copilot credits, so the autopilot review reviewers (Diana, blind review)
# stop spending Copilot on Sonnet.

set -eo pipefail

# Ensure mise-managed tools (claude itself, plus the build/test tools the
# reviewer invokes agentically) are on PATH. Matches codex-run.sh / gemini-run.sh.
if command -v mise &>/dev/null; then
    PATH="$(mise env -s bash < /dev/null 2>/dev/null | sed -n "s/^export PATH='\\(.*\\)'/\\1/p"):$PATH"
fi

# Don't leak autopilot loop state into the nested claude: the autopilot Stop
# hook gates its signal-file write on _AUTOPILOT_LOOP, and a reviewer subprocess
# must never write that signal. One unset covers both the Diana subagent and the
# foreground blind-review call site.
# ponytail: single env guard, not a wrapper.
unset _AUTOPILOT_LOOP

# Mark the child as a nested dispatch so the parent's hooks stay useful:
# track_cost tags the row nested:true (real spend, attributed), while notify /
# strunk-ruling-inject / observe_tool early-exit (no pings, injections, or
# per-call observations for reviewer children). Warden and aegis stay active.
export CLAUDE_NESTED=1

# The unset above also re-enables the nested claude's notify.py hook (it gates
# on _AUTOPILOT_LOOP), so every reviewer dispatch pinged "done" mid-batch.
# Mark the nested session quiet instead: notify.py silences Stop/idle_prompt
# when this is set; permission_prompt still pages.
export _CLAUDE_NOTIFY_QUIET=1

# Claude Code strips CLAUDE_CODE_OAUTH_TOKEN from its tool subprocesses, so a
# nested claude falls back to the shared Keychain login, which concurrent
# refreshes revoke ("OAuth token revoked", 2026-11-15). Load the long-lived
# setup token the way run-agent does when the caller's env lacks it, unless
# the caller opted into the Keychain login with RUN_AGENT_CLAUDE_LOGIN.
SETUP_TOKEN_FILE="${CLAUDE_SETUP_TOKEN_FILE:-$HOME/.local/secrets/claude-setup-token}"
if [ -z "${CLAUDE_CODE_OAUTH_TOKEN:-}" ] && [ -z "${RUN_AGENT_CLAUDE_LOGIN:-}" ] && [ -r "$SETUP_TOKEN_FILE" ]; then
    CLAUDE_CODE_OAUTH_TOKEN="$(<"$SETUP_TOKEN_FILE")"
    export CLAUDE_CODE_OAUTH_TOKEN
fi

# `sonnet` alias always resolves to the latest base Sonnet. No Copilot
# multiplier to dodge anymore - override with -m only when you need a specific
# model id or a different tier.
DEFAULT_MODEL="sonnet"
MODEL="$DEFAULT_MODEL"
MODEL_SET=""
EFFORT=""

MODE="prompt"  # prompt, interactive, resume, continue
PERM=""        # -a = acceptEdits (edits auto-approved, Bash still gated); -y = full bypass
ADD_DIRS=()
PROMPT=""
PROMPT_FILE=""
OUTPUT_FILE=""
SESSION_ID=""
RESUME_ID=""
TOOLS_ARGS=()

usage() {
    echo "Usage: $0 [options] [prompt]"
    echo ""
    echo "Runs Claude Sonnet via the native claude CLI (default model: $DEFAULT_MODEL)."
    echo ""
    echo "Options:"
    echo "  -m, --model MODEL      Override model (default: $DEFAULT_MODEL; e.g. opus, claude-sonnet-5)"
    echo "  --effort LEVEL         Explicit effort (default: sonnet/medium, opus/high, fable/xhigh)"
    echo "  -i, --interactive      Interactive mode with initial prompt"
    echo "  -a, --allow-edits      Auto-approve file edits (--permission-mode acceptEdits; other tools stay gated)"
    echo "  -y, --yolo             Full permissions (--permission-mode bypassPermissions); required for unattended agentic runs"
    echo "  -s, --silent           Accepted for compatibility (claude -p output is already clean)"
    echo "  -d, --dir DIR          Allow access to directory (can repeat)"
    echo "  -f, --file FILE        Read prompt from file"
    echo "  -o, --output FILE      Write output to file (via tee)"
    echo "  -r, --resume [ID]      Resume session (optionally specify ID)"
    echo "  -c, --continue         Resume most recent session"
    echo "  -S, --session-id UUID  Pin the Claude session id (print mode only)"
    echo "  -t, --tools LIST       Restrict tools; an empty string disables every tool"
    echo "  -R, --resume-print ID  Resume a specific session headlessly with a new prompt"
    echo "  -h, --help             Show this help"
    echo ""
    echo "Examples:"
    echo "  $0 'Analyze the codebase'"
    echo "  $0 -a 'Fix the bug in auth.ts'"
    echo "  $0 -m opus -p 'Hard reasoning task'"
    echo "  $0 -r"
}

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -m|--model)
            [ -n "$2" ] && [ "$2" != auto ] || { echo "ERROR: expected an explicit model" >&2; exit 1; }
            MODEL="$2"
            MODEL_SET=1
            shift 2
            ;;
        --effort)
            [ $# -ge 2 ] || { echo "ERROR: --effort requires a level" >&2; exit 1; }
            EFFORT="$2"
            shift 2
            ;;
        -i|--interactive)
            MODE="interactive"
            shift
            ;;
        -a|--allow-edits|--allow-tools)
            # --allow-tools kept as a deprecated spelling of -a; it now grants
            # acceptEdits, NOT bypass (the old mapping made -a a silent -y).
            PERM="--permission-mode acceptEdits"
            shift
            ;;
        -y|--yolo)
            PERM="--permission-mode bypassPermissions"
            shift
            ;;
        -s|--silent)
            # claude -p prints only the final assistant message; nothing to strip.
            shift
            ;;
        -d|--dir)
            ADD_DIRS+=("--add-dir" "$2")
            shift 2
            ;;
        -f|--file)
            PROMPT_FILE="$2"
            shift 2
            ;;
        -o|--output)
            OUTPUT_FILE="$2"
            shift 2
            ;;
        -r|--resume)
            MODE="resume"
            if [[ -n "${2:-}" && ! "$2" =~ ^- ]]; then
                PROMPT="$2"
                shift
            fi
            shift
            ;;
        -t|--tools)
            [ $# -ge 2 ] || { echo "ERROR: --tools requires a list (empty is allowed)" >&2; exit 1; }
            [[ "$2" != -* ]] || { echo "ERROR: --tools requires a list, not an option" >&2; exit 1; }
            TOOLS_ARGS=("--tools" "$2")
            shift 2
            ;;
        -R|--resume-print)
            [ $# -ge 2 ] && [ -n "$2" ] && [[ "$2" != -* ]] || { echo "ERROR: --resume-print requires a session ID" >&2; exit 1; }
            MODE="resume-print"
            RESUME_ID="$2"
            shift 2
            ;;
        -c|--continue)
            MODE="continue"
            shift
            ;;
        -S|--session-id)
            SESSION_ID="$2"
            shift 2
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            PROMPT="$1"
            shift
            ;;
    esac
done

# Read prompt from file if specified
if [ -n "$PROMPT_FILE" ]; then
    if [ ! -f "$PROMPT_FILE" ]; then
        echo "ERROR: Prompt file not found: $PROMPT_FILE" >&2
        exit 1
    fi
    PROMPT=$(cat "$PROMPT_FILE")
fi

selector="$HOME/.config/herdr-app/bin/agent-model.mjs"
if [ -x "$selector" ]; then
    case "$MODEL" in
        *fable*) tier=fable ;;
        *opus*) tier=opus ;;
        *haiku*) tier=haiku ;;
        *) tier=sonnet ;;
    esac
    pair=$("$selector" "helper.$tier")
    read -r default_model default_effort <<< "$pair"
    [ -n "$default_model" ] && [ -n "$default_effort" ] || exit 1
    [ -n "$MODEL_SET" ] || MODEL="$default_model"
    [ -n "$EFFORT" ] || EFFORT="$default_effort"
fi
if [ -z "$EFFORT" ]; then
    case "$MODEL" in
        *fable*) EFFORT=xhigh ;;
        *opus*) EFFORT=high ;;
        *haiku*) EFFORT=low ;;
        *) EFFORT=medium ;;
    esac
fi
case "$EFFORT" in
    low|medium|high|xhigh|max) ;;
    *) echo "ERROR: invalid effort: $EFFORT" >&2; exit 1 ;;
esac

# An optional host check can defer this exact route. The caller owns fallback policy.
availability="$HOME/.config/herdr-app/bin/agent-off.mjs"
if [ -x "$availability" ]; then
    "$availability" check claude "$MODEL" || exit $?
fi

# Build and run command
run_cmd() {
    if [ -n "$OUTPUT_FILE" ]; then
        "$@" 2>&1 | tee "$OUTPUT_FILE"
    else
        "$@"
    fi
}

# Pinning the session id only makes sense for a fresh headless run: resume and
# continue already carry an id, and interactive claude picks its own.
SESSION_ARGS=()
if [ "$MODE" = "resume-print" ]; then
    SESSION_ARGS=("--resume" "$RESUME_ID")
elif [ -n "$SESSION_ID" ]; then
    SESSION_ARGS=("--session-id" "$SESSION_ID")
fi

# --tools and --add-dir each take every value up to the next option, so both
# stand before --effort: directly before the prompt they would swallow it.
case $MODE in
    resume)
        if [ -n "$PROMPT" ]; then
            run_cmd claude --model "$MODEL" "${TOOLS_ARGS[@]}" --effort "$EFFORT" $PERM --resume "$PROMPT"
        else
            run_cmd claude --model "$MODEL" "${TOOLS_ARGS[@]}" --effort "$EFFORT" $PERM --resume
        fi
        ;;
    continue)
        run_cmd claude --model "$MODEL" "${TOOLS_ARGS[@]}" --effort "$EFFORT" $PERM --continue
        ;;
    interactive)
        if [ -z "$PROMPT" ]; then
            echo "ERROR: Prompt required for interactive mode" >&2
            usage >&2
            exit 1
        fi
        run_cmd claude --model "$MODEL" "${TOOLS_ARGS[@]}" "${ADD_DIRS[@]}" --effort "$EFFORT" $PERM "$PROMPT"
        ;;
    prompt|resume-print)
        if [ -z "$PROMPT" ]; then
            echo "ERROR: Prompt required" >&2
            usage >&2
            exit 1
        fi
        # Headless (--print) dispatch: guard child stdin so an unattended
        # background run can never hang on a child reading the inherited
        # stdin (PRD 00040 hang class). Interactive/resume/continue modes
        # keep stdin - they need the TTY.
        #
        # claude's own arg parser rejects a positional prompt starting with
        # "-" as an unknown option (no -- escape exists), which a prompt
        # sourced from a ledger checklist line ("- [ ] ...") hits every time.
        # Route those through stdin instead: claude --print reads the initial
        # prompt from stdin byte-verbatim when no positional prompt is given.
        case "$PROMPT" in
            -*)
                printf '%s' "$PROMPT" | run_cmd claude --print --model "$MODEL" "${TOOLS_ARGS[@]}" "${ADD_DIRS[@]}" --effort "$EFFORT" $PERM "${SESSION_ARGS[@]+"${SESSION_ARGS[@]}"}"
                ;;
            *)
                run_cmd claude --print --model "$MODEL" "${TOOLS_ARGS[@]}" "${ADD_DIRS[@]}" --effort "$EFFORT" $PERM "${SESSION_ARGS[@]+"${SESSION_ARGS[@]}"}" "$PROMPT" < /dev/null
                ;;
        esac
        ;;
esac
