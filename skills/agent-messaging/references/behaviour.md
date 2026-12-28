# Behaviour, limits and troubleshooting

Observed on macOS with Claude Code 2.1.358 and Codex 0.180.0. Not everything here is documented by Anthropic or OpenAI, so check again after updates.

**Needs:** macOS with the Claude and Codex desktop apps, the `claude` and `codex` commands on the PATH, and `/usr/bin/python3` (part of Apple's Command Line Tools).

## Messages to Codex

| State of the thread | What happens |
|---|---|
| Open and idle | It starts, usually within seconds |
| Working, or waiting for the user's approval | The message waits for the turn to end. Waiting messages run in order, one turn each. |
| Its last turn failed | Waiting messages still run |
| The user stopped its last turn | Waiting messages are kept, and run after a later turn completes |
| Not loaded, such as after an app restart | The message is saved, and runs once the thread is open again |
| Archived | The message is rejected |

To reopen a thread, run `open -g "codex://threads/<thread ID>"`.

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
- Codex keeps up to 100 waiting messages per thread, and Claude up to 50.
- Claude drops identical messages sent shortly after each other.
- Sending to Claude starts a short-lived Claude session that delivers the message. It uses a little of the user's Claude allowance.
- Both conversations have to belong to the same project: the same folder, or worktrees of the same git repository.

## How permissions are read

The script reads the opener's current settings from the local conversation history of Claude or Codex. That format isn't documented. If it can't be read or holds settings that the script doesn't know, the new conversation gets the safest settings and asks the user. Custom rules and extra folders aren't carried over.

## Codex threads in git worktrees

The Codex app shows a thread under its project only if the thread was opened in the project folder. So when you run `open codex` from inside a worktree, the script opens the thread in the project folder, gives it write access to the worktree if it may edit files, and tells it to work there. The sandbox doesn't stop it from changing the project folder as well.

## How the hook works

The hook (`.codex/hooks/agent_messaging.py`) runs after tool calls in this project's Codex threads. If `.codex/agent-messaging/<thread ID>.md` holds a change that Codex hasn't confirmed, it alerts that thread, at most every 10 seconds. The alert is fixed text and never includes the change itself.

- It can't wake an idle thread. A script that makes several calls may finish them first.
- It reaches only threads that were opened in the folder where it was set up. In threads opened in a subfolder or a worktree it does nothing.
- Confirming means that Codex has read the change, not that it has followed it.
- A change that arrives after a turn's last tool call shows up in the thread's next turn. The file says when it was sent.
- If the hook changes, for example after an update of this skill, run `setup` again. The user then has to trust it again.

## Troubleshooting

| Problem | What to do |
|---|---|
| "isn't running, or was opened in the app and hasn't had a message yet" | Open that conversation in the Claude app. The user can write anything in it. |
| "More than one Claude session is called..." | Rename one of them in the Claude app |
| "Can't confirm that ... got exactly this message once" | It may have arrived. Look at the receiving session before sending again. |
| "belongs to another project" | The ID is wrong, or one of you works in another folder |
| "Can't tell whether Claude or Codex is running this" | Run it from a Claude session or a Codex thread, not from a plain terminal |
| Codex doesn't react to `change` | Run `messaging.py check`. If the thread was open before the user trusted the hook, Codex needs a restart. |
| A new conversation stops at an approval prompt | It has the opener's permissions. The user answers the prompt, or changes the mode of the conversation that opens new ones. |
