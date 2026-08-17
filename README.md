# SFT-Data-Auditor

[![CI](https://github.com/Lixiang878/SFT-Data-Auditor/actions/workflows/ci.yml/badge.svg)](https://github.com/Lixiang878/SFT-Data-Auditor/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)
![License](https://img.shields.io/badge/license-MIT-yellow.svg)
![Deps](https://img.shields.io/badge/dependencies-zero-brightgreen.svg)

Audit LLM SFT training data: structural, quality, and safety rules with
attributed Bad Case reports.

[English](#english) · [中文](#中文)

---

<a id="english"></a>
## English

During my internship on Baidu's foundation-model team, part of the job was
to review SFT training samples -- tens of thousands of them -- before they
fed into training. Much of that review was rule-based: empty fields, leaked
PII, prompt contamination, near-duplicates, canned refusals copied into the
response. The work was necessary but repetitive; this package is my answer
to "what would a portable version of that review pipeline look like".

### What it does

A pluggable rule engine inspects each `{query, response, thought}` sample and
emits a Finding with a rule name, severity, and human-readable reason. The
report aggregates by rule and surfaces the *top issue* -- answering "what is
the single biggest data-quality problem right now".

Built-in rules:

| rule | catches |
|------|---------|
| `structure` | empty query/response, query identical to response |
| `length` | too-short / too-long query or response (token-proxy) |
| `pii` | email, phone number, id-number patterns |
| `prompt_leak` | canned AI phrases, verbatim query copy in response |
| `near_duplicate` | token-Jaccard near-duplicate queries |

### Offline demo

```bash
pip install -e .        # zero core deps -- stdlib only
python -m sft_auditor demo --n 50
```

```
samples: 50  clean: 33  flagged: 17  findings: 28
by rule:
  structure          9
  length             9
  prompt_leak        6
  pii                4
top issue: structure
```

### Audit a real file

```bash
python -m sft_auditor audit data/train.jsonl --out report.json
```

Accepts `{query, response, thought}` or `{instruction, input, output}`
shapes; tolerant of missing fields.

### Extending

```python
from sft_auditor.rules import audit
from sft_auditor.models import Finding, Sample

class MyRule:
    name = "my_rule"
    def check(self, sample: Sample) -> list[Finding]:
        return [Finding(sample.id, self.name, "warn", "reason")]

report = audit(samples, rules=[..., MyRule()])
```

---

<a id="中文"></a>
## 中文

在百度大模型部实习期间，训练数据审核是工作的一部分——数万条 SFT 样本
在喂入训练前需要逐条审查。大量审核是基于规则的：空字段、隐私泄露、
prompt 污染、近似重复、response 中照抄模板拒绝话术。这些工作必要但重复；
这个包就是我对"那次审核流水线的可移植版本应该怎么写"的回答。

### 功能

可插拔规则引擎逐条检查 `{query, response, thought}` sample，输出包含
规则名、严重级、可读原因的 Finding。报告按规则聚合，并指出**头号问题**
——回答"当前最突出的数据质量问题是什么"。

内置规则：

| 规则 | 检出内容 |
|------|---------|
| `structure` | 空 query/response、query 与 response 相同 |
| `length` | query/response 过短或过长（token 代理计数） |
| `pii` | 邮箱、手机号、身份证号模式 |
| `prompt_leak` | AI 模板话术、response 照抄 query |
| `near_duplicate` | token-Jaccard 近似重复 query |

### 离线演示

```bash
pip install -e .        # 零核心依赖，纯标准库
python -m sft_auditor demo --n 50
```

```
samples: 50  clean: 33  flagged: 17  findings: 28
by rule:
  structure          9
  length             9
  prompt_leak        6
  pii                4
top issue: structure
```

### 审核真实文件

```bash
python -m sft_auditor audit data/train.jsonl --out report.json
```

兼容 `{query, response, thought}` 或 `{instruction, input, output}` 格式，
容错缺失字段。

### 扩展

```python
from sft_auditor.rules import audit
from sft_auditor.models import Finding, Sample

class MyRule:
    name = "my_rule"
    def check(self, sample: Sample) -> list[Finding]:
        return [Finding(sample.id, self.name, "warn", "原因")]

report = audit(samples, rules=[..., MyRule()])
```
