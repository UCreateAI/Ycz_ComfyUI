# Laya 快速决策模型实测

> 最近火了一种叫 **Laya** 的开源小模型——多语言、非自回归的 "System 1" 快速决策模型。我在 RTX 4090D 上实测：**30 毫秒回答一个问题，每秒能处理 30 多个判断**。更关键的是，它还能**快速微调**——中文表现不行？用大模型生成几百条数据，训练几分钟，模型行为就变了。这篇文章记录完整的实测过程。

---

## 写在前面：为什么 Agent 需要一种"快判断"模型？

先说一个背景：Agent 架构爆发之后，每个 Agent 每天要做出**成千上万次微小决策**——这个 Tool Call 合不合法？这个 Skill 相不相关？这条工单该路由给谁？

以前这些事要么用规则写死，要么直接丢给大模型判断。前者不灵活，后者又太贵太慢。

Laya 这类模型解决的就是这个中间地带：**高频、低成本、零幻觉的结构化判断**。

> **说人话就是**：大模型负责"慢思考"（规划、推理、生成），Laya 负责"快判断"（分类、打分、是/否）。AI 系统开始走向**快慢分工**——昂贵的大模型管规划，专门的决策模型管执行中的高频判断。

所以 Laya 火爆并不是因为"分类"这个技术本身有了革命，而是因为 Agent 架构的爆发，让"高频、低成本、低幻觉的判断"从一个"可有可无的优化项"，变成了一个**绕不开的基础设施**。

---

## Laya 是什么？能干什么？

Laya 目前主要处理三类**决策原语**：

| 原语 | 类型 | 说明 |
|------|------|------|
| **choice** | 选择 | 从多个选项中选一个（如：该工单归哪个部门） |
| **score** | 打分 | 在连续/离散量纲上打分（如：紧急程度 0~2） |
| **noul** | 是/否 | 输出"是"的概率（如：用户是否威胁取消） |

这三类原语几乎覆盖了所有结构化判断需求。核心适用领域包括：

1. 工单分诊与路由
2. 内容审核与安全防护
3. 销售线索评分与路由
4. 金融与风控判断
5. 邮件与文档相关性判断

**和传统分类器的本质区别**：过去的分类器只能做一件事（比如专门判断"是不是垃圾邮件"）。而 Laya 经过大模型时代的"洗礼"，能用**自然语言临时定义任意判断任务**——同一个模型，今天判断"Tool Call 是否合法"，明天判断"这个 Skill 是否相关"。

### 三个模型怎么选？

| 模型 | 骨干编码器 | 参数量 | 上下文 | 最佳适用场景 |
|------|-----------|--------|--------|-------------|
| `convaiinnovations/laya` | ModernBERT-large | 421M | 512 | 英文文本、护栏、邮件分诊 |
| `convaiinnovations/laya-multilingual` | mmBERT-base | 322M | 1024（最高 8k） | 100+ 种语言，速度约为前者 2.2 倍 |
| `convaiinnovations/laya-typed-decisions` | ModernBERT-large | 421M | 1024 | 四种 typed-decisions 工作流（准确率 0.766） |

---

## 实战：安装 + 第一次跑通

### 第一步：安装

```bash
pip install laya
```


### 第二步：写个测试程序

我写了个测试，同时测中文和英文的工单分诊场景：

```python
from laya import Router

def test_01():
    # 中文场景
    state = "你好，我们三月份被重复收费了。请今天退还重复收取的费用，否则我们将取消套餐。"
    questions = {
        "department": {
            "type": "choice",
            "instructions": "应该由哪个部门处理？",
            "criteria": {
                "billing": "发票、付款、退款",
                "technical": "程序缺陷、服务中断、系统错误",
                "other": "其他所有情况"
            }
        },
        "urgency": {
            "type": "score",
            "instructions": "这件事有多紧急？",
            "criteria": ["不紧急", "尽快处理", "阻塞"]
        },
        "churn_risk": {
            "type": "noul",
            "instructions": "用户是否威胁要取消或离开？"
        },
    }
    router = Router(preload=True)
    result = router.predict(state, questions)

    print("Chinese")
    print(result["answers"]["department"]["choice"])   # billing
    print(result["answers"]["urgency"])
    print(result["answers"]["churn_risk"]["noul"])     # 答案为"是"的概率
    print(result["routing"]["model"])                  # 路由使用的模型

    # 英文场景
    state = "Hi, we were billed twice for March. Please refund the duplicate today or we will cancel our plan."
    questions = {
        "department": {"type": "choice", "instructions": "Which department should handle this?",
                    "criteria": {"billing": "invoices, payments, refunds",
                                    "technical": "bugs, outages, system errors",
                                    "other": "everything else"}},
        "urgency": {"type": "score", "instructions": "How urgent is this?",
                    "criteria": ["not urgent", "soon", "blocking"]},
        "churn_risk": {"type": "noul", "instructions": "Does the user threaten to cancel or leave?"},
    }

    print("English")
    result = router.predict(state, questions)
    print(result["answers"]["department"]["choice"])  # billing
    print(result["answers"]["urgency"])
    print(result["answers"]["churn_risk"]["noul"])
    print(result["routing"]["model"])

if __name__ == "__main__":
    test_01()
```

启动程序时会自动下载模型：

```
config.json: 2.08kB [00:00, ?B/s]
tokenizer_config.json: 337B [00:00, 84.3kB/s]
tokenizer.json: 3.58MB [00:01, 3.25MB/s]
model.safetensors: 100%|██████████████████████████████████| 843M/843M [01:23, 9.68MB/s]
```

### 输出结果

```
Chinese
billing
{'type': 'score', 'score': 1.2937, 'legend': {'0': '不紧急', '1': '尽快处理', '2': '阻塞'}, 'probabilities': {'0': 0.0624, '1': 0.5816, '2': 0.356}, 'confidence': 0.2209, 'answer_confidence': 0.5816, 'action': {'act_probability': 1.0}}
0.0789
multilingual

English
billing
{'type': 'score', 'score': 1.7761, 'legend': {'0': 'not urgent', '1': 'soon', '2': 'blocking'}, 'probabilities': {'0': 0.0383, '1': 0.1472, '2': 0.8144}, 'confidence': 0.4773, 'answer_confidence': 0.8144, 'action': {'act_probability': 1.0}}
0.8754
english
```

### 第一个发现：中文不行 😂

对比一下同一个意思的中英文输入：

| 指标 | 中文 | 英文 |
|------|------|------|
| 部门判断 | billing ✅ | billing ✅ |
| 紧急程度得分 | 1.29（"尽快处理"概率 0.58） | 1.78（"阻塞"概率 0.81） |
| 用户威胁取消的概率 | **0.0789** | **0.8754** |

用户明明说了"请今天退还重复收取的费用，**否则我们将取消套餐**"——火气不小。英文模型判断"用户要离开"的概率是 0.8754，符合预期；中文模型只给了 **0.0789**（感觉用户不会离开 😂）。紧急程度的置信度也是英文的好些。

> **结论**：这种小模型目前还没有语言等价的泛化性，中文基本没法用 😂。我们期待一个中文底座专门优化的模型 😀。

### 性能数据：30ms 一个问题

我写了个程序统计类似问题的回答时间（RTX 4090D）：

| 语言 | 路由模型 | 冷启动 | 平均 | 中位数 | 最快 | 最慢 |
|------|---------|--------|------|--------|------|------|
| 英文 | english | 8813.9ms | 31.9ms | 32.0ms | 31.4ms | 32.2ms |
| 中文 | multilingual | 2674.9ms | 28.5ms | 28.1ms | 28.1ms | 29.1ms |

> **第一个感受**：30 毫秒一个判断，每秒 30 多个问题。对于 Agent 执行中的高频判断来说，这个速度完全够用——比调用一次大模型 API 快了几个数量级。

> **注意**：`laya-multilingual` 最多可读取 8192 个 token，但默认带 1024 token 的限制，会截断长文档。处理长文档时请传入 `max_len=8192`。

---

## 进阶：中文不行？快速微调救回来

中文表现不行，怎么办？Laya 支持**快速微调**。

### 微调数据格式

```json
{
  "state": "Hi, we were billed twice for March. Please refund the duplicate today or we will cancel our plan.",
  "questions": {
    "department": {
      "type": "choice",
      "instructions": "Which department should handle this?",
      "criteria": {
        "billing": "invoices, payments, refunds",
        "technical": "bugs, outages, system errors",
        "other": "everything else"
      }
    },
    "urgency": {
      "type": "score",
      "instructions": "How urgent is this?",
      "criteria": ["not urgent", "soon", "blocking"]
    },
    "churn_risk": {
      "type": "noul",
      "instructions": "Does the user threaten to cancel or leave?"
    }
  },
  "gold": {
    "department": {"type": "choice", "label": "billing", "confidence": 0.89},
    "urgency": {"type": "score", "score": 2.0, "confidence": 0.75},
    "churn_risk": {"type": "noul", "label": "true", "noul": 0.55, "confidence": 0.1}
  }
}
```

### 用大模型生成微调数据

这里我玩了个套路的组合：**用大模型生成小模型的微调数据和训练代码** 😀

在 opencode 里用免费的 MiMo-V2.6-Flash 模型（opencode 的免费额度），输入：

> "将现在有问题的中文情况整理，生成 150 条正确数据到 `ai_test\laya\data\*.json`，注意一定要中文数据，符合微调数据要求"

数据生成后，再输入：

> "实现本地微调 Laya AI 决策模型，python 程序，详细设计"

设计完成后，opencode 生成了完整的训练相关代码：

![opencode 生成的微调代码](images/image.webp)

### 实施微调 + 验证效果

训练只用了几分钟。微调完成后，用微调模型跑最初中文表现不佳的那个测试：

```python
from laya import Agent, Router
FT_DIR = str(Path(__file__).resolve().parent.parent / "models" / "laya-zh-ft")

if __name__ == "__main__":
    # router = Router(preload=True)
    router = Agent(FT_DIR)
    test_01(router)
```

输出：

```
Chinese
billing
{'type': 'score', 'score': 1.8867, 'legend': {'0': '不紧急', '1': '尽快处理', '2': '阻塞'}, 'probabilities': {'0': 0.0135, '1': 0.0863, '2': 0.9002}, 'confidence': 0.6684, 'answer_confidence': 0.9002, 'action': {'act_probability': 1.0}}
0.912

English
billing
{'type': 'score', 'score': 1.7394, 'legend': {'0': 'not urgent', '1': 'soon', '2': 'blocking'}, 'probabilities': {'0': 0.0238, '1': 0.2129, '2': 0.7632}, 'confidence': 0.4314, 'answer_confidence': 0.7632, 'action': {'act_probability': 1.0}}
0.804
```

### 微调前后对比

| 指标 | 微调前（中文） | 微调后（中文） |
|------|--------------|--------------|
| 紧急程度得分 | 1.29 | **1.89** |
| "阻塞"概率 | 0.356 | **0.900** |
| 用户威胁取消的概率 | 0.0789 | **0.912** |

微调后中文模型明显"自信"了：用户说"否则我们将取消套餐"，"是"的概率从 0.0789 直接拉到 **0.912**，和英文的表现基本对齐了。

> **过拟合吗？** 150 条数据微调后会不会过拟合？现在测试用例太少，感觉不出来。但有一点是确定的：**我们确实通过微调快速改变了模型的行为，而且训练只用了几分钟**。

---

## 实测总结：Laya 值不值得用？

### 优点

| 优点 | 说明 |
|------|------|
| **快** | 30ms 一个判断，每秒 30+ 问题，比大模型 API 快几个数量级 |
| **便宜** | 400M 参数级小模型，消费级显卡就能跑 |
| **灵活** | 自然语言定义判断任务，不用为每个任务训练新分类器 |
| **可微调** | 几百条数据 + 几分钟训练，就能改变模型行为 |
| **零幻觉** | 非自回归架构，输出结构化结果，不会"编造" |

### 不足

| 不足 | 说明 |
|------|------|
| **中文表现差** | 多语言模型中文泛化性不足，需要微调 |
| **上下文有限** | 默认 1024 token，长文档要手动传 `max_len=8192` |
| **只适合结构化判断** | choice/score/noul 三类原语，复杂推理还是得靠大模型 |
| **微调数据质量依赖大模型** | 目前微调数据还是要靠大模型生成 |

---

## 给你的建议

如果你想在 Agent 系统里引入"快判断"层，我的建议是：

| 建议 | 说明 |
|------|------|
| **明确快慢分工** | 规划、推理、生成 → 大模型；高频分类、打分、路由 → Laya 这类决策模型 |
| **中文场景必须微调** | 开箱即用的多语言模型中文不行，用大模型生成几百条数据微调一下 |
| **长文档记得传 max_len** | 默认 1024 token 会截断，处理长文档传 `max_len=8192` |
| **微调数据让大模型生成** | 用免费额度的大模型批量生成微调数据 + 训练代码，成本几乎为零 |
| **别指望它做大模型的事** | 它是"快判断"基础设施，不是通用模型，定位要摆正 |

---

## 总结：Agent 的"快思考"基础设施，真的来了

回到最开始的问题：**Agent 系统真的需要一种专门的"快判断"模型吗？**

> 答案是**需要**。当每个 Agent 每天要做出成千上万次微小决策时，用大模型来做这些事，在成本和速度上都不可持续。

这次实测让我看到了一个完整的闭环：**大模型生成微调数据 → 小模型快速微调 → 小模型承担高频判断 → 大模型专注规划**。AI 系统的"快慢分工"不再是概念，而是可以落地的工程实践。

**大模型管"想清楚"，小模型管"判断快"。快慢分工，才是 Agent 系统走向规模化的正解。**

---

## 参考资料

- [Laya 开源项目](https://huggingface.co/convaiinnovations/laya)
- [laya-multilingual 多语言模型](https://huggingface.co/convaiinnovations/laya-multilingual)
- [laya-typed-decisions 模型](https://huggingface.co/convaiinnovations/laya-typed-decisions)
