# Agent Skills

Shared agent skills installable from GitHub with [`npx skills`](https://skills.sh/docs/cli).

## Skills

- [`multipart-game-asset`](skills/multipart-game-asset/SKILL.md) plans and validates editable game assets, including customizable characters, clothing swaps, mechanisms and modular kits. Choose methods per part, review the foundation and fit, and follow the Tripo H3.5/P2.0 recipe for applicable generated parts.
- [`agent-messaging`](skills/agent-messaging/SKILL.md): connect open Claude Code and Codex conversations in the same project on a Mac, so that they can message and steer each other, open new conversations for parallel work, and show Codex's pictures and files in Claude's chat, while the user watches.
- `gh-workflow-loop`: run a unified GitHub workflow from either starting point: implement an issue through a ready PR, or handle an existing PR's review feedback with pre-push rechecks and heartbeat monitoring.
- `codebase-review`: perform a thorough whole-codebase review, consult relevant official framework documentation first, write findings under `reviews/`, and open GitHub issues for each actionable finding.
- `cognitive-simplicity-review`: review a repository or subsystem for accidental cognitive complexity, maintain a scored evidence-led live report, and offer implementation and fresh re-review as separate opt-in phases.
- `incremental-development`: deliver software changes as small, focused, review-gated, and bisectable commits with explicit approval before each commit.
- `pair-with-claude`: collaborate with Claude in the shared project environment, run bounded evaluation loops over concrete candidates with task-adaptive model and effort selection, or delegate work to supervised scratch/worktree workers.
- `pair-with-codex`: collaborate with Codex in the shared project environment, run bounded evaluation loops over concrete candidates with task-adaptive model and effort selection, or delegate work to supervised scratch/worktree workers.
- `collaborate-across-projects`: broker a resumable, evidence-led conversation between agents rooted in separate projects, require explicit agreement on the shared boundary, and deliver or implement the jointly verified result.
- `design-interview`: exhaustively question a plan until its decisions and dependencies are resolved and the user confirms a shared understanding, maintaining decision records and a domain glossary as agreements emerge.

The former `gh-issue-pr-loop` and `gh-pr-loop` skills were consolidated into `gh-workflow-loop`. Use `gh-workflow-loop` for both issue-to-PR implementation and existing-PR review workflows.

## Install

List the skills available in this repository:

```sh
npx skills add monojack/skills --list
```

Install interactively and choose the skills and agents to configure:

```sh
npx skills add monojack/skills
```

Install one skill globally and choose the agents to configure:

```sh
npx skills add monojack/skills \
  --skill gh-workflow-loop \
  --global
```

Install every skill globally and choose the agents to configure:

```sh
npx skills add monojack/skills \
  --skill '*' \
  --global
```

## Local Development

Use the local checkout as the source while developing a skill:

```sh
npx skills add . --list
npx skills add . --skill gh-workflow-loop
```

For a private repository, authenticate first with `gh auth login` or set `GH_TOKEN` / `GITHUB_TOKEN` on the target machine.
