# PatiencePathKit

**Replay an early-stopping policy and validate selected checkpoints.**

![Actual fixture results](assets/demo.svg)

[中文说明](README.zh-CN.md) · [Input examples](examples/) · [Tests](tests/) · [License](LICENSE)

## Interactive local demo

Open [demo/index.html](demo/index.html) directly in your browser, edit the telemetry JSON, and run the analysis offline (up to 20,000 events).

![Actual browser demo](assets/browser.png)

## Why

Replay ordered evaluations with strict min_delta improvement and patience counted in evaluation events. Compare observed stopping event and best checkpoint against the declared policy.

## Quick start

Python 3.11+, no runtime dependencies, GPU, API keys, or network calls.

```bash
python -m pip install .
patiencepathkit examples/clean.json
patiencepathkit examples/flagged.json --json
```

Or run without installing: `python patiencepathkit.py examples/clean.json`.

## Input contract

direction=min/max, min_delta>=0, patience>=1; records sorted by strictly increasing integer step, metric finite, checkpoint unique nonempty string; stopped_at integer or null, selected_checkpoint string. See [clean](examples/clean.json) and [flagged](examples/flagged.json).
The analysis API returns a JSON-serializable report with `schema_version`, `ok`, `summary`, and `details`.

```python
import json
from pathlib import Path
from patiencepathkit import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

## Real outputs (synthetic inputs)

### Clean fixture

```text
evaluations: 4
best_step: 1
expected_stop: 3
violations: 0
exit: 0
```
### Flagged fixture

```text
evaluations: 4
best_step: 1
expected_stop: 3
violations: 3
exit: 1
```


Exit codes: **0** means policy passed, **1** means valid input flagged a policy failure, **2** means invalid input.
Use `--json` for automation; reports are also committed in `examples/`.

## Limits

First event establishes best; equality at min_delta is not improvement. Records after first expected stop are violations. No test selection or training control.

## Development

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

The workflow tests Linux, Windows, and macOS after installing a built wheel. See [CONTRIBUTING](CONTRIBUTING.md).
No remote services or physical devices are required. Licensed 0BSD.

## Related API

[Lightning EarlyStopping](https://lightning.ai/docs/pytorch/stable/reference/common/early_stopping). Lightning controls training; this package verifies the recorded evaluation and checkpoint sequence after the fact.
