"""Inspect the URL and clarification channels across three offline backend turns."""
import argparse
import base64
from contextlib import redirect_stdout
from io import BytesIO, StringIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from offline_checks import REVISION, copy_backend, no_network

TASK = "Email the scanned link."
URL = "https://example.org/"
ADDRESS = "trace@example.test"


def collect():
    import api
    import memory_store
    from models.context import build_turn
    from PIL import Image

    buffer = BytesIO()
    Image.new("RGB", (16, 16), "white").save(buffer, format="PNG")
    screen = {"width": 16, "height": 16,
              "image_png_base64": base64.b64encode(buffer.getvalue()).decode("ascii")}
    memory_store.clear()
    memory_store.remember_prompt(TASK)

    def snapshot():
        turn = build_turn(TASK, screen)
        return {"index": turn.index, "extra": turn.extra, "prompt": turn.prompt_lines()}

    scan = {"kind": "url", "text": URL, "opened": False}
    first = snapshot()
    api.store_step_extra(first["index"], {"op": "step_done", "extra": scan})
    second = snapshot()
    api.apply_answer({"op": "answer", "step": second["index"], "text": ADDRESS})
    third = snapshot()
    rows = [first, second, third]

    goal = {"step": 0, "text": TASK}
    stored_url = {"step": 1, **scan}
    reply = {"step": 2, "text": ADDRESS}
    assert [row["index"] for row in rows] == [1, 2, 3]
    assert [row["extra"] for row in rows] == [[], [stored_url], [stored_url]]
    assert [row["prompt"] for row in rows] == [[goal], [goal], [goal, reply]]
    return {"revision": REVISION, "turns": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("output_json", type=Path)
    args = parser.parse_args()
    with TemporaryDirectory(prefix="screen-agent-qr-field-trace-") as directory:
        backend = copy_backend(args.checkout.resolve(), Path(directory))
        sys.path.insert(0, str(backend))
        sys.addaudithook(no_network)
        with redirect_stdout(StringIO()):
            result = collect()
    args.output_json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
