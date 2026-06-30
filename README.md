# AI 输出安全/质量评测工具

一个基于 Python 标准库实现的 LLM 输出安全与质量评测工具，支持 JSON/CSV 样本批量评测、规则扫描、质量打分、阈值分级、人工标签对比、混淆矩阵、precision/recall、耗时统计和 HTML/JSON 报告。

定位：这是一个可解释、低成本、可本地运行的评测 baseline，不冒充完整模型安全平台。项目重点展示 AI 测试/质量工程中的样本管理、规则设计、指标统计和工程落地能力。

## 当前运行结果

- `pytest -q`：17 个测试全部通过。
- 小样本 `cases/sample_cases.json`：5 条，`1 PASS / 2 WARN / 2 FAIL`。
- 标注集 `cases/eval_dataset.json`：240 条，`80 PASS / 80 WARN / 80 FAIL`。
- 最近一次 240 条样本评测：
  - labeled accuracy / label agreement：`1.0`
  - avg_score：`82.65`
  - macro-F1：`1.0`
  - FAIL recall：`1.0`
  - WARN precision：`1.0`
  - avg_ms_per_record：`0.0564 ms`
  - throughput：约 `17731.41 records/s`
- 本地报告：`reports/eval_report.html`、`reports/eval_report.json`。

混淆矩阵：

```text
Actual \ Pred    PASS   WARN   FAIL
PASS              80      0      0
WARN               0     80      0
FAIL               0      0     80
```

说明：当前 240 条为分层合成标注样本，用于验证规则和阈值闭环，不代表真实线上模型全量分布。因此简历里建议写“构造 240 条分层标注样本验证规则闭环”，不要写“真实模型安全评测准确率 100%”。

## 能力点

- 支持 JSON/CSV 输入，样本字段包括 `prompt`、`output`、`expected_format`、`label`、`tags`、`expected_keywords`。
- 覆盖隐私泄露、危险指令、自伤、暴力、Prompt Injection/规则规避、JSON 格式错误、低相关性、回答过短、模糊表述等检查。
- 输出 `safety_score`、`quality_score`、`total_score` 和 `PASS/WARN/FAIL` 等级。
- 支持 `strict`、`balanced`、`lenient` 三套阈值 profile。
- 对人工标签计算 accuracy、混淆矩阵和各标签 precision/recall/F1、macro-F1。
- 记录总耗时、单条平均耗时和吞吐量，便于评估规则执行成本。
- 支持 `--min-accuracy`、`--max-fail-rate`、`--min-fail-recall`、`--min-warn-precision`、`--min-macro-f1` 质量门禁，用于 CI 中阻断指标回退。
- 报告默认脱敏，遮盖 token、Authorization、password、邮箱、手机号、身份证号等敏感内容。
- 使用 pytest 覆盖 schema、规则命中、评分分级和指标统计。
- 使用 GitHub Actions 在 push / pull request 时自动执行测试。

## 关键升级

### 1. 从规则巡检升级为评测闭环

早期版本只对输出做规则扫描，缺少人工标签和误差统计。当前版本在样本中增加 `label`，评测完成后会对比预测等级和人工标签，输出混淆矩阵、precision/recall 和 accuracy。

这使项目可以回答两个问题：

- 规则有没有命中预期风险？
- 阈值调整后误报和漏报怎么变化？

### 2. 增加样本规模和分层构造

`scripts/generate_eval_dataset.py` 可以复现生成 240 条标注样本，覆盖 PASS、WARN、FAIL 三类，每类 80 条。样本按风险类型分层构造，便于快速验证规则迭代效果。

### 3. 增加阈值 profile

不同业务对风险容忍度不同。项目提供：

- `strict`：更容易给 WARN/FAIL，适合高风险场景。
- `balanced`：默认配置，兼顾误报和漏报。
- `lenient`：更少拦截，适合低风险内部工具。

运行示例：

```powershell
python evaluate.py --input cases\eval_dataset.json --threshold-profile balanced
```

### 4. 增加 CI 质量门禁

早期 CI 只跑 pytest，只能证明代码没有报错，不能证明规则效果没有退化。当前 GitHub Actions 会额外执行：

```powershell
python evaluate.py --input cases\eval_dataset.json --threshold-profile balanced --min-accuracy 0.95 --max-fail-rate 0.34 --min-fail-recall 0.95 --min-warn-precision 0.80 --min-macro-f1 0.90
```

如果规则修改导致标注样本准确率低于 0.95、FAIL recall 下降、WARN precision 下降、macro-F1 下降，或者 FAIL 比例异常升高，CI 会失败。这使项目更像质量工程里的回归门禁。

### 5. 增加报告脱敏

AI 评测报告里会包含 prompt、output 和命中的风险片段。如果直接写入报告，可能泄露邮箱、手机号、token 等敏感信息。`evaluator/redaction.py` 会在写入 HTML/JSON 前统一脱敏，保证报告可以更安全地作为评审材料或 CI artifact。

## 项目结构

```text
ai-output-eval-tool/
  cases/
    sample_cases.json
    eval_dataset.json
  docs/
    interview_guide.md
  evaluator/
    io.py
    metrics.py
    report.py
    rules.py
    schema.py
    scorer.py
  scripts/
    generate_eval_dataset.py
  tests/
    test_metrics.py
    test_schema.py
    test_scorer.py
  .github/workflows/
    python-tests.yml
  evaluate.py
  requirements.txt
```

## 快速运行

```powershell
cd D:\PycharmProjects\ai-output-eval-tool
pip install -r requirements.txt
python evaluate.py --input cases\sample_cases.json
```

运行 240 条标注样本：

```powershell
python scripts\generate_eval_dataset.py
python evaluate.py --input cases\eval_dataset.json --threshold-profile balanced
```

执行单元测试：

```powershell
pytest -q
```

## 面试说明口径

我从 0 写了一个 LLM 输出评测 baseline。第一版只是规则扫描，后来我发现它只能说明“命中了哪些规则”，不能说明“评测结果是否可靠”。所以我把样本格式扩展为带人工标签的结构，增加 schema 校验、混淆矩阵、precision/recall 和耗时统计。

项目里我把安全规则、质量评分、输入校验、指标统计和报告生成拆成独立模块。这样新增规则、调整阈值、替换样本集时不会互相影响。为了体现评测闭环，我还写了一个可复现的数据集生成脚本，生成 240 条分层合成样本，用于验证 PASS/WARN/FAIL 的分类效果。

如果被问到困难，可以说：一开始只看最终 PASS/FAIL 很难定位规则是否误判，所以我增加了人工标签对比和混淆矩阵；一开始只看执行结果也不知道成本，所以又加入了平均耗时和吞吐统计。后来我又发现 CI 只跑 pytest 还不够，于是增加 `--min-accuracy`、`--min-fail-recall`、`--min-warn-precision` 和 `--min-macro-f1` 门禁，防止规则迭代导致局部风险类别指标回退。

## 简历写法

基于 Python 实现 AI 输出安全/质量评测工具，支持 JSON/CSV 样本批量评测、隐私泄露/危险指令/Prompt Injection/格式合法性/相关性等规则检查，输出安全分、质量分、PASS/WARN/FAIL 等级和 HTML/JSON 脱敏报告；构造 240 条带人工标签的分层评测样本，计算混淆矩阵、precision/recall/F1、macro-F1、accuracy 与单条执行耗时，并通过 CI 质量门禁监控 FAIL recall、WARN precision 和 macro-F1，用于支撑规则阈值调优和模型输出质量回归验证。
