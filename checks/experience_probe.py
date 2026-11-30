"""Replay controlled inputs against the released optional Screen-Agent experience store."""

import argparse
from contextlib import redirect_stdout
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import ModuleType
from unittest.mock import patch

REVISION = "0adb853356d291ce099c5bfc77b0983943e4c7f5"
MODULE = "backend/models/deepseek3/experience.py"
NOTES = {
    "S": ("本机情况", "显示大小可以通过设置搜索找到。"),
    "L": ("操作经验", "先滚动搜索结果列表，再点目标条目。"),
    "N": ("操作经验", "导航开始后查看转向箭头。"),
}
QUERIES = {
    "settings": "通过设置搜索调整显示大小",
    "navigation": "导航转向箭头",
    "qr": "扫描二维码",
}


def offline_key():
    # _embed() asks for a key before reading configuration or opening a connection.
    raise RuntimeError("Embedding service disabled for the offline replay")


def open_store(source):
    spec = importlib.util.spec_from_file_location("screen_agent_experience_probe_target", source)
    module = importlib.util.module_from_spec(spec)
    # Load the pinned module unchanged. Its only application imports are two speech helpers.
    speech = ModuleType("speech")
    speech._key = offline_key
    speech._safe = str
    with patch.dict(sys.modules, {"speech": speech}):
        spec.loader.exec_module(module)
    return module


def probe(checkout):
    code = subprocess.check_output(["git", "-C", str(checkout), "show", f"{REVISION}:{MODULE}"])
    labels = {text: label for label, (_, text) in NOTES.items()}
    timeline = []
    with TemporaryDirectory() as temp:
        directory = Path(temp)
        source = directory / "experience.py"
        source.write_bytes(code)
        store = open_store(source)

        def record(step, picked=None):
            snapshot = (directory / "experience.txt").read_text(encoding="utf-8")
            entries = store._parse(snapshot)
            counts = {labels[row["text"]]: row["hits"] for row in entries}
            assert set(counts) == set(NOTES)
            ranks = None if picked is None else [labels[row["text"]] for row in picked]
            timeline.append({"step": step, "returned": ranks,
                             "counts": {label: counts[label] for label in NOTES}})

        store.ensure()
        store.absorb("\n".join(f"{kind}：{text}" for kind, text in NOTES.values()))
        record("write")
        _, picked = store.block_for(QUERIES["settings"])
        record("settings", picked)
        store.penalize(picked, [2])
        record("flag_second")
        store = open_store(source)
        _, picked = store.block_for(QUERIES["settings"])
        record("reopen_repeat", picked)
        for label in ("navigation", "qr"):
            _, picked = store.block_for(QUERIES[label])
            record(label, picked)
    return {"revision": REVISION, "module": MODULE, "inputs": NOTES, "queries": QUERIES,
            "flagged_rank": 2, "timeline": timeline}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path, help="Screen-Agent Git clone containing the pinned revision")
    parser.add_argument("output", type=Path, help="Output JSON path")
    args = parser.parse_args()
    with redirect_stdout(io.StringIO()):
        report = probe(args.checkout)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
