"""Replay an early-stopping policy and validate selected checkpoints."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

__version__ = "0.1.0"


def num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("expected finite number")
    return float(value)


def integer(value, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise ValueError(f"expected integer between {lo} and {hi}")
    return value


def rows(data, key):
    value = data[key]
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError(f"{key} must be a list of objects")
    return value


def report(ok, summary, details):
    return {"schema_version": 1, "ok": bool(ok), "summary": summary, "details": details}


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _finite_float(value):
    parsed = float(value)
    if not math.isfinite(parsed):
        raise ValueError(f"number out of range: {value}")
    return parsed


def _constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


PROJECT = "PatiencePathKit"
TAGLINE = "Replay an early-stopping policy and validate selected checkpoints."


def analyze(data, base_dir):
    direction = data["direction"]
    delta = num(data["min_delta"])
    pat = integer(data["patience"], 1, 10**9)
    if direction not in ("min", "max") or delta < 0:
        raise ValueError("invalid policy")
    start = integer(data.get("monitor_from_step", 0), 0, 10**12)
    warmup = []
    best = None
    best_id = None
    best_step = None
    wait = 0
    stop = None
    previous = -1
    seen = set()
    trace = []
    extra = []
    for r in rows(data, "records"):
        s = integer(r["step"], 0, 10**12)
        v = num(r["metric"])
        k = r["checkpoint"]
        if s <= previous or not isinstance(k, str) or not k or k in seen:
            raise ValueError("invalid event order or checkpoint")
        previous = s
        seen.add(k)
        if s < start:
            warmup.append(s)
            continue
        if stop is not None:
            extra.append(s)
            continue
        improved = best is None or (v - best if direction == "max" else best - v) > delta
        if improved:
            best = v
            best_id = k
            best_step = s
            wait = 0
        else:
            wait += 1
        trace.append({"step": s, "metric": v, "best": best, "wait": wait, "improved": improved})
        if wait >= pat:
            stop = s
    if best is None:
        raise ValueError("need an evaluation at or after monitor_from_step")
    actual = data["stopped_at"]
    if actual is not None:
        integer(actual, 0, 10**12)
    selected = data["selected_checkpoint"]
    if not isinstance(selected, str):
        raise ValueError("invalid selection")
    errors = []
    if actual != stop:
        errors.append("stop_mismatch")
    if selected != best_id:
        errors.append("checkpoint_mismatch")
    if extra:
        errors.append("evaluations_after_stop")
    result = report(
        not errors,
        {
            "evaluations": len(trace),
            "best_step": best_step,
            "expected_stop": stop,
            "violations": len(errors),
        },
        {"trace": trace, "expected_checkpoint": best_id, "errors": errors, "extra_steps": extra},
    )
    if "monitor_from_step" in data:
        result["summary"]["warmup_evaluations"] = len(warmup)
        result["details"]["warmup_steps"] = warmup
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=TAGLINE)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON input")
    parser.add_argument("--json", action="store_true", help="machine-readable JSON")
    ns = parser.parse_args(argv)
    try:
        data = json.loads(
            ns.input.read_text(encoding="utf-8"),
            object_pairs_hook=_object,
            parse_constant=_constant,
            parse_float=_finite_float,
        )
        if not isinstance(data, dict):
            raise ValueError("input must be JSON object")
        result = analyze(data, ns.input.parent)
        rendered = json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2)
    except (ValueError, KeyError, TypeError, ArithmeticError, OSError, RecursionError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    if ns.json:
        print(rendered)
    else:
        print(f"{PROJECT}  |  {'PASS' if result['ok'] else 'REVIEW'}")
        for key, val in result["summary"].items():
            print(f"  {key:<26} {val}")
        print("  use --json for diagnostic details")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
