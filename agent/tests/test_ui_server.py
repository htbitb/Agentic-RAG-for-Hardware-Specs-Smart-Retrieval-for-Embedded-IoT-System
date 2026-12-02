"""Tests for Web UI v2 HTTP server and live HITL interrupt/resume endpoints (P8)."""
import json
import threading
import time
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

import config
from agent.runtime.run_api import RunService
from agent.scripted import say, tool
from runtime_helpers import build

ASK_CLARIFY = tool("ask_human", kind="clarify", question="What is the HSE frequency?", why_needed="PLL depends on it")
ASK_CHOICE = tool(
    "ask_human",
    kind="choice",
    question="How should the 1.8 V sensor connect to STM32G474?",
    why_needed="BOM vs level shifter tradeoff",
    options=[
        {"label": "level shifter", "pros": "keeps sensor", "cons": "extra IC"},
        {"label": "3.3 V sensor", "pros": "simpler BOM", "cons": "replace part"},
    ],
)
WRITE_FILE = tool("write_config_file", filename="ui_test_pwm.h", content="#define TIM1_PSC 0\n#define TIM1_ARR 8499\n")


def _post(url, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read())


def _get(url):
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()


def _wait_not_running(base_url, run_id, timeout=15.0):
    end = time.time() + timeout
    while time.time() < end:
        code, raw = _get(f"{base_url}/api/runs/{run_id}")
        assert code == 200
        data = json.loads(raw)
        if data["status"] != "running":
            return data
        time.sleep(0.05)
    raise AssertionError(f"run {run_id} did not finish within {timeout}s")


def _serve(tmp_path, steps, monkeypatch):
    from ui import server as srv

    monkeypatch.setattr(config, "SANDBOX_DIR", tmp_path / "workspace_out")
    config.SANDBOX_DIR.mkdir(parents=True, exist_ok=True)
    old_runs = srv.RUNS
    srv.RUNS = RunService(build(tmp_path, steps, hitl=True))
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), srv.Handler)
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, old_runs, srv


def test_ui_index_and_demo_scenarios_served(tmp_path, monkeypatch):
    httpd, old_runs, srv = _serve(tmp_path, [say("ok")], monkeypatch)
    try:
        base = f"http://127.0.0.1:{httpd.server_address[1]}"
        code, html = _get(base + "/")
        assert code == 200
        text = html.decode("utf-8")
        assert "Hardware Co-Design Agent v3" in text
        assert "/api/runs/${curSc.run_id}/resume" in text
        assert "chk-force-live" in text
        assert "pollLiveRun" in text

        code, sc_raw = _get(base + "/api/demo_scenarios")
        assert code == 200
        scenarios = json.loads(sc_raw)
        assert isinstance(scenarios, dict) and len(scenarios) >= 10
    finally:
        httpd.shutdown()
        srv.RUNS = old_runs


def test_live_async_clarify_choice_and_approval_flow(tmp_path, monkeypatch):
    httpd, old_runs, srv = _serve(tmp_path, [ASK_CLARIFY, ASK_CHOICE, WRITE_FILE, say("All done.")], monkeypatch)
    try:
        base = f"http://127.0.0.1:{httpd.server_address[1]}"
        # 1. Start live run asynchronously (same payload as UI)
        code, r = _post(base + "/api/runs", {"question": "Configure STM32G474 PWM", "project_id": "ui-proj-1", "async": True})
        assert code == 200 and r["status"] == "running"
        rid = r["run_id"]

        # 2. First interrupt: clarify
        st = _wait_not_running(base, rid)
        assert st["status"] == "interrupted" and st["interrupt"]["kind"] == "clarify"
        code, r = _post(
            f"{base}/api/runs/{rid}/resume",
            {"interrupt_id": st["interrupt"]["id"], "decision": "answer", "payload": {"answer": "8 MHz crystal"}, "async": True},
        )
        assert code == 200 and r["status"] == "running"

        # 3. Second interrupt: choice
        st = _wait_not_running(base, rid)
        assert st["status"] == "interrupted" and st["interrupt"]["kind"] == "choice"
        assert [o["id"] for o in st["interrupt"]["options"]] == ["A", "B"]
        code, r = _post(
            f"{base}/api/runs/{rid}/resume",
            {"interrupt_id": st["interrupt"]["id"], "decision": "choose", "payload": {"option": "A"}, "async": True},
        )
        assert code == 200 and r["status"] == "running"

        # 4. Third interrupt: approval (file write)
        st = _wait_not_running(base, rid)
        assert st["status"] == "interrupted" and st["interrupt"]["kind"] == "approval"
        assert st["interrupt"]["payload"]["filename"] == "ui_test_pwm.h"
        assert "diff" in st["interrupt"]["payload"]
        code, r = _post(
            f"{base}/api/runs/{rid}/resume",
            {"interrupt_id": st["interrupt"]["id"], "decision": "approve", "payload": {}, "async": True},
        )
        assert code == 200 and r["status"] == "running"

        # 5. Final completion + workspace file check
        st = _wait_not_running(base, rid)
        assert st["status"] == "answered" and st["answer"] == "All done."
        code, ws_raw = _get(base + "/api/workspace")
        assert code == 200
        ws = json.loads(ws_raw)
        names = [f["name"] for f in ws["files"]]
        assert "ui_test_pwm.h" in names
    finally:
        httpd.shutdown()
        srv.RUNS = old_runs
