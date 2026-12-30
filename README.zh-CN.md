<div align="center">

<img src="assets/banner.zh-CN.svg" alt="PatiencePathKit · 早停指标方向、容忍度、等待计数和最佳检查点复盘" width="100%">

**按真实预热区间回放早停，复核选中的检查点。**

<img src="assets/badges.zh-CN.svg" alt="Python 3.11+，零运行依赖，版本 0.1.0，Ruff 0.17.8，0BSD" height="22">

[English](README.md) · **简体中文** · [持续集成](https://github.com/llwwx/PatiencePathKit/actions/workflows/ci.yml)

[快速开始](#快速开始) · [集成示例](#集成示例) · [输入与输出](#输入与输出) · [命令行参考](#命令行参考) · [开发验证](#开发验证)

</div>

**一分钟试跑** · Python 3.11+ · 在仓库根目录运行 · 只需标准库

训练把 `c1` 记为最佳检查点。若从第 2 步才开始监控，`c1` 还在预热期。第 2 步和第 3 步连续改善，第 3 步停止也不符合策略。

```bash
python patiencepathkit.py examples/warmup.json --json
```

[输入](examples/warmup.json) → [完整报告](examples/warmup.report.json)，`REVIEW`，退出码 `1`。

报告中的 `summary`

```json
{"evaluations":2,"best_step":3,"expected_stop":null,"violations":2,"warmup_evaluations":2}
```

## 耐心计数从哪里开始？

将 `monitor_from_step` 设为 0 到 10¹² 的整数。第一条步号达到或超过该值的记录建立基线。此前的记录仍需通过校验，并列入 `details.warmup_steps`，但不参与选优或耐心计数。至少要有一次有效监控。

本例应选择 `c3`，预期停止步为 `null`。即使评估间隔不等，耐心也按评估次数累计。持平、改善量恰好等于 `min_delta` 均消耗一次。省略该字段时从第一条开始监控。

在本地打开[交互示例](demo/index.html)，选择 **Warmup** 即可修改输入并重算。

## 为什么用 PatiencePathKit

- 平局错误重置耐心计数。
- 训练超过停止点。
- 选出的检查点落后于最佳分数。

<img src="assets/concept.zh-CN.svg" alt="通过与复核样例的字段对照 · violations" width="100%">

## 快速开始

下载仓库后，在浏览器中打开 [demo/index.html](demo/index.html)，可选择内置样例或直接修改输入。

在仓库根目录使用 **Python 3.11 或更高版本** 即可运行，只需标准库。

```bash
python patiencepathkit.py examples/clean.json
python -m pip install .
patiencepathkit examples/clean.json --json
```

下一条命令预期返回退出码 1。查看报告即可定位触发复核的原因。

```bash
patiencepathkit examples/flagged.json
```

<img src="assets/demo.zh-CN.svg" alt="PatiencePathKit 两组示例的终端输出及退出码 0 和 1" width="100%">

## 工作原理

按评估事件回放早停策略。只有改善量严格大于 `min_delta` 才重置计数。以评估次数累计耐心，再将预期停止步和最佳检查点与日志对照。

## 集成示例

### 只改一处，验证判定边界

在内存中修改通过检查的样例，观察判定如何改变。原文件保持不变。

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

预期摘要

```json
{
  "evaluations": 4,
  "best_step": 1,
  "expected_stop": 3,
  "violations": 1
}
```

### 持续集成检查

安装后可在流水线中运行通过样例并保存 JSON 报告。将输入路径换成自己的文件即可执行相同检查。

```bash
patiencepathkit examples/clean.json --json > report.json
```

## 输入与输出

`direction` 取 `min` 或 `max`，`min_delta` 非负，`patience` 是至少为 1 的整数。`records` 中的整数 `step` 须严格递增，`metric` 须为有限数，`checkpoint` 须为不重复的非空字符串。`stopped_at` 填停止步号或 `null`，`selected_checkpoint` 填选中的检查点名称。

下表列出 [clean.json](examples/clean.json) 和 [flagged.json](examples/flagged.json) 的字段。括号内为集合大小，横线表示该样例未提供此字段。

| 输入字段 | clean | flagged |
| --- | --- | --- |
| `direction` | `max` | `max` |
| `min_delta` | `0` | `0` |
| `patience` | `2` | `2` |
| `records` | 数组 (4) | 数组 (5) |
| `stopped_at` | `3` | `4` |
| `selected_checkpoint` | `c1` | `c4` |

报告包含版本 `schema_version`、布尔判定 `ok`、摘要 `summary` 和明细 `details`。以下为两份样例的实测摘要。

| 摘要字段 | clean | flagged |
| --- | --- | --- |
| `evaluations` | `4` | `4` |
| `best_step` | `1` | `1` |
| `expected_stop` | `3` | `3` |
| `violations` | `0` | `3` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## 命令行参考

```text
patiencepathkit [-h] [--version] [--json] input
```

使用 `--json` 输出结构化报告，`--version` 查看版本，`-h` 显示帮助。

| 退出码 | 含义 |
| ---: | --- |
| 0 | 输入通过了所配置的检查。 |
| 1 | 输入有效，检查结果需要复核。请查看 `details`。 |
| 2 | 命令或输入有误。请查看标准错误流后再试。 |

## 适用范围与限制

第一条纳入监控的记录建立基线。改善量恰好等于 `min_delta` 时仍消耗一次耐心。首次应当停止后出现的记录会触发复核。工具不控制训练，也不进行测试集选优。

## 相关接口

[Lightning EarlyStopping](https://lightning.ai/docs/pytorch/stable/reference/common/early_stopping) 在训练过程中控制早停。PatiencePathKit 在训练后回放评估与检查点记录，核对停止时机和选中的检查点。

## 开发验证

仓库的[工作流](.github/workflows/ci.yml)覆盖 Linux、Windows、macOS 和 Python 3.11、3.12。可在干净的环境中从仓库根目录用 Bash 复核。

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[测试](tests/) · [贡献指南](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

## 许可证

[Zero-Clause BSD (0BSD)](LICENSE)
