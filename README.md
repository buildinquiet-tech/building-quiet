# Building Quiet

> The public R&D bench behind [@build.inquiet](https://instagram.com/build.inquiet). Real Claude Code hooks, skills and the free products, all in one place. Faceless. Reproducible. Free.

Every file here runs in a real working setup. Nothing is mocked for the camera, and this repo is the only code that ever appears on camera.

| Folder | What |
|---|---|
| [`hooks/`](./hooks) | 47 production hooks for Claude Code. Discipline at the tool-call layer: economic-burn prevention, routing audit, completion-depth enforcement, anonymity-class checks, claim-source provenance. Reference below. |
| [`skills/`](./skills) | SKILL.md files: `voice-dna-multi-brand` (one voice file per brand, no bleed), `auto-memory-doctrine`. |
| [`products/`](./products) | Source for the free Gumroad downloads. Each one is built from a tagged commit by `scripts/build_product.py`, so what you download is exactly what is here. |
| [`demos/`](./demos) | Small, self-contained examples used in videos. |
| [`tests/`](./tests) | Tests for the more complex hooks. |
| [`tools/`](./tools) | `rules_audit.py`: what Claude Code loads before you type, and what makes rules slip. |
| [`SKILLS.md`](./SKILLS.md) | Community-sourced skills that pair with these hooks. |

### Free list: 5 Claude Code plugins to install first

Four from Anthropic's official marketplace, one from Addy Osmani, every install line included: [lists/5-free-claude-code-plugins.md](./lists/5-free-claude-code-plugins.md).

### Free list: Claude Code subagents, one page per job

Four example agent pages (hook-finder, script-writer, reviewer, cutter) with the docs behind each field: [lists/claude-code-subagent-pipeline.md](./lists/claude-code-subagent-pipeline.md).

Which model for which job, as a three-row table with a subagent page: [lists/which-model-for-which-job.md](./lists/which-model-for-which-job.md).

Running several sessions at once without collisions: [lists/run-parallel-sessions-without-collisions.md](./lists/run-parallel-sessions-without-collisions.md).

### Free tool: Rules Audit

```bash
python3 tools/rules_audit.py /path/to/your/project
```

Lists every instruction file Claude Code loads before you type a word, with its size, line count and a token estimate. It flags four things that make rules stop holding: a loaded file over 200 lines, a MEMORY.md past its load limit, an `@import` that points nowhere, and the same rule written in two loaded files. It also reads your permission settings and flags the gaps that matter when Claude runs unattended: an allow rule that lets every shell command run, an allow list with no deny rules, and no deny rule for `.env` or secrets files. Read-only, standard library only. `--selfcheck` runs its 26 tests. The load rules come from the [memory docs](https://code.claude.com/docs/en/memory).

Next step, if you want it: the Proof Kit adds guards that block instead of warn. $39: [buildinquiet.gumroad.com/l/proof-kit](https://buildinquiet.gumroad.com/l/proof-kit)

### Free plugin: the Starter

```bash
claude plugin install starter --marketplace buildinquiet-tech/building-quiet
```

A CLAUDE.md template, three setup skills (`/starter:claude-md`, `/starter:done-when`, `/starter:check-setup`) and two guards that block `rm -rf`, force pushes and `.env` reads, and still block if they break. Claude Code 2.1.295+. What each one is for: [plugins/starter/WHICH-ONE-WHEN.md](./plugins/starter/WHICH-ONE-WHEN.md).

### Free hook: block `rm -rf`

A "never delete" line in CLAUDE.md is still up to the model. A hook isn't: [`hooks/block-rm-rf.py`](./hooks/block-rm-rf.py) checks every Bash command before it runs and exits 2 on `rm -rf` in any flag order (`-rf`, `-fr`, `-rfv`, `-r -f`, `-Rf`, `--recursive --force`, with `sudo` or `/bin/rm` too), which refuses the call. Plain `rm`, `rm -f` and `rm -r` still run. It blocks this one command; add a line for each other delete you want stopped.

Add it to `.claude/settings.json`:

```json
{"hooks": {"PreToolUse": [{"matcher": "Bash",
  "hooks": [{"type": "command", "command": "python3 hooks/block-rm-rf.py"}]}]}}
```

### Free downloads

| Product | Get it |
|---|---|
| The CLAUDE.md Starter | [gumroad](https://buildinquiet.gumroad.com/l/the-claudemd-starter) · [plugin](./plugins/starter) |
| The Queue Kit | [gumroad](https://buildinquiet.gumroad.com/l/the-queue-kit) · [source](./products/the-queue-kit/src) |
| The 4-Prompt System | [gumroad](https://buildinquiet.gumroad.com/l/the-4prompt-system) |
| The 56 Hooks (guide) | [gumroad](https://buildinquiet.gumroad.com/l/the-56-hooks) |

**The Proof Kit** ($39) is the paid plugin: `diff-review` checks Claude's own diff against your spec before it says done, plus fail-closed guards for shared checkouts and scheduled routines: [buildinquiet.gumroad.com/l/proof-kit](https://buildinquiet.gumroad.com/l/proof-kit). This repo is the readable starting point; you never need the paid one to use anything here.

### What this is not

- Not a course. A reference bench: here is the file, here is what it does.
- Not a "look at my system" diagram. Every file is the real version.

`@build.inquiet` is operator-anonymous. The system is the star.

---

## Why this exists

Claude Code is incredibly powerful and incredibly easy to misuse. Without guardrails, an agent will:

- Burn the wrong model on bulk-mechanical work that should have routed to a spoke (~50% cost overrun).
- Make claims about state ("the build passed", "the queue is empty", "$X spent") without re-verifying.
- Edit files outside its declared scope.
- Repeat the same failure across sessions because no telemetry survives.
- Skip pre-read requirements for skills, plans, and doctrine files.
- Drift between what's claimed and what's actually on disk.

The 47 hooks in this repo close each of those gaps at the tool-call layer — fail-open, never bricking your work, but loudly telling you when discipline is slipping.

---

## Quickstart

```bash
# 1. Clone into your Claude Code working tree
git clone https://github.com/buildinquiet-tech/building-quiet.git

# 2. Copy the hooks (or symlink) into your .claude/hooks/ dir
cp building-quiet/hooks/*.py /path/to/your/project/.claude/hooks/

# 3. Wire them into .claude/settings.json (see "Wiring" below)

# 4. Set the project dir env var (if not auto-set by Claude Code)
export CLAUDE_PROJECT_DIR=/path/to/your/project
```

All hooks default to **advisory** behavior — they emit `[ADVISORY]` messages to stderr but exit 0, never blocking. Promote individual hooks to blocking via per-hook env vars (e.g., `ORCH_ADVISOR_TIER=blocking`).

---

## Hook reference (47 production hooks)

### PreToolUse hooks (fire BEFORE Bash / Edit / Write / Agent)

| File | One-line job |
|---|---|
| `zone-guard.py` | Refuses Edit/Write on protected paths (Security / Zone A / Zone B warn). |
| `bash-zone-guard.py` | Same enforcement for `mv`/`rm`/`cp` via Bash on protected paths. |
| `cost-gate.py` | Cost-estimate reminder before paid API curl calls. |
| `prompt-sentinel.py` | Enforces structured 3+5 prompt form on MCP / subagent dispatch. |
| `pbl-pre-read-sentinel.py` | Forces declared pre-read files to be opened before scoped task content writes. |
| `pbl-clone-default-sentinel.py` | Blocks content-artifact writes that lack `clone_source:` frontmatter. |
| `skill-pre-read-sentinel.py` | Generalizes the pre-read pattern across 5+ skill enforcement scopes. |
| `schedule-state-gate.py` | Refuses scheduler POSTs unless the corresponding state file has been advanced through the state-machine. |
| `deprecated-source-guard.py` | Refuses Reads of files graded DEPRECATED in `source-registry.yml`; names the canonical replacement. |
| `storyboard-entry-sentinel.py` | Blocks new storyboard Writes unless frontmatter has clone source + reference assets. |
| `routing-advisor.py` | Hard-blocks Edit/Write that classify as `drafting` over a size threshold without persist-provenance. |
| `cfo-subscription-delta-sentinel.py` | Refuses subscription-dashboard renders unless a same-day delta-scan artifact exists. |
| `persona-cross-push-sentinel.py` | Blocks unauthorized persona-EOD pushes that would overwrite primary handoffs. |
| `metricool-post-verify-pre.py` | Refuses scheduler POSTs to media-required platforms with empty `media` array. |
| `metricool-auth-enforcer.py` | Validates Metricool auth headers before request fires. |
| `ctx-routing-guard.py` | Routes large read-only work to sandboxed context tool instead of Agent. |
| `capability-guard.py` | Advisory capability-matrix enforcement on Agent dispatches. |
| `plan-mode-guard.py` | Plan-mode safety — prevents Writes during plan-only sessions. |
| `plan-archiver.py` | Archives existing plan file before overwrite. |
| `orch-advisor.py` | Soft-advisory before Bash/Edit/Write when prompt classifies as economic work-type; tier-controlled via env. |
| `propose-grep-gate.py` | Refuses propose-style writes when a grep-able source exists for the claim. |
| `scrape-activation-router.py` | Routes scrape-class work to the proper extraction surface. |
| `scrape-routing-tag-gate.py` | Validates scrape routing tags before tool call fires. |
| `law-enforcement-manifest-gate.py` | Refuses LAW-enforcement edits without the canonical manifest reference. |

### PostToolUse hooks (fire AFTER tool result)

| File | One-line job |
|---|---|
| `board-sentinel.py` | Domain monitor — injects domain-specific review when board-tracked surfaces are touched. |
| `batch-counter.py` | Enforces N write-ops per batch cap (warns at 0.8N, blocks at N). |
| `api-verify-reminder.py` | Injects verify-API-result reminder after external-API Bash calls. |
| `echo-out-guard.py` | Routes media artifacts to designated export dir, not the working repo. |
| `transcript-enforcer.py` | Enforces session transcript logging hygiene. |
| `memory-sync.py` | Syncs auto-memory ↔ repo memory after relevant Edits/Writes. |
| `commit-nudge.py` | Suggests `git commit` at natural checkpoints (N+ staged files). |
| `stale-citation-sentinel.py` | Flags claims that cite a file whose mtime is stale relative to a freshness threshold. |
| `context-pressure.py` | Monitors token-window usage; emits a save-state nudge before compression. |
| `tool-routing-advisor.py` | Logs spoke-used vs spoke-prescribed; tracks routing-doctrine adherence. |
| `sentinel-hall-monitor.py` | Monitors override patterns across all sentinels; flags repeat-override loops. |
| `config-journal-logger.py` | Logs all settings.json / hook config changes to a journal. |
| `validate-content.py` | Brand-voice + banned-word + FTC-compliance check on outbound content. |

### Stop hooks (fire at turn end)

| File | One-line job |
|---|---|
| `closing-integrity-sentinel.py` | Re-derives numeric/state claims in the final closing block from live probes; writes defects to a per-day sentinel file. |
| `claim-provenance-sentinel.py` | Detects operational state claims in prose without co-located source citation. |
| `schedule-queue-sync-sentinel.py` | Refuses turn end if scheduling activity occurred but queue-status was not updated. |
| `render-queue-sentinel.py` | Refuses turn end if render activity occurred but render-queue was not updated. |
| `subagent-dispatch-sentinel.py` | Refuses turn end if a state-changing subagent was invoked but no dispatch file was Written. |
| `feedback-memo-binding-sentinel.py` | Refuses turn end if a hard-tier feedback memo was Written without a paired enforcement-hook Write. |
| `bulk-burn-tracker.py` | Stop-hook telemetry — classifies prompt + logs economic-burn flags for routing-advisor calibration. |
| `time-estimate-sentinel.py` | Refuses turn end if a single-number time quote appeared without a bounded range + rationale. |
| `capitulation-sentinel.py` | Blocks "you're right" capitulation without audit evidence — enforces sparring-over-agreement. |

### SessionStart hooks (fire on session open)

| File | One-line job |
|---|---|
| `session-start.py` | Date stamp + flagged reminders + carryover items + intake scan. The whole-day briefing. |

---

## Adapt for your project

Three places to customize:

### 1. Project root

Most hooks resolve files relative to `$CLAUDE_PROJECT_DIR` (auto-set by Claude Code) or `os.getcwd()` as fallback. Both should already work without config.

### 2. Brand placeholders

Three hooks ship with placeholder brand handles you'll want to replace with your own:

- `validate-content.py` — line refs to `@yourbrand1`
- `prompt-sentinel.py` — `BRAND_RE` regex at top of file
- `pbl-pre-read-sentinel.py` — `BRAND_VOICE_MAP` dict + brand routing dict

`grep -lE '@?yourbrand[123]' hooks/*.py` finds every occurrence. Replace with your own brand handles.

### 3. Working-dir conventions

Several hooks write state to `echo/state/`, `echo/sentinel/`, `~/.echo/state/` paths. These are working-dir conventions, not brand identity. You can either:

- Adopt the convention (create those dirs in your project)
- Search-and-replace `echo/` with your own working-dir name (e.g., `state/`, `audit/`)

### 4. Settings wiring

Each hook attaches to a Claude Code hook surface (PreToolUse / PostToolUse / Stop / SessionStart). Sample `.claude/settings.json` snippet:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash|Edit|Write",
        "hooks": [
          {"type": "command", "command": "python3 .claude/hooks/orch-advisor.py"},
          {"type": "command", "command": "python3 .claude/hooks/zone-guard.py"},
          {"type": "command", "command": "python3 .claude/hooks/cost-gate.py"}
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Bash|Edit|Write",
        "hooks": [
          {"type": "command", "command": "python3 .claude/hooks/batch-counter.py"},
          {"type": "command", "command": "python3 .claude/hooks/api-verify-reminder.py"}
        ]
      }
    ],
    "Stop": [
      {
        "matcher": "",
        "hooks": [
          {"type": "command", "command": "python3 .claude/hooks/closing-integrity-sentinel.py"},
          {"type": "command", "command": "python3 .claude/hooks/claim-provenance-sentinel.py"}
        ]
      }
    ]
  }
}
```

See Claude Code's [hooks documentation](https://docs.claude.com/en/docs/claude-code/hooks) for the full wiring schema.

### 5. Tier control

Hooks default to **advisory** (stderr message, exit 0, never blocks). Promote individual hooks to **blocking** via per-hook env vars:

```bash
export ORCH_ADVISOR_TIER=blocking
export CLAIM_PROVENANCE_TIER=blocking
```

When blocking is enabled, triggering the hook returns exit code 2 (Claude Code's "block tool call" signal). Always run a soak window (7-14 days) in advisory mode before flipping to blocking.

---

## Tests

The `tests/` directory has 13 test files for the more complex hooks. From the repo root:

```bash
python3 -m pytest -q tests
```

Tests cover the gate logic (block vs pass), bypass paths, fail-open behavior, and fixture-based regression checks.

---

## Common patterns

If you're reading hook source as a learning exercise, here are the patterns that appear most:

- **Read stdin JSON payload** → parse → decide → exit 0 (proceed) or exit 2 (block).
- **Fail-open on any exception** — `try: main() except: sys.exit(0)`. Governance hooks must never brick a tool call on a bug.
- **Tier control** — `os.environ.get("HOOK_TIER", DEFAULT_TIER)`. Ships advisory; operator promotes to blocking after soak.
- **Bypass via env** — `os.environ.get("SENTINEL_OVERRIDE", "").strip() == "<reason>"` mutes the fire. Bypasses log to a separate file for weekly audit.
- **Provenance check** — before flagging a claim, look for a source citation within a ±N-char window in the same payload.
- **Cross-hook coordination** — `routing-advisor.py` (hard-block, narrow paths) and `orch-advisor.py` (soft-advise, broad surface) coordinate via a "would-block" check so neither double-advises.

---

## License

MIT — see [LICENSE](./LICENSE).

Adapt freely. Replace what doesn't fit. The discipline pattern travels even when the specific rules don't.
