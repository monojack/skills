"""Run from the repo root with uv run --with pytest --with websockets pytest -q tests/test_agent_messaging.py.

Stand-ins replace the claude and codex commands and Codex's shared server, so no real app or account is used.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

import pytest
from websockets.exceptions import ConnectionClosed
from websockets.sync.server import unix_serve

pytestmark = pytest.mark.skipif(
    sys.platform != "darwin", reason="the skill supports macOS only"
)

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "agent-messaging" / "scripts"
THREAD = "00000000-0000-4000-8000-000000000001"
SESSION = "00000000-0000-4000-8000-000000000002"
OTHER_SESSION = "00000000-0000-4000-8000-000000000003"
BODY = '    it\'s "quoted" $HOME `date` $(whoami) \\n & <b>\nline two'
SAFEST = ("read-only", "user", "on-request")
TURN = "00000000-0000-4000-8000-000000000004"

STAND_IN = r"""#!/usr/bin/python3
import json, os, sys
from pathlib import Path

name, args = Path(sys.argv[0]).name, sys.argv[1:]
state = Path(os.environ["STAND_IN_STATE"])
config = json.loads((state / "config.json").read_text())
if sys.stdin.isatty():
    stdin = ""
else:
    stdin = sys.stdin.read()
with open(state / "calls", "a") as calls:
    leaked = [k for k in os.environ if k.startswith(("CLAUDE", "CODEX"))]
    calls.write(json.dumps({"name": name, "args": args, "stdin": stdin, "tty": sys.stdout.isatty(),
                            "leaked": leaked}) + "\n")


def say(event):
    print(json.dumps(event), flush=True)


def relay():
    text = stdin.split("<message>\n")[1].split("</message>")[0].strip() + config.get("altered", "")
    for number in range(config.get("sends", 1)):
        call = {"type": "tool_use", "id": str(number), "name": "SendMessage",
                "input": {"to": config.get("sent_to", "Main"), "message": text}}
        result = {"success": config.get("accepted", True), "msg_id": config.get("delivery_id", "D-1")}
        say({"type": "assistant", "message": {"content": [call]}})
        say({"type": "user", "message": {"content": [
            {"type": "tool_result", "tool_use_id": str(number), "content": json.dumps(result)}]}})


if name == "codex" and args[0] == "queue":
    sys.exit(config.get("queue_exit", 0))
elif name == "codex":
    assert args == ["app-server", "daemon", "start"], args
    say({"status": "running", "socketPath": config["socket"]})
    sys.exit(config.get("server_exit", 0))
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


class FakeServer:
    """Codex's shared server, as far as the skill uses it. The library speaks the protocol independently."""

    def __init__(self, work):
        self.work, self.requests = work, []
        # The path of a socket has to be short.
        self.folder = Path(tempfile.mkdtemp(dir="/tmp"))
        self.path = self.folder / "socket"
        self.server = unix_serve(self.serve, str(self.path))
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()
        shutil.rmtree(self.folder)

    def serve(self, connection):
        try:
            for text in connection:
                request = json.loads(text)
                self.requests.append(request)
                if "id" in request:
                    self.answer(connection, request)
        except ConnectionClosed:
            pass

    def answer(self, connection, request):
        config, method = self.work.config, request["method"]
        if method == config.get("silent_on"):
            connection.close()
            return
        # News and pings can arrive at any time, and a long answer can come in parts.
        connection.send(
            json.dumps({"method": "thread/status/changed", "params": {"id": 1}})
        )
        connection.ping()
        if method in config.get("refuses", {}):
            answer = {"error": {"code": -1, "message": config["refuses"][method]}}
        else:
            answer = {"result": self.result(config, method, request["params"])}
        text = json.dumps(
            {"id": request["id"], **answer, "padding": "ä" * config.get("padding", 0)}
        )
        middle = len(text) // 2
        connection.send([text[:middle], text[middle:]])

    def result(self, config, method, params):
        if method == "thread/read":
            states = config.get("states", ["idle"])
            asked = sum(r["method"] == "thread/read" for r in self.requests)
            status = {"type": states[min(asked, len(states)) - 1]}
            folder = config.get("thread_folder", config["project"])
            return {
                "thread": {
                    "id": params["threadId"],
                    "cwd": folder,
                    "status": status,
                    "path": config.get("history"),
                }
            }
        if method == "thread/turns/list":
            return {"data": [{"id": TURN}]}
        if method == "thread/start":
            kinds = {
                "read-only": "readOnly",
                "workspace-write": "workspaceWrite",
                "danger-full-access": "dangerFullAccess",
            }
            return {
                "thread": {"id": THREAD},
                "sandbox": {
                    "type": config.get("actual_sandbox") or kinds[params["sandbox"]]
                },
                "approvalPolicy": params["approvalPolicy"],
                "approvalsReviewer": params["approvalsReviewer"],
            }
        return {}


class Workspace:
    """A project folder, a home folder and stand-ins for the apps' commands."""

    def __init__(self, root):
        self.root = root.resolve()
        self.project = self.folder('it\'s a "test" project')
        self.home = self.folder("home")
        self.state = self.folder("state")
        self.commands = self.folder("commands")
        for name in ("claude", "codex"):
            (self.commands / name).write_text(STAND_IN)
            (self.commands / name).chmod(0o755)
        self.server = FakeServer(self)
        self.configure()

    def folder(self, name):
        path = self.root / name
        path.mkdir(parents=True)
        return path

    def configure(self, **config):
        """Set how the stand-ins behave, and forget earlier calls."""
        self.config = {
            "project": str(self.project),
            "socket": str(self.server.path),
            **config,
        }
        (self.state / "config.json").write_text(json.dumps(self.config))
        (self.state / "calls").write_text("")
        self.server.requests.clear()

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

    def asked(self, method):
        """Return what the skill asked Codex's shared server for."""
        return [r["params"] for r in self.server.requests if r["method"] == method]

    @property
    def steered(self):
        return [params["input"][0]["text"] for params in self.asked("turn/steer")]

    @property
    def started(self):
        return [params["input"][0]["text"] for params in self.asked("turn/start")]

    @property
    def nothing_sent(self):
        return not (self.steered or self.started or self.queued)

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
        (params,) = self.asked("thread/start")
        return params["sandbox"], params["approvalsReviewer"], params["approvalPolicy"]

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

    def turns(self, *events):
        """Write a thread's history, and return its path for configure()."""
        path = self.root / "thread.jsonl"
        path.write_text("".join(json.dumps(event) + "\n" for event in events))
        return str(path)


@pytest.fixture
def work(tmp_path):
    workspace = Workspace(tmp_path)
    yield workspace
    workspace.server.close()


def codex_turn(sandbox, reviewer, policy, **details):
    return {
        "sandbox_policy": {"type": sandbox, **details},
        "approvals_reviewer": reviewer,
        "approval_policy": policy,
    }


def user_message(mode, **fields):
    return {"type": "user", "permissionMode": mode, **fields}


# Sending


MESSAGE = f"Message from Claude session {SESSION}, sent with the agent-messaging skill\n\n{BODY}\n"


def test_idle_thread_starts_on_the_message(work):
    result = work.run("claude", "send", "codex", THREAD)
    assert result.returncode == 0, result.stderr
    assert work.started == [MESSAGE]
    assert not work.steered and not work.queued
    assert not list(work.project.iterdir())
    assert not any(call["leaked"] for call in work.calls)


def test_working_thread_is_steered(work):
    work.configure(states=["active"])
    result = work.run("claude", "send", "codex", THREAD)
    assert result.returncode == 0, result.stderr
    assert work.steered == [MESSAGE]
    assert work.asked("turn/steer")[0]["expectedTurnId"] == TURN
    assert not work.started and not work.queued
    assert "Steered" in result.stdout


def test_turn_that_ends_meanwhile_does_not_lose_the_message(work):
    work.configure(states=["active", "idle"], refuses={"turn/steer": "no active turn"})
    assert work.run("claude", "send", "codex", THREAD).returncode == 0
    assert work.started == [MESSAGE]


def test_turn_that_cannot_be_steered_queues_the_message(work):
    work.configure(states=["active"], refuses={"turn/steer": "not steerable"})
    result = work.run("claude", "send", "codex", THREAD)
    assert result.returncode == 0, result.stderr
    assert work.queued == [MESSAGE]
    assert not work.started
    assert "not steerable" in result.stdout


def test_thread_outside_the_cli_gets_a_queued_message(work):
    work.configure(states=["notLoaded"])
    result = work.run("claude", "send", "codex", THREAD)
    assert result.returncode == 0, result.stderr
    assert work.queued == [MESSAGE]
    assert not work.steered and not work.started
    assert f"codex resume {THREAD}" in result.stdout
    work.configure(states=["notLoaded"], queue_exit=1)
    assert work.run("claude", "send", "codex", THREAD).returncode != 0


@pytest.mark.parametrize("size", [100, 300, 70000])
def test_long_messages_and_answers_arrive_whole(work, size):
    work.configure(padding=size)
    body = "ä" * size
    assert work.run("claude", "send", "codex", THREAD, body=body).returncode == 0
    assert work.started[0].split("\n\n", 1)[1] == body + "\n"


@pytest.mark.parametrize(
    "config",
    [{"server_exit": 1}, {"silent_on": "initialize"}, {"socket": "/tmp/nothing-here"}],
)
def test_unreachable_server_is_reported(work, config):
    work.configure(**config)
    result = work.run("claude", "send", "codex", THREAD)
    assert result.returncode != 0
    assert "shared server" in result.stderr
    assert work.nothing_sent


def test_stop(work):
    work.configure(states=["active"])
    assert work.run("claude", "stop", THREAD).returncode == 0
    assert work.asked("turn/interrupt") == [{"threadId": THREAD, "turnId": TURN}]
    work.configure()
    assert "isn't working" in work.run("claude", "stop", THREAD).stdout
    work.configure(states=["notLoaded"])
    assert work.run("claude", "stop", THREAD).returncode != 0
    work.configure(states=["active"], thread_folder="/tmp")
    assert work.run("claude", "stop", THREAD).returncode != 0
    assert not work.asked("turn/interrupt")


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
    assert work.nothing_sent


@pytest.mark.parametrize("body", ["", " \n "])
def test_empty_text_is_refused(work, body):
    assert work.run("claude", "send", "codex", THREAD, body=body).returncode != 0
    assert work.nothing_sent


def test_codex_refusal_is_reported(work):
    work.configure(refuses={"turn/start": "not now"})
    result = work.run("claude", "send", "codex", THREAD)
    assert result.returncode != 0
    assert "not now" in result.stderr


@pytest.mark.parametrize(
    "config",
    [
        {"thread_folder": "/tmp"},
        {"refuses": {"thread/read": "unknown"}},
        {"silent_on": "thread/read"},
    ],
)
def test_unverified_thread_gets_nothing(work, config):
    work.configure(**config)
    assert work.run("claude", "send", "codex", THREAD).returncode != 0
    assert work.nothing_sent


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
    (params,) = work.asked("thread/start")
    assert params["cwd"] == str(work.project)
    roots = {"sandbox_workspace_write.writable_roots": [str(worktree)]}
    assert params["config"] == (roots if options else {})
    assert f"Work in the git worktree {worktree}," in work.started[0]
    assert BODY in work.started[0]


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
    assert work.asked("thread/start")[0]["cwd"] == str(worktree)
    assert "git worktree" not in work.started[0]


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
    assert f"codex resume {THREAD}" in result.stdout
    assert work.asked("thread/name/set") == [{"threadId": THREAD, "name": "Task"}]
    assert work.started == [MESSAGE]
    assert work.asked("thread/start")[0]["config"] == {}
    assert not list(work.project.iterdir())


@pytest.mark.parametrize(
    "config",
    [
        {"refuses": {"thread/start": "no"}},
        {"refuses": {"turn/start": "no"}},
        {"actual_sandbox": "dangerFullAccess"},
    ],
)
def test_failed_thread_is_reported(work, config):
    work.configure(**config)
    result = work.run("claude", "open", "codex", "--name", "Task")
    assert result.returncode != 0
    assert "Created" not in result.stdout
    if "actual_sandbox" in config:
        assert work.nothing_sent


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
    assert work.asked("thread/start")[0]["config"] == {
        "sandbox_workspace_write.exclude_slash_tmp": True,
        "sandbox_workspace_write.network_access": False,
    }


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


# Codex's pictures and other files


def picture_event(kind, path, at="2026-01-02T03:04:05.678Z"):
    item = {
        "ImageView": {"type": "ImageView", "path": path},
        "made": {"type": "Extension", "savedPath": path},
    }[kind]
    return {
        "timestamp": at,
        "type": "event_msg",
        "payload": {"type": "item_completed", "item": item},
    }


def make(path, age=10):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("x")
    os.utime(path, (time.time() - age,) * 2)
    return path


def watch(work, since=60, **options):
    result = work.run(
        "claude", "watch", THREAD, "--since", str(time.time() - since), **options
    )
    assert result.returncode == 0, result.stderr
    return result.stdout


def test_watch_shows_new_files_while_codex_works(work):
    new, old = make(work.project / "a b.wav"), make(work.project / "old.png", age=100)
    make(work.project / "notes.txt")
    make(work.project / ".hidden/frame.png")
    work.configure(states=["active"])
    shown = watch(work)
    assert f"file: {new}\n" in shown
    assert str(old) not in shown and "notes" not in shown and ".hidden" not in shown
    since = shown.split("--since ")[1].strip()
    assert float(since) == pytest.approx(new.stat().st_mtime, abs=0.01)


def test_watch_finds_pictures_outside_the_project(work):
    made, seen = make(work.root / "made.png"), make(work.root / "looked at.png")
    gone, check = work.root / "gone.png", make(work.server.folder / "check.png")
    work.configure(
        history=work.turns(
            picture_event("made", str(made)),
            picture_event("ImageView", seen.as_uri()),
            picture_event("ImageView", gone.as_uri()),
            picture_event("ImageView", check.as_uri()),
            picture_event(
                "ImageView",
                make(work.root / "earlier.png").as_uri(),
                "2020-01-02T03:04:05Z",
            ),
        )
    )
    since = time.time() - 1767323000  # just before the first three
    assert watch(work, since) == (
        f"picture: {made}\npicture: {seen}\nCodex has finished its turn.\n"
    )


def test_watch_waits_for_something_to_show(work):
    work.configure(states=["active", "active", "idle"])
    started = time.monotonic()
    assert "Nothing new to show" in watch(work)
    assert time.monotonic() - started > 3
    assert len(work.asked("thread/read")) == 3


def test_watch_does_not_show_a_file_that_is_still_being_written(work):
    make(work.project / "render.png", age=0)
    work.configure(states=["active", "active", "idle"])
    assert "render.png" in watch(work)
    assert len(work.asked("thread/read")) == 2


def test_watch_looks_in_the_worktree_and_skips_ignored_files(work, worktree):
    (worktree / ".gitignore").write_text("build/\n")
    new, ignored = make(worktree / "ünï.png"), make(worktree / "build/x.png")
    shown = watch(work, folder=worktree)
    assert str(new) in shown
    assert str(ignored) not in shown
