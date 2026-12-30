<div align="center">

<img src="assets/banner.svg" alt="PatiencePathKit · Replay an early-stopping policy and validate selected checkpoints." width="100%">

**Replay checkpoint selection after a warmup period.**

<img src="assets/badges.svg" alt="Python 3.11+, no dependencies, v0.1.0, Ruff 0.17.8, 0BSD" height="22">

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/PatiencePathKit/actions/workflows/ci.yml)

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

</div>

**One-minute check** · Python 3.11+ · Run from the checkout · Standard library only

Training recorded `c1` as the best checkpoint. If monitoring starts at step 2, that checkpoint is ineligible. Steps 2 and 3 improve in sequence, so stopping at step 3 is also a mismatch.

```bash
python patiencepathkit.py examples/warmup.json --json
```

[Input](examples/warmup.json) → [Full report](examples/warmup.report.json) · `REVIEW` · exit `1`.

Reported `summary`

```json
{"evaluations":2,"best_step":3,"expected_stop":null,"violations":2,"warmup_evaluations":2}
```

## Where does the patience counter start?

Set `monitor_from_step` to an integer from 0 through 10¹². The first logged step at or above it establishes the baseline. Earlier steps still undergo validation and appear in `details.warmup_steps`, but cannot select a checkpoint or consume patience. At least one monitored evaluation must remain.

This example expects checkpoint `c3` and a null stop step. Patience counts evaluation events, even for sparse logs. Ties and improvements exactly equal to `min_delta` consume one event. Omit the field to monitor from the beginning.

Open the [interactive demo](demo/index.html) locally and select **Warmup** to edit and rerun this case.

## Why PatiencePathKit?

- A tie resets patience.
- Training runs past the stop point.
- The selected checkpoint trails the best score.

<img src="assets/concept.svg" alt="Compare clean and flagged examples · violations" width="100%">

## Quick start

Open [demo/index.html](demo/index.html) locally in your browser. Select either fixture or edit the input.

Run the script directly from the checkout with **Python 3.11+**. The runtime uses only the standard library.

```bash
python patiencepathkit.py examples/clean.json
python -m pip install .
patiencepathkit examples/clean.json --json
```

The next command intentionally exits with code 1. Inspect the report to see why the example needs review.

```bash
patiencepathkit examples/flagged.json
```

<img src="assets/demo.svg" alt="PatiencePathKit terminal output for both fixtures, exit codes 0 and 1" width="100%">

## How it works

Replay ordered evaluations with strict min_delta improvement and patience counted in evaluation events. Compare observed stopping event and best checkpoint against the declared policy.

## Integration

### A single change that triggers review

Modify the passing example in memory. The original file stays intact.

```python
import json
from pathlib import Path
from patiencepathkit import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["selected_checkpoint"] = "c0"
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

Expected summary

```json
{
  "evaluations": 4,
  "best_step": 1,
  "expected_stop": 3,
  "violations": 1
}
```

### CI check

After installation, use a passing fixture for the job and save the JSON for inspection. Replace the path with your input to enforce the same check.

```bash
patiencepathkit examples/clean.json --json > report.json
```

## Input and output

direction=min/max, min_delta>=0, patience>=1; records sorted by strictly increasing integer step, metric finite, checkpoint unique nonempty string; stopped_at integer or null, selected_checkpoint string.

The table describes [clean.json](examples/clean.json) and [flagged.json](examples/flagged.json). Counts in parentheses give collection sizes. A dash marks an omitted field.

| Input field | clean | flagged |
| --- | --- | --- |
| `direction` | `max` | `max` |
| `min_delta` | `0` | `0` |
| `patience` | `2` | `2` |
| `records` | array (4) | array (5) |
| `stopped_at` | `3` | `4` |
| `selected_checkpoint` | `c1` | `c4` |

The report contains `schema_version`, a boolean `ok`, measures in `summary` and supporting evidence in `details`.

| Summary field | clean | flagged |
| --- | --- | --- |
| `evaluations` | `4` | `4` |
| `best_step` | `1` | `1` |
| `expected_stop` | `3` | `3` |
| `violations` | `0` | `3` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## CLI reference

```text
patiencepathkit [-h] [--version] [--json] input
```

Use `--json` for structured output, `--version` for the installed version and `-h` for help.

| Exit | Meaning |
| ---: | --- |
| 0 | The input passed the configured check. |
| 1 | A valid input needs review. Inspect `details`. |
| 2 | Usage or input error. Read stderr before retrying. |

## Scope and limits

The first monitored evaluation establishes the baseline. A gain equal to `min_delta` consumes patience. Records after the first expected stop are violations. The audit neither controls training nor selects on test data.

## Related API

[Lightning EarlyStopping](https://lightning.ai/docs/pytorch/stable/reference/common/early_stopping). Lightning controls training; this package verifies the recorded evaluation and checkpoint sequence after the fact.

## Development

The [workflow](.github/workflows/ci.yml) checks Python 3.11 and 3.12 on Linux, Windows and macOS. In a fresh environment, run these commands from the repository root in Bash.

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[Tests](tests/) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

[Zero-Clause BSD (0BSD)](LICENSE)
