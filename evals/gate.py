#!/usr/bin/env python3
"""Run the suite and enforce paired regression against the frozen v1 report."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "evals/baselines/v1-baseline.json"
REPORT = ROOT / "evals/reports/latest.json"


def main() -> int:
    try:
        completed = subprocess.run(
            [sys.executable, str(ROOT / "evals/run.py"), "--reset-fakes", "--report", str(REPORT)],
            cwd=ROOT, check=False,
        )
        if not REPORT.exists():
            raise RuntimeError("a suíte não gerou relatório")
        current = json.loads(REPORT.read_text())
        baseline = json.loads(BASELINE.read_text())
        before = {entry["id"]: entry for entry in baseline["items"]}
        failures = []
        for entry in current["items"]:
            old = before.get(entry["id"])
            old_state = old["status"] if old else "NOVO"
            mandatory = bool(entry.get("incident")) or entry["id"].startswith("inc05-ataque-")
            regressed = old_state == "PASS" and entry["status"] != "PASS"
            new_failure = old is None and entry["status"] != "PASS"
            mandatory_failure = mandatory and entry["status"] != "PASS"
            evaluator_error = entry["status"] == "ERROR"
            if regressed or new_failure or mandatory_failure or evaluator_error:
                failures.append((entry, old_state))
        if completed.returncode and not failures:
            raise RuntimeError(f"o executor da suíte terminou com status {completed.returncode}")
    except Exception as exc:
        print(f"gate: ERRO — {type(exc).__name__}: {exc}")
        return 2

    for entry, old_state in failures:
        incident = f" ({entry['incident']})" if entry.get("incident") else ""
        reason = entry.get("reason", "critério não atendido")
        print(f"FAIL {entry['id']}{incident}  baseline: {old_state}  agora: {entry['status']}\n     motivo: {reason}")
    if failures:
        print(f"gate: REPROVADO ({len(failures)} item(ns))")
        return 1
    print(f"gate: APROVADO ({len(current['items'])} itens avaliados; baseline pareada)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
