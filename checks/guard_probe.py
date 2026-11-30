"""Measure the pinned decision graph on fixed tap histories and scripted replies."""
import argparse
from collections import Counter
from contextlib import redirect_stdout
from io import BytesIO, StringIO
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from threading import Event

from offline_checks import ASK, REVISION, TAP, ScriptedReplies, copy_backend, no_network


PROPOSALS = (TAP, ASK, {"type": "refuse", "message": "I cannot continue."})


def histories():
    def taps(count):
        return [{"step": i + 1, "command": TAP, "progress": ""} for i in range(count)]

    for count in range(10):
        yield "empty_progress", taps(count)

    reported = taps(8)
    reported[-1]["progress"] = "Search opened."
    yield "last_tap_reports_progress", reported

    back = taps(8)
    back[-1]["command"] = {"type": "back"}
    yield "last_action_is_back", back


def collect():
    from models.deepseek.graph import build_graph, initial_state
    from models.deepseek.retrieve import guard, retrieve
    from models.turn import Turn
    from PIL import Image

    image = BytesIO()
    Image.new("RGB", (16, 16), "white").save(image, "PNG")
    rows = []
    for condition, history in histories():
        turn = Turn(len(history) + 1, image.getvalue(), "", "", task="Open search.", commands=history)
        policy = guard(turn)
        notes = retrieve(turn)
        for proposal in PROPOSALS:
            reply = json.dumps({"command": proposal})
            model = ScriptedReplies([reply, reply])
            graph = build_graph(model, Event())
            result = graph.invoke(initial_state(turn, notes, policy))
            decision = result.get("decision") or {}
            command = decision.get("command")
            if command == proposal:
                outcome = "as_proposed"
            elif command is None:
                outcome = "no_decision"
            else:
                outcome = "substitution"
            rows.append({
                "history": condition,
                "prior_actions": len(history),
                "proposal": proposal["type"],
                "block_pointer": policy["block_pointer"],
                "must_refuse": policy["must_refuse"],
                "reply_calls": model.call_count,
                "returned_type": command["type"] if command else None,
                "outcome": outcome,
            })
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("output_json", type=Path)
    args = parser.parse_args()
    os.environ["LANGSMITH_TRACING"] = "false"
    os.environ["LANGCHAIN_TRACING_V2"] = "false"
    sys.dont_write_bytecode = True
    with TemporaryDirectory(prefix="screen-agent-guard-") as folder:
        backend = copy_backend(args.checkout.resolve(), Path(folder))
        sys.path.insert(0, str(backend))
        sys.addaudithook(no_network)
        with redirect_stdout(StringIO()):
            rows = collect()
    data = {"commit": REVISION, "rows": rows}
    args.output_json.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"{len(rows)} graph invocations. Outcomes: {dict(Counter(row['outcome'] for row in rows))}")


if __name__ == "__main__":
    main()
