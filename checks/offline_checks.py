"""Reproduce the report's backend checks with a local Screen-Agent Git checkout.

Install dependencies from Screen-Agent/backend/requirements.txt, then run:
    python -B offline_checks.py /path/to/Screen-Agent

The only inputs copied from Git are the audited commit's Python source files.
The harness creates synthetic inputs and disposable storage in a temporary
directory. Provider calls, phone access, and the server are unnecessary.
"""
import argparse
import base64
import contextlib
from importlib.metadata import version
import io
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import threading
from types import SimpleNamespace
import unittest


REVISION = "79d8eefb466146cfc3db8b11522ce8bcfa5b5b24"
TASK = "Share a course."
NEW_TASK = "Choose the deep-learning course instead."
URL = "https://example.org/"
TAP = {"type": "tap", "x": 2, "y": 3}
ASK = {"type": "ask", "question": "Which address should I use?"}
HANDOVER = {"type": "user_action", "instruction": "Enter the password yourself."}


def copy_backend(repo, directory):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(repo), *args])

    paths = git("ls-tree", "-r", "--name-only", REVISION, "backend").decode().splitlines()
    for name in paths:
        if name.endswith(".py"):
            path = directory / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(git("show", f"{REVISION}:{name}"))
    backend = directory / "backend"
    (backend / "models.yaml").write_text(
        "active: offline\nmodels:\n  offline:\n    kind: human\n", encoding="utf-8"
    )
    return backend


def no_network(event, args):
    if event in {"socket.connect", "socket.sendto", "socket.getaddrinfo"}:
        raise RuntimeError(f"Unexpected networking attempt in offline checks: {event}")


class ScriptedReplies:
    """Supply prepared JSON strings to the graph at the model boundary."""

    def __init__(self, replies):
        self.replies = iter(replies)
        self.call_count = 0

    def invoke(self, messages):
        self.call_count += 1
        return SimpleNamespace(content=next(self.replies))


def make_checks():
    import api
    import memory_store as memory
    import records_store as records
    from models.context import build_turn
    from models.decision import normalize_decision
    from models.deepseek.graph import build_graph
    from models.deepseek.retrieve import guard
    from models.turn import Turn
    from PIL import Image

    png = io.BytesIO()
    Image.new("RGB", (16, 16), "white").save(png, format="PNG")
    screen = {"width": 16, "height": 16, "image_png_base64":
              base64.b64encode(png.getvalue()).decode("ascii")}

    class BackendChecks(unittest.TestCase):
        def setUp(self):
            memory.clear()
            memory.remember_prompt(TASK)

        def test_01_ask_and_handover_accept_valid_payloads(self):
            for command in (ASK, HANDOVER):
                with self.subTest(command=command["type"]):
                    self.assertEqual(normalize_decision({"command": command})["command"], command)

        def test_02_missing_question_is_rejected(self):
            with self.assertRaises(ValueError):
                normalize_decision({"command": {"type": "ask"}})

        def test_03_out_of_range_coordinate_is_rejected(self):
            with self.assertRaises(ValueError):
                normalize_decision({"command": {**TAP, "x": -1}})

        def test_04_additional_command_field_is_rejected(self):
            with self.assertRaises(ValueError):
                normalize_decision({"command": {**TAP, "unused_field": 1}})

        def test_05_four_pointers_without_progress_block_next_tap_then_allow_ask(self):
            rows = [{"step": n, "command": TAP, "progress": ""} for n in range(1, 5)]
            turn = Turn(5, b"", "", "", commands=rows)
            policy = guard(turn)
            self.assertEqual(policy, {"block_pointer": True, "must_refuse": False})
            llm = ScriptedReplies([json.dumps({"command": TAP}), json.dumps({"command": ASK})])
            graph = build_graph(llm, threading.Event())
            state = graph.invoke({"messages": [], "attempts": 0, "scale_x": 1, "scale_y": 1,
                                  **policy})
            self.assertEqual(llm.call_count, 2)
            self.assertEqual(state["decision"]["command"], ASK)

        def test_06_progress_resets_no_progress_pointer_counter(self):
            rows = [{"step": n, "command": TAP, "progress": ""} for n in range(1, 6)]
            rows[-1]["progress"] = "Search opened."
            turn = Turn(6, b"", "", "", commands=rows)
            self.assertEqual(guard(turn), {"block_pointer": False, "must_refuse": False})

        def test_07_scanned_url_reaches_next_turn_with_unopened_flag(self):
            first = build_turn(TASK, screen)
            value = {"kind": "url", "text": URL, "opened": False}
            api.store_step_extra(first.index, {"extra": value})
            following = build_turn(TASK, screen)
            self.assertEqual(first.extra, [])
            self.assertEqual(following.extra, [{"step": 1, **value}])

        def test_08_user_answer_attaches_to_the_following_turn(self):
            first = build_turn(TASK, screen)
            api.apply_answer({"text": "demo@example.org", "step": 1, "progress": 1})
            following = build_turn(TASK, screen)
            self.assertEqual(first.prompt_lines(), [{"step": 0, "text": TASK}])
            self.assertEqual(following.prompt_lines(), [{"step": 0, "text": TASK},
                                                      {"step": 1, "text": "demo@example.org"}])

        def test_09_revision_discards_the_selected_suffix_and_inserts_new_request(self):
            build_turn(TASK, screen)
            memory.remember_output(1, {"command": {"type": "scan"}, "progress": "Scanned."})
            api.store_step_extra(1, {"extra": {"kind": "url", "text": URL, "opened": False}})
            build_turn(TASK, screen)
            api.apply_answer({"text": "Old detail", "step": 2, "progress": 2})
            memory.remember_output(2, {"command": TAP, "progress": "Old path."})
            api.store_step_extra(2, {"extra": {"kind": "text", "text": "Old result"}})
            api.apply_revision({"keep_step": 1, "progress": 1, "addition": NEW_TASK})
            following = build_turn(TASK, screen)
            self.assertEqual(following.index, 2)
            self.assertEqual(following.additions, [{"step": 1, "text": NEW_TASK}])
            self.assertEqual([item["text"] for item in following.extra], [URL])
            self.assertEqual([item["progress"] for item in following.commands], ["Scanned."])

        def test_10_archive_and_restore_recovers_the_latest_saved_turn(self):
            rec = records.create()
            records.bind(rec["id"])
            build_turn(TASK, screen)
            api.apply_revision({"addition": NEW_TASK})
            api.store_step_extra(1, {"extra": {"kind": "url", "text": URL, "opened": False}})
            records.archive(TASK, [{"step": 1, "text": NEW_TASK}], [], "Task stopped.")
            self.assertEqual(memory.latest_step(), 0)
            self.assertEqual(records.detail(rec["id"])["dialogues"][0]["reply"], "Task stopped.")
            self.assertEqual(records.restore(rec["id"]), 1)
            self.assertEqual(records.active_id(), rec["id"])
            following = build_turn(memory.read_prompt(), screen)
            self.assertEqual(following.index, 2)
            self.assertEqual(following.task, TASK)
            self.assertEqual(following.additions, [{"step": 1, "text": NEW_TASK}])
            self.assertEqual([(item["text"], item["opened"]) for item in following.extra],
                             [(URL, False)])

    return unittest.defaultTestLoader.loadTestsFromTestCase(BackendChecks)


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("checkout", type=Path)
    repo = args.parse_args().checkout.resolve()
    sys.dont_write_bytecode = True
    os.environ["LANGSMITH_TRACING"] = "false"
    os.environ["LANGCHAIN_TRACING_V2"] = "false"
    with tempfile.TemporaryDirectory(prefix="screen-agent-backend-checks-") as temporary:
        sys.path.insert(0, str(copy_backend(repo, Path(temporary))))
        sys.addaudithook(no_network)
        print("Commit:", REVISION)
        print("Environment:", platform.python_version(), platform.system(), platform.machine())
        for dependency in ("pydantic", "langgraph", "langchain-core", "fastapi", "pillow"):
            print(dependency, version(dependency))
        with contextlib.redirect_stdout(io.StringIO()):
            suite = make_checks()
            outcome = unittest.TextTestRunner(stream=sys.stderr, verbosity=2).run(suite)
        return 0 if outcome.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
