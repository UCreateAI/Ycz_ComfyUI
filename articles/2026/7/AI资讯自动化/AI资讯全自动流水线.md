# AI 资讯全自动流水线

> 曾经每天手动找 AI 文章、改写、排版、发布，忙得不可开交。现在脚本一开，人去忙别的，一段时间后回来，草稿箱里已经整整齐齐排好了几十篇资讯——而且文风统一，完全符合我的要求。

---

## 写在前面：公众号运营，最头疼的是什么？

事情是这样的。

我运营了另外一个公众号（不是本号，本号是实战，需要我亲自操刀😂），内容方向很明确：聚焦 **消费级 AI、本地部署 AI、平民化 AI 应用的资讯相关**——比如开源项目搜集、热门 AI 产品、AI 行业新闻等。

方向清晰了，但执行起来却是个大工程。**找素材、读文章、理解消化、二次创作、排版、发布**——这一套流程走下来，一篇文章至少得花上几小时。

如果坚持日更，一个月下来，光是找素材和排版就要消耗大量精力。更别提还要保证每篇文章风格统一、排版美观了。

于是我想：**能不能把整个流程自动化？**

不是那种"半自动"——人工找素材，脚本辅助排版。而是真正的全自动：从搜索 AI 资讯网站，到下载文章，到用 LLM 二次创作改写，再到 HTML 排版，最后直接发布到微信公众号草稿箱。

我只需要打开草稿箱，看看哪些文章能用，稍作修改，再决定是否发布。

---

## 折腾之路：从 调用 Agent 框架到纯 Python 脚本

### 第一版：用python调用Hermes Agent的api（慢到怀疑人生）

最开始，我想当然地选择了 Hermes Agent 的 Python API 来实现。思路很清晰——让 AI Agent 去探索 AI 资讯网站，把结果存到 `ai_site.json`，然后一步步完成后续流程。

代码大概是这样的：

```python
from run_agent import AIAgent

agent = AIAgent(
    model="Qwen3.6-27B-MTP-Q4_K_M",
    quiet_mode=True,
)

# 第一轮：探索网站
result1 = agent.run_conversation("探索 AI 资讯网站，把结果存到 ai_site.json")
history = result1["messages"]

# 第二轮：解析链接
result2 = agent.run_conversation(
    "根据 ai_site.json，访问尽可能多的网站，解析链接列表到 web_index.json",
    conversation_history=history,
)
...
print(result2["final_response"])
```

看着挺合理，对吧？问题出在执行效率上——**太慢了**。

| 尝试方案 | 体验 | 结果 |
|----------|------|------|
| Hermes Agent 多轮对话 | 每一步都要等 LLM 推理，而且 Agent 太"聪明"，探索网站时反复思考，完成 100 篇文章的采集、下载、改写、排版可能要几个小时 | ❌ 放弃 |

用 Agent 框架做这种事，就像用挖掘机去挖一条排水沟——不是不能用，而是大材小用，效率还低（关键是特别费 token）。

### 第二版：纯 Python 脚本（柳暗花明）

后来我想通了一件事：**这个流程不需要 Agent 的"智能决策"，它需要的是"稳定执行"。**

每一步该做什么，我比 LLM 清楚得多。LLM 只需要在关键环节发挥作用——比如判断"这篇文章跟我的公众号定位是否相关"，或者"用我的风格改写这篇文章"。其余的工作，Python 脚本完全可以胜任。

最终方案：**Python 脚本直接调用 llama.cpp 的 OpenAI 兼容 API + 微信公众号 API**，不经过任何 Agent 框架。

回归传统路径，而传统路径并没有被淘汰——反而在这种场景下更加高效。😀

---

## 最终方案：五步流水线

整个流程拆成五个步骤，每一步都有明确的输入和输出，并且支持断点续传：

```
产出/文章号/本地AI派/YYYY_MM_DD/task_id/
├── web_index/                    # 步骤1产出
│   ├── web_index_raw.json        # 原始采集结果
│   ├── web_index_sorted.json     # LLM 排序后
│   └── web_index_selected.json   # LLM 筛选后（最相关的100条）
├── web_detail/                   # 步骤2产出：原始 HTML
├── web_detail_md/                # 步骤2产出：html2text 提取的 Markdown
├── ai_styled/                    # 步骤3产出：LLM 风格改写后的 Markdown
├── ai_styled_detail_html/        # 步骤4产出：排版后的 HTML
└── wechat_draft/                 # 步骤5产出：发布报告
```

### 步骤一：资讯采集

这一步的核心任务是：**从大量 AI 资讯网站中，筛选出与公众号定位最相关的内容。**

具体流程如下：

1. 从 `focus_keywords.md` 读取我的关注方向关键词（消费级 AI、本地部署 AI、平民化 AI 应用）
2. 用 Chrome CDP 爬取 AI 资讯网站，采集链接列表
3. **LLM 排序**：按相关度从高到低排序，中文内容优先
4. **LLM 筛选**：从排序后的前 600 条中，精选出最相关的 100 条

这里 LLM 的调用非常简单直接：

```python
# 链接排序
result = llm_ask("排序助手", sort_prompt, max_tokens=10240, temperature=0.1)

# 链接筛选
result = llm_ask("筛选助手", select_prompt, max_tokens=10240, temperature=0.1)
```

`temperature=0.1` 是为了让输出更加确定和稳定——排序和筛选不需要创意，需要的是准确判断。

### 步骤二：文章下载与内容提取

拿到精选的链接列表后，开始批量下载文章内容：

1. 用 Chrome CDP 下载每篇文章的完整 HTML（能够处理 JS 动态渲染的页面）
2. 使用 **html2text** 批量将 HTML 转换为 Markdown 格式
3. 并发处理：`ThreadPoolExecutor`，最多 4 个线程同时下载
4. 容错机制：如果 html2text 转换失败，自动切换到 HTMLParser 纯文本提取作为兜底方案
5. 过滤机制：HTML 小于 200 字符或正文小于 100 字符的文章直接跳过

这一步完全是机械性的批量操作，不需要 LLM 参与，Python 脚本跑得飞快。

### 步骤三：风格迁移与二次创作改写

这是整个流水线中**最核心的 LLM 环节**。

每篇文章都需要按照我公众号的风格重新改写。具体做法：

1. 读取 `style_guidelines.md` 风格指南（提前写好，定义了我的文风、语气、排版习惯）
2. 对每篇 Markdown 文章，构造 Prompt：原始文章内容 + 风格指南 → 发送给 LLM 进行改写
3. 解析输出结果：第一行为新标题，后续内容为 Markdown 正文

```python
# 风格改写
result = llm_ask("系统提示（含风格指南）", prompt, max_tokens=4096)
```

这里 `temperature` 默认设为 0.3，给 LLM 一定的自由度，让改写不那么死板生硬。

> **关于风格指南**：这是整个系统能否跑好的关键所在。如果风格指南写得模糊笼统，改写出来的文章就会千奇百怪、质量参差不齐。我花了不少时间反复打磨这个文件，确保 LLM 能够准确理解"我的风格"到底是什么。

### 步骤四：HTML 排版

改写好的 Markdown 需要转换成微信公众号能够识别的 HTML 格式。

对每篇改写后的 Markdown 文件，调用 `parse_md_to_html` 函数转换为完整的 HTML 页面。生成的 HTML 包含：

- **内联 CSS 样式**（微信公众号不支持外部 CSS 文件引用）
- **合理的排版结构**（标题、段落、引用、代码块等元素的样式定义）
- **适配手机屏幕的响应式布局**

### 步骤五：发布到微信公众号草稿箱

最后一步，将排版好的 HTML 文章推送到微信公众号：

```
1. load_config()                    → 检查微信配置信息
2. 读取 HTML 文件                   → 提取正文内容
3. 上传本地图片到微信 CDN           → 替换 <img src> 为微信图片链接
4. CSS 清洗 + 添加块级样式          → 微信兼容性处理
5. 提取标题                         → 截取前 64 个字符
6. 上传封面图                       → 获取 media_id
7. 创建草稿                         → 调用 draft/add API
```

| API 端点 | 用途 | 适用场景 |
|----------|------|----------|
| `draft/add` | 创建草稿 | 已认证公众号 |

全部文章发布完成后，系统会生成一份 `publish_report.md` 报告，统计成功和失败的数量。

---

## 技术架构总览

| 组件 | 技术选型 | 说明 |
|------|----------|------|
| **本地 LLM** | llama.cpp + Qwen3.6-27B-Q4_K_M | OpenAI 兼容 API，本地推理 |
| **网页采集** | Chrome CDP | 支持 JS 渲染页面 |
| **HTML 解析** | html2text + HTMLParser | 双引擎容错机制 |
| **微信 API** | 微信公众号 HTTP API | draft/add 接口 |
| **并发处理** | ThreadPoolExecutor | 4 线程并发下载 |
| **状态管理** | JSON 状态文件 | 支持断点续传 |

### LLM 调用入口

整个系统只通过一个函数调用本地 LLM，简洁明了：

```python
LLAMA_BASE = "http://127.0.0.1:8080"
LLAMA_API = f"{LLAMA_BASE}/v1/chat/completions"
MODEL_NAME = "Qwen3.6-27B-MTP-Q4_K_M"

def llm_ask(system: str, user: str, max_tokens=2048, temperature=0.3) -> str:
    return llm_chat([
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ], max_tokens, temperature)
```

简洁、直接，没有多余的抽象层。

---

## 断点续传：不怕中途崩溃

这条流水线跑完全程需要一定的时间——尤其是 LLM 改写环节，100 篇文章逐篇推理，耗时较长。如果中途网络断了或者程序崩溃了怎么办？

系统支持**断点续传**功能：

```bash
# 从步骤 3（风格改写）继续
python ai_article_writer_local_ai_pai.py --resume-step 3

# 恢复指定任务
python ai_article_writer_local_ai_pai.py --task-id xxx --resume-step 2
```

每个步骤完成后，系统都会写入一个 JSON 状态文件，记录当前进度、输出文件和错误信息。下次运行时，自动跳过已完成的步骤，从断点处继续。

| 命令行参数 | 作用 |
|------------|------|
| `--resume-step N` | 从第 N 步（0-based）继续 |
| `--task-id xxx` | 恢复指定任务 |
| `--status-file path` | 指定状态文件路径 |
| `--wx-appid / --wx-appsecret` | 微信公众号配置 |

---

## 效果：草稿箱里的成果

跑完一轮之后，我的微信公众号草稿箱里整整齐齐地排列着一系列 AI 相关文章。我没有直接发布这些采集来的文章，而是先发布到草稿箱里查看效果：

![微信公众号草稿箱截图](images/image.webp)

这里面的文章，**全部是全自动采集、二次创作改写、排版、发布的**。我只需要：

1. 打开草稿箱
2. 浏览文章，挑出质量好的
3. 微调标题或内容（可选）
4. 人工二次创作修改后发布

从"每天花大半天找素材写文章"到"每天花 10 分钟挑文章发草稿"，这个变化还是挺大的。

---

## 给你的建议

如果你也想搭建类似的自动化内容流水线，我的建议如下：

| 建议 | 说明 |
|------|------|
| **别用 Agent 框架做流水线** | Agent 适合需要智能决策的场景，而流水线需要的是稳定执行，Python 脚本更合适 |
| **风格指南是关键** | 花时间打磨 `style_guidelines.md`，它决定了改写质量的上限 |
| **本地 LLM 足够用** | 27B 量化模型跑排序、筛选、改写，效果完全够用，还省了 API 费用 |
| **断点续传一定要做** | 100 篇文章的流水线跑一半崩了，没有断点续传真的会让人崩溃 |
| **先跑通最小闭环** | 先让 1 篇文章走完全流程，验证通了再考虑批量和并发 |

---

## 写在最后

这套系统的核心思路其实很简单：**把"找素材 → 二次创作改写 → 排版 → 发布草稿"这个人工流程，用代码和 LLM 串联起来。**

不需要复杂的 Agent 框架，也不需要昂贵的云端 API。一台本地显卡 + llama.cpp + 一个 Python 脚本，就够了。

> 写于第一批全自动文章成功采集并发布到微信公众号草稿箱之后。脚本在后台安静地跑着，llama.cpp 的推理速度稳定在 40 token/s 左右。一杯咖啡的功夫，草稿箱里就多了一批新文章。这就是我想要的效果。

---

## 参考资料

- [llama.cpp GitHub](https://github.com/ggml-org/llama.cpp) — 本地 LLM 推理，OpenAI 兼容 API
- [微信公众号开发者文档](https://developers.weixin.qq.com/doc/offiaccount/) — 草稿箱 API 接口文档
- [Chrome CDP Protocol](https://chromedevtools.github.io/devtools-protocol/) — 自动化网页采集
