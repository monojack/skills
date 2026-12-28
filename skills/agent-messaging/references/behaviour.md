# Behaviour, limits and troubleshooting

Observed on macOS with Claude Code 2.1.358 and Codex 0.180.0. Not everything here is documented by Anthropic or OpenAI, so check again after updates.

**Needs:** macOS with the Claude desktop app and the Codex CLI, the `claude` and `codex` commands on the PATH, and `/usr/bin/python3` (part of Apple's Command Line Tools).

## Messages to Codex

| State of the thread | What happens |
|---|---|
| Open in the Codex CLI and idle | It starts working on the message straight away |
| Open in the Codex CLI and working | It's steered: it reads the message after its current step. A running command isn't interrupted. |
| Shortening its own history, or in a review | It can't be steered, so the message is queued until the turn ends |
| Waiting for the user's approval | It reads the message once the user has answered |
| Open in the Codex app | The message is queued until the turn ends. The user can press **Steer** on it. The app's setting for follow-up messages doesn't change this. It only applies to what the user types. |
| Not open anywhere | The message is queued, and runs once someone opens the thread, for example with `codex resume <thread ID>` |
| Archived | The message is rejected |

A thread can be open in the CLI or in the Codex app, but not in both. The app lists threads that are open in the CLI and shows what they've done so far, but it doesn't follow them live, and the user can't write in them there.

## Messages to Claude

| State of the session | What happens |
|---|---|
| Open and idle | It starts a new turn straight away |
| Working | Claude reads the message between its steps |
| Just opened in the app, without a message yet | Other agents can't see it. It starts when the user or another Claude session in the app messages it. |
| Closed or stopped, such as after an app restart | Sending fails, and nothing is saved for later. The user writes one message in it to start it again. |
| Its settings hold messages from other sessions, such as in Bypass permissions mode | The message waits for approval, but the app can't show that question. By default, the message is dropped after a few minutes. |

## Limits

- Messages are text only.
- Codex keeps up to 100 queued messages per thread, and Claude up to 50.
- Claude drops identical messages sent shortly after each other.
- Sending to Claude starts a short-lived Claude session that delivers the message. It uses a little of the user's Claude allowance.
- Both conversations have to belong to the same project: the same folder, or worktrees of the same git repository.

## How permissions are read

The script reads the opener's current settings from the local conversation history of Claude or Codex. That format isn't documented. If it can't be read or holds settings that the script doesn't know, the new conversation gets the safest settings and asks the user. Custom rules and extra folders aren't carried over.

## Codex threads in git worktrees

The Codex app lists a thread under its project only if the thread was opened in the project folder. So when you run `open codex` from inside a worktree, the script opens the thread in the project folder, gives it write access to the worktree if it may edit files, and tells it to work there. The sandbox doesn't stop it from changing the project folder as well.

## The shared server

The Codex CLI runs its threads on one background server per user (`codex app-server daemon`). The script starts it if needed, and talks to it through a socket file that only this user can open. Nothing goes over the network.

- OpenAI calls the server's interface experimental, so an update of Codex can break the script.
- The server updates itself in the background and then restarts, which can interrupt running work. Threads aren't lost: open them again with `codex resume`. To turn this off, set `"updater": {"autoUpdateEnabled": false}` in `~/.codex/app-server-daemon/settings.json`. That's the user's decision.
- It is separate from Codex's Remote Control, which this skill doesn't use.

## How `watch` finds files

It looks for pictures, sounds, videos, 3D models and PDFs that are new since a given time:

- pictures that the thread generated or looked at, from its local history. That format isn't documented. Pictures in temporary folders are left out, because they are usually only checks.
- files in the project folder, and in the folder you run it from. It skips hidden folders and, in a git project, everything that git ignores.

So it can also list files that someone else changed at the same time.

## Troubleshooting

| Problem | What to do |
|---|---|
| "isn't running, or was opened in the app and hasn't had a message yet" | Open that conversation in the Claude app. The user can write anything in it. |
| "More than one Claude session is called..." | Rename one of them in the Claude app |
| "Can't confirm that ... got exactly this message once" | It may have arrived. Look at the receiving session before sending again. |
| "belongs to another project" | The ID is wrong, or one of you works in another folder |
| "Codex's shared server didn't start" | Run `codex app-server daemon version` to see its state. Tell the user before you restart it, because that can interrupt other threads. |
| The Codex CLI asks whether to trust a folder or a hook when it opens | Only the user can decide that |
| "Can't tell whether Claude or Codex is running this" | Run it from a Claude session or a Codex thread, not from a plain terminal |
| A new conversation stops at an approval prompt | It has the opener's permissions. The user answers the prompt, or changes the mode of the conversation that opens new ones. |
