"""D59: nhãn Gate trên Web UI v2 không được hiện "G1–G5 PASS" khi có cổng skipped (vd. ESP32 không mô phỏng/biên dịch được)."""
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

INDEX = Path(__file__).resolve().parents[1] / "ui" / "static" / "index.html"


def _gate_label_src() -> str:
    m = re.search(r"// GATE_LABEL_BEGIN\n(.*?)// GATE_LABEL_END", INDEX.read_text(encoding="utf-8"), re.S)
    assert m, "gateLabel() phải nằm giữa GATE_LABEL_BEGIN / GATE_LABEL_END"
    return m.group(1)


def _run(gate):
    node = shutil.which("node")
    if not node:
        pytest.skip("cần node để chạy JS của giao diện")
    js = _gate_label_src() + f"\nprocess.stdout.write(JSON.stringify(gateLabel({json.dumps(gate)})));"
    out = subprocess.run([node, "-e", js], capture_output=True, text=True, timeout=30, check=True).stdout
    return json.loads(out)


def test_all_pass_shows_pass():
    r = _run({"passed": True, "gates": {g: "pass" for g in ("G1", "G2", "G3", "G4", "G5")}})
    assert r == {"text": "G1–G5 PASS", "short": "G1–G5 PASS", "cls": "pass", "allPass": True}


def test_skipped_gates_are_never_shown_as_pass():
    # run 416f76dfa240 (ESP32 7 đoạn): được chấp nhận nhưng G2/G5 skipped
    r = _run({"passed": True, "gates": {"G1": "pass", "G2": "skipped", "G3": "pass", "G4": "pass", "G5": "skipped"}})
    assert r["allPass"] is False and r["cls"] == "wait"
    assert "PASS" not in r["text"]
    assert "G2 skipped" in r["text"] and "G5 skipped" in r["text"] and "G1·G3·G4 pass" in r["text"]
    assert "PASS" not in r["short"] and r["short"] == "Chấp nhận · G2, G5 skipped"


def test_blocked_and_disabled_gates():
    assert _run({"passed": False, "gates": {"G1": "fail"}})["cls"] == "fail"
    r = _run({"passed": True, "gates": {"G1": "pass", "G2": "off", "G3": "pass", "G4": "na", "G5": "pass"}})
    assert r == {"text": "G1·G3·G5 PASS", "short": "G1·G3·G5 PASS", "cls": "pass", "allPass": True}
    assert _run({"passed": True, "gates": {}})["allPass"] is False
    assert _run(None) is None


def test_no_hardcoded_pass_label_outside_gate_label():
    src = INDEX.read_text(encoding="utf-8")
    rest = src.replace(_gate_label_src(), "")
    assert "Gate G1–G5 PASS" not in rest and '"G1–G5 PASS"' not in rest
