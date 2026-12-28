"""Run from the repo root with uv run --with pytest pytest -q tests/test_agent_messaging.py.

Stand-ins replace the claude, codex and open commands, so no real app or account is used.
"""

import fcntl
import json
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

pytestmark = pytest.mark.skipif(
    sys.platform != "darwin", reason="the skill supports macOS only"
)

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "agent-messaging" / "scripts"
THREAD = "00000000-0000-4000-8000-000000000001"
SESSION = "00000000-0000-4000-8000-000000000002"
OTHER_SESSION = "00000000-0000-4000-8000-000000000003"
BODY = '    it\'s "quoted" $HOME `date` $(whoami) \\n & <b>\nline two'
SAFEST = ("read-only", "user", "on-request")
HOOK = ".codex/hooks/agent_messaging.py"

STAND_IN = r"""#!/usr/bin/python3
import json, os, sys
from pathlib import Path

name, args = Path(sys.argv[0]).name, sys.argv[1:]
state = Path(os.environ["STAND_IN_STATE"])
config = json.loads((state / "config.json").read_text())
if sys.stdin.isatty():
    stdin = ""
elif args[:1] == ["app-server"]:
    stdin = "".join(sys.stdin.readline() for _ in range(3))
else:
    stdin = sys.stdin.read()
with open(state / "calls", "a") as calls:
    leaked = [k for k in os.environ if k.startswith(("CLAUDE", "CODEX"))]
    calls.write(json.dumps({"name": name, "args": args, "stdin": stdin, "tty": sys.stdout.isatty(),
                            "leaked": leaked}) + "\n")


def say(event):
    print(json.dumps(event), flush=True)


def app_server():
    if config.get("silent"):
        return
    request = json.loads(stdin.splitlines()[2])
    if request["method"] == "thread/read":
        thread = {"cwd": config.get("thread_folder", config["project"])}
        say({"id": 2, "error": {}} if config.get("unknown_thread") else {"id": 2, "result": {"thread": thread}})
    else:
        hook = {"sourcePath": config["project"] + "/.codex/hooks.json", "enabled": config.get("enabled", True),
                "command": "/.codex/hooks/agent_messaging.py", "trustStatus": config.get("trust", "untrusted")}
        say({"id": 2, "result": {"data": [{"hooks": [hook]}]}})


def new_thread():
    say({"type": "thread.started", "thread_id": config["new_thread"]})
    say({"type": "item.completed", "item": {"type": "agent_message", "text": config.get("answer", "ready")}})
    say({"type": config.get("turn_end", "turn.completed")})


def relay():
    text = stdin.split("<message>\n")[1].split("</message>")[0].strip() + config.get("altered", "")
    for number in range(config.get("sends", 1)):
        call = {"type": "tool_use", "id": str(number), "name": "SendMessage",
                "input": {"to": config.get("sent_to", "Main"), "message": text}}
        result = {"success": config.get("accepted", True), "msg_id": config.get("delivery_id", "D-1")}
        say({"type": "assistant", "message": {"content": [call]}})
        say({"type": "user", "message": {"content": [
            {"type": "tool_result", "tool_use_id": str(number), "content": json.dumps(result)}]}})


if name == "open":
    sys.exit(config.get("open_exit", 0))
elif name == "codex" and args[0] == "queue":
    sys.exit(config.get("queue_exit", 0))
elif name == "codex" and args[0] == "app-server":
    app_server()
elif name == "codex":
    new_thread()
    sys.exit(config.get("exec_exit", 0))
elif args[0] == "agents":
    print(json.dumps(config.get("sessions", [])))
elif args[0] == "--desktop":
    sys.exit(config.get("desktop_exit", 0))
elif "stream-json" in args:
    relay()
    sys.exit(config.get("relay_exit", 0))
else:
    say({"session_id": config.get("session_id") or args[args.index("--session-id") + 1],
         "is_error": config.get("failed", False), "result": config.get("answer", "ready")})
"""


class Workspace:
    """A project folder, a home folder and stand-ins for the apps' commands."""

    def __init__(self, root):
        self.root = root.resolve()
        self.project = self.folder('it\'s a "test" project')
        self.home = self.folder("home")
        self.state = self.folder("state")
        self.commands = self.folder("commands")
        for name in ("claude", "codex", "open"):
            (self.commands / name).write_text(STAND_IN)
            (self.commands / name).chmod(0o755)
        self.configure()

    def folder(self, name):
        path = self.root / name
        path.mkdir(parents=True)
        return path

    def configure(self, **config):
        """Set how the stand-ins behave, and forget earlier calls."""
        config = {"project": str(self.project), "new_thread": THREAD, **config}
        (self.state / "config.json").write_text(json.dumps(config))
        (self.state / "calls").write_text("")

    def run(self, agent, *args, body=BODY, folder=None, session=SESSION, env=None):
        own_ids = {
            "claude": {"CLAUDE_CODE_SESSION_ID": session},
            "codex": {"CODEX_THREAD_ID": THREAD},
            None: {},
            "both": {"CLAUDE_CODE_SESSION_ID": session, "CODEX_THREAD_ID": THREAD},
        }
        env = {
            "PATH": f"{self.commands}:/usr/bin:/bin",
            "HOME": str(self.home),
            "STAND_IN_STATE": str(self.state),
            "PYTHONDONTWRITEBYTECODE": "1",
            **own_ids[agent],
            **(env or {}),
        }
        return subprocess.run(
            ["/usr/bin/python3", SCRIPTS / "messaging.py", *args],
            input=body,
            env=env,
            check=False,
            capture_output=True,
            text=True,
            timeout=60,
            cwd=folder or self.project,
        )

    @property
    def calls(self):
        return [
            json.loads(line) for line in (self.state / "calls").read_text().splitlines()
        ]

    @property
    def queued(self):
        return [call["args"][4] for call in self.calls if call["args"][:1] == ["queue"]]

    @property
    def relays(self):
        return [call["stdin"] for call in self.calls if "stream-json" in call["args"]]

    @property
    def new_sessions(self):
        return [call["args"] for call in self.calls if "--session-id" in call["args"]]

    @property
    def new_threads(self):
        return [call["args"] for call in self.calls if call["args"][:1] == ["exec"]]

    def session(self, **fields):
        return {
            "sessionId": SESSION,
            "name": "Main",
            "kind": "interactive",
            "pid": 1,
            "cwd": str(self.project),
            **fields,
        }

    def thread_permissions(self):
        args = self.new_threads[0]
        policy = next(
            arg.split('"')[1] for arg in args if arg.startswith("approval_policy=")
        )
        return (
            args[args.index("--sandbox") + 1],
            args[args.index("--approvals-reviewer") + 1],
            policy,
        )

    def session_mode(self):
        args = self.new_sessions[0]
        return args[args.index("--permission-mode") + 1]

    def claude_history(self, *entries):
        path = self.home / ".claude/projects/p" / f"{SESSION}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(json.dumps(entry) for entry in entries))

    def codex_history(self, *turns):
        path = self.home / ".codex/sessions/2026/01/02" / f"rollout-x-{THREAD}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "\n".join(
                json.dumps({"type": "turn_context", "payload": turn}) for turn in turns
            )
        )
        return path

    # The hook

    @property
    def change_file(self):
        return self.project / f".codex/agent-messaging/{THREAD}.md"

    @property
    def state_file(self):
        return self.change_file.with_suffix(".json")

    @property
    def receipt(self):
        return self.change_file.read_text().strip()[-16:]

    def hook_command(self):
        settings = json.loads((self.project / ".codex/hooks.json").read_text())
        return settings["hooks"]["PostToolUse"][-1]["hooks"][0]["command"]

    @staticmethod
    def tool_call(command="ls", thread=THREAD, **fields):
        return json.dumps(
            {
                "session_id": thread,
                "tool_name": "Bash",
                "tool_input": {"command": command},
                **fields,
            }
        )

    def hook(self, command="ls", thread=THREAD, folder=None, **fields):
        return subprocess.run(
            ["/bin/zsh", "-c", self.hook_command()],
            input=self.tool_call(command, thread, **fields),
            check=False,
            capture_output=True,
            text=True,
            timeout=30,
            cwd=folder or self.project,
        )

    def confirm(self, receipt=None):
        return self.hook(f"echo 'change received {receipt or self.receipt}'")


@pytest.fixture
def work(tmp_path):
    return Workspace(tmp_path)


@pytest.fixture
def ready(work):
    """A project with the hook set up and trusted."""
    work.configure(trust="trusted")
    assert work.run("claude", "setup").returncode == 0
    return work


def codex_turn(sandbox, reviewer, policy, **details):
    return {
        "sandbox_policy": {"type": sandbox, **details},
        "approvals_reviewer": reviewer,
        "approval_policy": policy,
    }


def user_message(mode, **fields):
    return {"type": "user", "permissionMode": mode, **fields}


# Sending


def test_claude_to_codex(work):
    result = work.run("claude", "send", "codex", THREAD)
    assert result.returncode == 0, result.stderr
    assert work.queued == [
        f"Message from Claude session {SESSION}, sent with the agent-messaging skill\n\n{BODY}\n"
    ]
    assert not list(work.project.iterdir())
    assert not any(call["leaked"] for call in work.calls)


def test_codex_to_claude(work):
    work.configure(sessions=[work.session()])
    result = work.run("codex", "send", "claude", SESSION)
    assert result.returncode == 0, result.stderr
    assert (
        f"Message from Codex thread {THREAD}, sent with the agent-messaging skill\n\n{BODY}"
        in work.relays[0]
    )


@pytest.mark.parametrize("agent", [None, "both"])
def test_unclear_sender_sends_nothing(work, agent):
    assert work.run(agent, "send", "codex", THREAD).returncode != 0
    assert not work.queued


@pytest.mark.parametrize("body", ["", " \n "])
def test_empty_text_is_refused(work, body):
    assert work.run("claude", "send", "codex", THREAD, body=body).returncode != 0
    assert not work.queued


def test_codex_refusal_is_reported(work):
    work.configure(queue_exit=1)
    assert work.run("claude", "send", "codex", THREAD).returncode != 0


@pytest.mark.parametrize(
    "config", [{"thread_folder": "/tmp"}, {"unknown_thread": True}, {"silent": True}]
)
def test_unverified_thread_gets_nothing(work, config):
    work.configure(**config)
    assert work.run("claude", "send", "codex", THREAD).returncode != 0
    assert not work.queued


@pytest.mark.parametrize(
    "changes",
    [
        None,
        {"pid": None},
        {"cwd": "/tmp"},
        {"cwd": None},
        {"name": None},
        {"kind": "other"},
    ],
)
def test_unverified_session_gets_nothing(work, changes):
    work.configure(sessions=[] if changes is None else [work.session(**changes)])
    assert work.run("codex", "send", "claude", SESSION).returncode != 0
    assert not work.relays


def test_shared_session_name_is_refused(work):
    work.configure(sessions=[work.session(), work.session(sessionId=OTHER_SESSION)])
    assert work.run("codex", "send", "claude", SESSION).returncode != 0
    assert not work.relays


@pytest.mark.parametrize(
    "config",
    [
        {"accepted": False},
        {"altered": "!"},
        {"sends": 2},
        {"sends": 0},
        {"sent_to": "Someone else"},
        {"sent_to": "Main 2"},
        {"delivery_id": None},
    ],
)
def test_unconfirmed_delivery_is_reported(work, config):
    work.configure(sessions=[work.session()], **config)
    result = work.run("codex", "send", "claude", SESSION)
    assert result.returncode != 0
    assert "Can't confirm" in result.stderr


def test_background_session_and_short_code_are_fine(work):
    work.configure(
        sessions=[work.session(kind="background")],
        sent_to="Main [abc123]",
        relay_exit=1,
    )
    assert work.run("codex", "send", "claude", SESSION).returncode == 0


# Projects and git worktrees


def git(folder, *args):
    identity = ("-c", "user.name=Test", "-c", "user.email=test@example.com")
    subprocess.run(
        ["git", "-C", folder, *identity, *args], check=True, capture_output=True
    )


@pytest.fixture
def worktree(work):
    git(work.project, "init", "-q")
    git(work.project, "commit", "-q", "--allow-empty", "-m", "first")
    git(work.project, "worktree", "add", "-q", work.root / "worktree")
    return work.root / "worktree"


def test_worktrees_are_one_project(work, worktree):
    work.configure(
        thread_folder=str(worktree), sessions=[work.session(cwd=str(worktree))]
    )
    assert work.run("claude", "send", "codex", THREAD).returncode == 0
    assert work.run("codex", "send", "claude", SESSION).returncode == 0
    work.configure()
    assert work.run("claude", "send", "codex", THREAD, folder=worktree).returncode == 0


@pytest.mark.parametrize("options", [["--can-edit"], []])
def test_codex_thread_for_a_worktree_stays_in_the_project(work, worktree, options):
    result = work.run(
        "claude", "open", "codex", "--name", "Task", *options, folder=worktree
    )
    assert result.returncode == 0, result.stderr
    args = work.new_threads[0]
    assert args[args.index("-C") + 1] == str(work.project)
    assert args.count("--add-dir") == len(options)
    if options:
        assert args[args.index("--add-dir") + 1] == str(worktree)
    assert f"Work in the git worktree {worktree}," in work.queued[0]
    assert BODY in work.queued[0]


def test_worktree_without_a_project_folder_is_used_directly(work):
    bare, worktree = work.folder("bare"), work.root / "worktree"
    git(bare, "init", "-q", "--bare")
    git(bare, "worktree", "add", "-q", "--orphan", worktree)
    assert (
        work.run(
            "claude", "open", "codex", "--name", "Task", folder=worktree
        ).returncode
        == 0
    )
    args = work.new_threads[0]
    assert args[args.index("-C") + 1] == str(worktree)
    assert "git worktree" not in work.queued[0]


def test_other_folders_are_other_projects(work, worktree):
    other = work.folder("other")
    git(other, "init", "-q")
    subfolder = work.folder(f"{work.project.name}/sub")
    for folder in (other, subfolder, work.project / ".git"):
        work.configure(thread_folder=str(folder))
        assert work.run("claude", "send", "codex", THREAD).returncode != 0


def test_projects_inside_one_home_repository_stay_apart(work):
    git(work.home, "init", "-q")
    first, second = work.folder("home/first"), work.folder("home/second")
    work.configure(thread_folder=str(second))
    assert work.run("claude", "send", "codex", THREAD, folder=first).returncode != 0


def test_inherited_git_settings_are_ignored(work, worktree):
    plain, other = work.folder("plain"), work.folder("elsewhere")
    work.configure(thread_folder=str(plain))
    env = {"GIT_DIR": str(work.project / ".git"), "GIT_WORK_TREE": str(other)}
    assert (
        work.run("claude", "send", "codex", THREAD, folder=other, env=env).returncode
        != 0
    )


# Opening Codex threads


def test_open_codex(work):
    result = work.run("claude", "open", "codex", "--name", "Task")
    assert result.returncode == 0, result.stderr
    assert THREAD in result.stdout
    assert [(call["name"], call["args"][0]) for call in work.calls] == [
        ("codex", "exec"),
        ("open", "-g"),
        ("codex", "queue"),
    ]
    assert BODY in work.queued[0]
    assert "worktree" not in work.queued[0]
    assert "--add-dir" not in work.new_threads[0]
    assert "quoted" not in str(work.new_threads)
    assert not list(work.project.iterdir())


@pytest.mark.parametrize(
    "config",
    [{"turn_end": "turn.failed"}, {"exec_exit": 1}, {"answer": "no"}, {"open_exit": 1}],
)
def test_failed_thread_gets_no_work(work, config):
    work.configure(**config)
    result = work.run("claude", "open", "codex", "--name", "Task")
    assert result.returncode != 0
    assert THREAD in result.stderr
    assert not work.queued


FULL = ("workspace-write", "auto_review", "on-request")
STRICT = ("read-only", "user", "untrusted")


@pytest.mark.parametrize(
    ("turns", "options", "expected"),
    [
        ([STRICT, FULL], [], FULL),
        ([FULL, STRICT], [], STRICT),
        (
            [("danger-full-access", "user", "never")],
            [],
            ("danger-full-access", "user", "never"),
        ),
        ([FULL], ["--read-only"], ("read-only", "auto_review", "on-request")),
        ([("new-kind", "auto_review", "never")], [], SAFEST),
        ([("workspace-write", "new-reviewer", "never")], [], SAFEST),
        ([("workspace-write", "auto_review", {"granular": {}})], [], SAFEST),
        ([("workspace-write", "auto_review", None)], [], SAFEST),
    ],
)
def test_codex_passes_on_its_permissions(work, turns, options, expected):
    work.codex_history(*(codex_turn(*turn) for turn in turns))
    assert (
        work.run("codex", "open", "codex", "--name", "Task", *options).returncode == 0
    )
    assert work.thread_permissions() == expected


def test_sandbox_restrictions_are_passed_on(work):
    work.codex_history(
        codex_turn(
            *FULL, exclude_slash_tmp=True, network_access=False, writable_roots=[]
        )
    )
    work.run("codex", "open", "codex", "--name", "Task")
    assert "sandbox_workspace_write.exclude_slash_tmp=true" in work.new_threads[0]
    assert "sandbox_workspace_write.network_access=false" in work.new_threads[0]


def test_unreadable_codex_settings_give_the_safest(work):
    def permissions():
        work.configure()
        assert work.run("codex", "open", "codex", "--name", "Task").returncode == 0
        return work.thread_permissions()

    assert permissions() == SAFEST
    history = work.codex_history(codex_turn(*FULL))
    history.chmod(0)
    assert permissions() == SAFEST
    history.chmod(0o600)
    history.write_text(
        history.read_text() + '\n{"type":"turn_context","payload":{"sandb'
    )
    assert permissions() == SAFEST
    work.codex_history({**codex_turn(*FULL), "sandbox_policy": "odd"})
    assert permissions() == SAFEST


@pytest.mark.parametrize(
    ("mode", "options", "expected"),
    [
        ("auto", [], ("read-only", "auto_review", "on-request")),
        ("default", [], SAFEST),
        ("acceptEdits", [], SAFEST),
        ("default", ["--can-edit"], ("workspace-write", "user", "on-request")),
    ],
)
def test_claude_gives_codex_matching_approvals(work, mode, options, expected):
    work.claude_history(user_message(mode))
    assert (
        work.run("claude", "open", "codex", "--name", "Task", *options).returncode == 0
    )
    assert work.thread_permissions() == expected


# Opening Claude sessions


def test_open_claude_hands_over_the_first_message(work):
    result = work.run("claude", "open", "claude", "--name", "Task")
    assert result.returncode == 0, result.stderr
    args = work.new_sessions[0]
    assert (
        f"SendMessage to local_{args[args.index('--session-id') + 1]}" in result.stdout
    )
    first_message = result.stdout.split("-----")[1]
    assert f"Message from Claude session {SESSION}" in first_message
    assert BODY in first_message
    assert "quoted" not in str(args)
    assert any(call["args"][0] == "--desktop" and call["tty"] for call in work.calls)
    assert not work.relays


def test_codex_cannot_open_claude(work):
    result = work.run("codex", "open", "claude", "--name", "Task")
    assert result.returncode != 0
    assert "already work with" in result.stderr
    assert not work.new_sessions


@pytest.mark.parametrize("name", ["Main", "  ", "-x", "a\nb"])
def test_unusable_or_taken_name_is_refused(work, name):
    work.configure(sessions=[work.session()])
    assert work.run("claude", "open", "claude", f"--name={name}").returncode != 0
    assert not work.new_sessions


@pytest.mark.parametrize(
    "config",
    [{"answer": "no"}, {"failed": True}, {"session_id": "other"}, {"desktop_exit": 1}],
)
def test_failed_session_gets_no_first_message(work, config):
    work.configure(**config)
    result = work.run("claude", "open", "claude", "--name", "Task")
    assert result.returncode != 0
    assert "SendMessage" not in result.stdout


@pytest.mark.parametrize(
    ("entries", "expected"),
    [
        ([user_message("default"), user_message("auto")], "auto"),
        ([user_message("auto"), user_message("default")], "manual"),
        ([user_message("auto"), user_message(None)], "manual"),
        (
            [
                user_message("auto"),
                {"type": "user", "message": "tool result without a mode"},
            ],
            "auto",
        ),
        (
            [
                user_message("plan"),
                {"type": "user", "message": '"permissionMode": "auto"'},
                {"type": "assistant", "permissionMode": "auto"},
                user_message("auto", isSidechain=True),
            ],
            "plan",
        ),
        ([], "manual"),
    ],
)
def test_claude_passes_on_its_mode(work, entries, expected):
    if entries:
        work.claude_history(*entries)
    assert work.run("claude", "open", "claude", "--name", "Task").returncode == 0
    assert work.session_mode() == expected


@pytest.mark.parametrize(
    "args",
    [
        ("claude", "--read-only"),
        ("claude", "--can-edit"),
        ("codex", "--read-only", "--can-edit"),
    ],
)
def test_options_that_do_not_fit_are_refused(work, args):
    assert (
        work.run("claude", "open", args[0], "--name", "Task", *args[1:]).returncode != 0
    )


# The hook


def test_change_alerts_until_confirmed(ready):
    assert not ready.hook().stdout
    result = ready.run("claude", "change", THREAD)
    assert result.returncode == 0, result.stderr
    alert = json.loads(ready.hook().stdout)["hookSpecificOutput"]["additionalContext"]
    assert str(ready.change_file) in alert
    assert "quoted" not in alert
    assert ready.receipt not in alert
    assert not ready.hook().stdout, "it alerts again only after a pause"
    ready.state_file.write_text(json.dumps({"receipt": ready.receipt, "alerted_at": 0}))
    assert ready.hook().stdout
    ready.confirm()
    ready.state_file.write_text(
        json.dumps({**json.loads(ready.state_file.read_text()), "alerted_at": 0})
    )
    assert not ready.hook().stdout


def test_only_the_exact_confirmation_counts(ready):
    ready.run("claude", "change", THREAD)
    old = ready.receipt
    ready.hook(f"cat notes; echo 'change received {old}'")
    ready.run("claude", "change", THREAD)
    ready.confirm(old)
    assert "confirmed" not in json.loads(ready.state_file.read_text())
    ready.confirm()
    assert json.loads(ready.state_file.read_text())["confirmed"] is True


def test_same_text_again_is_a_new_change(ready):
    ready.run("claude", "change", THREAD)
    ready.confirm()
    ready.run("claude", "change", THREAD)
    assert ready.hook().stdout


def test_other_threads_and_subagents_are_left_alone(ready):
    ready.run("claude", "change", THREAD)
    assert not ready.hook(thread=OTHER_SESSION).stdout
    assert not ready.hook(agent_id="helper").stdout


def test_clear_removes_only_your_own_change(ready):
    ready.run("claude", "change", THREAD)
    assert (
        ready.run(
            "claude", "change", THREAD, "--clear", session=OTHER_SESSION
        ).returncode
        != 0
    )
    assert ready.change_file.exists()
    assert ready.run("claude", "change", THREAD, "--clear").returncode == 0
    assert not ready.change_file.exists()


def test_simultaneous_changes_leave_one_whole_change(ready):
    with ThreadPoolExecutor(8) as pool:
        list(
            pool.map(
                lambda number: ready.run("claude", "change", THREAD, body=str(number)),
                range(8),
            )
        )
    assert ready.change_file.read_text().count("Receipt:") == 1
    assert not list(ready.change_file.parent.glob("*.new"))


def test_slow_hook_cannot_bring_back_an_older_change(ready):
    ready.run("claude", "change", THREAD)
    with open(ready.change_file.with_suffix(".lock"), "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        slow = subprocess.Popen(
            ["/bin/zsh", "-c", ready.hook_command()],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            cwd=ready.project,
        )
        slow.stdin.write(ready.tool_call())
        slow.stdin.close()
        time.sleep(1)
        ready.change_file.write_text(f"Newer change\n\nReceipt: {'b' * 16}\n")
        confirmed = {"receipt": "b" * 16, "confirmed": True}
        ready.state_file.write_text(json.dumps(confirmed))
    assert slow.stdout.read() == ""
    slow.stdout.close()
    slow.wait(timeout=30)
    assert json.loads(ready.state_file.read_text()) == confirmed


def test_change_needs_claude_and_a_thread_in_this_folder(ready):
    assert ready.run("codex", "change", THREAD).returncode != 0
    ready.configure(thread_folder="/tmp", trust="trusted")
    assert ready.run("claude", "change", THREAD).returncode != 0
    assert not ready.change_file.exists()


def test_change_says_that_the_hook_misses_other_worktrees(ready, worktree):
    ready.configure(thread_folder=str(worktree), trust="trusted")
    result = ready.run("claude", "change", THREAD)
    assert result.returncode != 0
    assert "Use send instead" in result.stderr


def test_change_warns_when_the_hook_is_not_trusted(ready):
    ready.configure()
    assert "Warning" in ready.run("claude", "change", THREAD).stdout


def test_damaged_change_is_reported(ready):
    ready.change_file.write_text("no receipt")
    result = ready.hook()
    assert result.returncode != 0
    assert "receipt" in result.stderr


def test_links_are_never_followed(ready):
    ready.run("claude", "change", THREAD)
    precious = ready.root / "precious"
    precious.write_text("keep")
    for linked in (ready.state_file, ready.change_file):
        linked.unlink(missing_ok=True)
        linked.symlink_to(precious)
        result = ready.hook()
        assert (result.returncode, result.stdout) == (0, "")
    assert ready.run("claude", "change", THREAD).returncode != 0
    assert ready.run("claude", "change", THREAD, "--clear").returncode != 0
    assert precious.read_text() == "keep"


# Setup, check and removal


def test_setup_is_repeatable_and_touches_only_codex_files(work):
    result = work.run("codex", "setup")
    assert result.returncode == 0, result.stderr
    assert "[Open Codex settings](codex://settings)" in result.stdout
    assert f"say hello to Codex thread {THREAD}\n" in result.stdout
    settings = (work.project / ".codex/hooks.json").read_text()
    assert "hello" not in work.run("claude", "setup").stdout
    assert work.run(None, "setup").returncode == 0
    assert (work.project / ".codex/hooks.json").read_text() == settings
    assert [path.name for path in work.project.iterdir()] == [".codex"]


def test_settings_hold_no_personal_paths(ready):
    settings = (ready.project / ".codex/hooks.json").read_text()
    assert str(ready.root) not in settings
    assert str(ready.home) not in settings
    assert str(SCRIPTS) not in settings


def test_hook_works_in_a_copy_of_the_project(ready):
    copy = ready.root / "copy"
    shutil.copytree(ready.project, copy)
    (copy / ".codex/agent-messaging" / f"{THREAD}.md").write_text(
        f"Change\n\nReceipt: {'a' * 16}\n"
    )
    assert str(copy) in ready.hook(folder=copy).stdout
    assert not ready.hook().stdout


def test_hook_does_nothing_where_it_is_not_installed(ready):
    ready.run("claude", "change", THREAD)
    subfolder = ready.folder(f"{ready.project.name}/sub")
    for folder in (subfolder, ready.home):
        result = ready.hook(folder=folder)
        assert (result.returncode, result.stdout, result.stderr) == (0, "", "")


def test_an_older_version_is_replaced(ready):
    file = ready.project / ".codex/hooks.json"
    current = file.read_text()
    digest = re.search("[0-9a-f]{64}", current)[0]
    file.write_text(current.replace(digest, "0" * 64))
    ready.run("claude", "setup")
    assert file.read_text() == current


def test_edited_hook_is_noticed_and_does_not_run(ready):
    script = ready.project / HOOK
    script.write_text(script.read_text() + "\n# edited\n")
    assert ready.run("claude", "check").returncode != 0
    assert ready.hook().returncode != 0


@pytest.mark.parametrize(
    ("config", "expected"),
    [
        ({"trust": "trusted"}, "trusted and enabled"),
        ({"trust": "trusted", "enabled": False}, "switched off"),
        ({}, "codex://settings"),
    ],
)
def test_check_reports_the_hook(ready, config, expected):
    ready.configure(**config)
    assert expected in ready.run("claude", "check").stdout


def test_remove_leaves_nothing_behind(ready):
    ready.run("claude", "change", THREAD)
    ready.hook()
    assert ready.run("claude", "remove").returncode == 0
    assert not [path for path in ready.project.rglob("*") if path.is_file()]


@pytest.mark.parametrize(
    "command",
    [
        "python3 .codex/hooks/deploy_agent_messaging.py",
        f"cat {HOOK}",
        f"echo x && /usr/bin/python3 -I {HOOK}",
    ],
)
def test_other_hooks_survive(work, command):
    settings = {
        "description": "é",
        "hooks": {
            "PostToolUse": [
                {"matcher": "Bash", "hooks": [{"type": "command", "command": command}]}
            ],
            "Stop": [{"hooks": [{"type": "command", "command": "true"}]}],
        },
    }
    file = work.folder(f"{work.project.name}/.codex") / "hooks.json"
    file.write_text(json.dumps(settings))
    file.chmod(0o600)
    work.run("claude", "setup")
    assert file.stat().st_mode & 0o777 == 0o600
    work.run("claude", "remove")
    assert json.loads(file.read_text()) == settings


def test_other_files_survive(work):
    folder = work.folder(f"{work.project.name}/.codex/agent-messaging")
    (folder / "notes.md").write_text("theirs")
    (folder / ".gitignore").write_text("theirs")
    work.run("claude", "setup")
    result = work.run("claude", "remove")
    assert "left alone" in result.stdout
    assert sorted(path.name for path in folder.iterdir()) == [".gitignore", "notes.md"]
    assert (folder / ".gitignore").read_text() == "theirs"


def test_someone_elses_script_is_not_replaced(work):
    script = work.folder(f"{work.project.name}/.codex/hooks") / "agent_messaging.py"
    script.write_text("theirs")
    assert work.run("claude", "setup").returncode != 0
    assert work.run("claude", "remove").returncode != 0
    assert script.read_text() == "theirs"
    assert not (work.project / ".codex/hooks.json").exists()


def test_broken_settings_and_the_home_folder_are_refused(work):
    file = work.folder(f"{work.project.name}/.codex") / "hooks.json"
    file.write_text("{broken")
    assert work.run("claude", "setup").returncode != 0
    assert file.read_text() == "{broken"
    assert work.run("claude", "setup", folder=work.home).returncode != 0


@pytest.mark.parametrize("link", [".codex", ".codex/agent-messaging"])
def test_linked_folders_are_refused(work, link):
    outside = work.folder("outside")
    (outside / "keep").write_text("keep")
    path = work.project / link
    path.parent.mkdir(exist_ok=True)
    path.symlink_to(outside)
    assert work.run("claude", "setup").returncode != 0
    assert work.run("claude", "remove").returncode != 0
    assert [file.name for file in outside.iterdir()] == ["keep"]
