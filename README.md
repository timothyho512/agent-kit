# agent-kit

My personal setup for the Codex CLI: global instructions plus the skills I use.

## What this is

- `AGENTS.md` holds my global agent instructions.
  The installer copies it to `$CODEX_HOME/AGENTS.md` (default `~/.codex/AGENTS.md`).
- `skills/html-artifact` is my own skill for building HTML pages, reports, and visual explainers.
- `skills/code-walkthrough` is my own skill for reading agent-written code before a PR, from a small diff to weeks of commits.
  The agent writes a JSON plan; `scripts/walkthrough.mjs` checks that every changed line is covered, renders the map page, and tracks progress, so a walk can stop and resume.
  Then the agent walks through each step in the terminal: it points out the key lines and decisions, and explains any line the user asks about.
  It can also map an existing codebase or area for a newcomer: flows, the places worth reading, conventions, and gotchas, pinned to one commit.
- `skills/session-lessons` is my own skill for turning the questions and unfamiliar topics from an agent session into an HTML learning page.
  It reads the current session, or a saved Claude Code or Codex transcript through `scripts/digest.py`, and teaches two to five topics from scratch with step-by-step diagrams and check-yourself questions.
- `skills/vendor/mattpocock` holds skills vendored from Matt Pocock's repository, unchanged.
- `skills/vendor/pstack` holds pstack's skills, vendored unchanged from the Claude Code and Codex port. They install as `pstack-<name>`.
- `skills/local` holds my changed copies of vendored skills; `skills/local/README.md` says what changed and why.
- `rules/agent-kit.rules` is a Codex command rules file.
  The installer copies it to `$CODEX_HOME/rules/agent-kit.rules`.
  Codex then asks before git commands that commit, push, merge, rewrite, or discard work, and before any `glab` command, and never runs `gh`, whatever a skill or prompt says.
  Rules match how a command starts, so `git -C <dir> commit` is not caught.
  Codex only reads rules from `$CODEX_HOME/rules`, not from a project folder.
- `skills.txt` lists the skills to install.
  The installer copies each listed skill to `~/.agents/skills/<name>`, taking `skills/local` first, then `skills/`, then `skills/vendor/mattpocock`.
  A `pstack-<name>` entry comes from `skills/vendor/pstack/<name>`, and the installed copy's `name:` line is changed to match.
  It removes a skill it installed earlier once that skill is taken off the list, and leaves every other skill alone.

## Install on Windows

```powershell
git clone https://github.com/timothyho512/agent-kit.git $HOME\agent-kit
powershell -ExecutionPolicy Bypass -File $HOME\agent-kit\install.ps1
```

Company policy may restrict script execution.
The `-ExecutionPolicy Bypass` flag applies only to that one run and does not change any machine or user setting.
If an existing `AGENTS.md` differs from this one, the installer backs it up to `AGENTS.md.bak-<yyyyMMdd-HHmmss>` first.

On macOS or Linux, run `./install.sh` from the repository instead.

## Update

```powershell
git -C $HOME\agent-kit pull
powershell -ExecutionPolicy Bypass -File $HOME\agent-kit\install.ps1
```

Rerunning is safe.

## Optional: screenshot checker

The html-artifact skill can screenshot its pages to check them, using the `playwright-core` npm package.
Install it once; the installer keeps it across updates:

```powershell
npm install --prefix "$HOME\.agents\skills\html-artifact\scripts"
```

The package may need approval before you can install it.
Without it the skill still works, but it cannot see the pages it builds.

## Agent notes folder

Skills that write notes (`CONTEXT.md`, ADRs, research, prototypes, teach lessons) write them to `~/agent-notes/<repo>/`, never inside a repo, so they cannot be committed by accident.
`AGENTS.md` tells Codex this, and the installer creates the folder.
Codex's sandbox only lets it write inside the current project, so allow the notes folder once in `~\.codex\config.toml` (the installer prints the exact line for your machine):

```toml
[sandbox_workspace_write]
writable_roots = ["C:\\Users\\<you>\\agent-notes"]
```

## pstack

pstack is a set of engineering workflows: go deep before writing code, write less of it, and verify it.
Start it with `$pstack-poteto-mode`, or say "poteto mode" in plain words.
poteto-mode picks the right playbook, principles, and pstack skills for the task.
You can also call one skill directly, for example `$pstack-how`, `$pstack-why`, `$pstack-architect`, or `$pstack-interrogate`.
Unlike the Claude Code plugin, this kit has no startup hook that sends every task to poteto-mode.
Codex can still pick a single pstack skill on its own when its description matches the task, as it does with any installed skill.

Skills such as `pstack-how`, `pstack-architect`, and `pstack-interrogate` run several subagents at once.
If Codex says subagents are off, add this to `~\.codex\config.toml`:

```toml
[features]
multi_agent = true
```

The model each pstack role uses is set at the end of `AGENTS.md`.
To see which models your Codex account has, run `codex debug models`.

## Using it in Codex

- Run `/skills` to list the installed skills.
- Invoke a skill by name, for example `$html-artifact`, `$teach`, or `$grilling`.
  `$teach` is Matt Pocock's; `$pstack-teach` is pstack's, which runs `pstack-how` and `pstack-why` together.

## Vendored skills

The skills I use from https://github.com/mattpocock/skills, pinned at commit `c55ee46073ed923f86ce59a5eb3b6d895095d1b7`.
They are MIT licensed and kept byte-identical to upstream.
The five I changed are also kept here unchanged, so `skills/local` can be diffed against them.
See `skills/vendor/mattpocock/SOURCE.md` and `skills/vendor/mattpocock/LICENSE`.

pstack's skills come from https://github.com/michael-denyer/pstack-claude, a port of Lauren Tan's pstack, pinned at the commit in `skills/vendor/pstack/SOURCE.md`.
They are MIT licensed and kept byte-identical to upstream.
The SOURCE file lists the few skills left out and why.
