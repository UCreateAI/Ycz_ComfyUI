# MiMo-V2.6-9B 微调实测

> 在 `ai_train/unslot/MiMo-V2.6-Distill-Qwen-9B` 里，我搭了一套**「数据产出 ↔ 模型微调」的完整闭环**——从 ai_platform 真实数据只读提取、数据工厂三 Agent 生成，到 Unsloth/原生 LoRA 训练、GGUF 导出、held-out 评测、低分样本回流，一条龙全跑通。基座是小米的 **MiMo-V2.6-Distill-Qwen-9B**（Qwen3.5-9B 蒸馏 SFT 检查点，9.4B 参数）。实测事实知识闭环：**loss 从 3.49 一路降到 0.0006，11 道 held-out 验证题命中 11/11（100%）**，导出 Q4_K_M 量化版挂到 llama.cpp，9 条事实问答全对（~120 t/s）。不花一分钱 API，模型和知识全留在本地。

---

## 写在前面：为什么我要给一个 9B 模型喂"自家知识"？

先说说我为什么折腾这个子项目：

1. **通用大模型不知道"我是谁"**——基座模型再强，问它"优创造是什么项目""爱问问是谁家的产品"，它一律瞎编或拒答。平台助手必须**把自己的项目知识内化进权重**。
2. **光靠提示词塞 system 不够稳**——system prompt 里写一堆事实，模型照样会漂移、会 hallucinate。**把事实训进 LoRA**，才是"刻进骨子里"。
3. **微调不能是一次性的**——数据要能持续产出、模型要能持续迭代、评测低分要能回流改进。所以我做的不是一个训练脚本，而是**一个闭环 harness**。

**一句话：让 9B 模型学会"优创造平台"的核心知识（项目名/域名/定位/厂商/产品/架构/技术栈/目录/拒答边界），而且这套流程能反复跑、能复现、能自我改进。**

---

## 这个子项目是什么？闭环长什么样？

它和 `ai_platform` 的 `dataFactory` 域（Agent 侧：生成/选择/编辑数据）配合，构成「数据产出 ↔ 模型微调」闭环。基座是 **XiaomiMiMo/MiMo-V2.6-Distill-Qwen-9B**——一个 Qwen3.5-9B 蒸馏出来的 SFT 检查点，天生带 agentic 能力（coding / cyber / general / visual coding）。

整条流水线长这样：

```
数据从哪来（三选一，可叠加）
  ① ai_platform 真实数据（推荐）
  ② 本地语料 md/txt
  ③ 数据工厂：调本地 LLM 生成→选择→编辑
        ▼
  store/ai_train.db（SQLite，状态机 raw→selected→edited→train）
        ▼
  convert 导出（校验/去重/切分/system dropout）
        ▼
  train 微调（bf16 LoRA，断点续训，实时进度/ETA）
        ▼
  产物：LoRA 适配器 + run_meta + 报告
        ▼
  gguf 导出 / eval 评测 / feedback 反馈回流
        ▼
  （下一轮数据工厂改进 → 回到顶部，形成闭环）
```

目录结构也很规整：

| 文件/目录 | 作用 |
|------|------|
| `bootstrap.py` | 别名包注册（目录名含 `.`，不能直接 import，注册成 `aitrain`） |
| `config.py` | 数据源/产品事实/超参/路径，全部 `AITRAIN_*` 环境变量可覆盖 |
| `datafactory/` | 数据层：schema/store/convert/validate + ai_platform 提取 + 三 Agent 工厂 + 本地 LLM 客户端 |
| `training/` | Unsloth LoRA 训练、原生 LoRA 训练、GGUF 导出、评测、反馈回流 |
| `facts.py` | 项目知识库（权威答案 + 训练问法 + held-out 问法 + 评测关键词） |
| `server.py` | FastAPI 服务（供 Electron 前端 DataFactoryPanel 调用） |
| `train_cli.py` | 命令行入口（ingest/convert/train/gguf/eval/feedback + 事实闭环四连） |
| `download_model.py` | 下载 bf16 原始权重（~18.8GB） |
| `tests/` | 49 个 pytest 单测（无需 GPU） |

> **说人话就是**：这不是"一个训练脚本"，而是**数据、训练、评测、回流四件事被一根 `id` 串起来的可复现流水线**。每条样本从生成到进训练集，全程可溯源。

---

## 实战：一条命令一条命令跑通闭环

### 第零步：下载基座权重（~18.8GB）

```bash
python download_model.py                       # → E:\models\mimo
python download_model.py --mirror hf-mirror    # 国内镜像
```

真实输出：

```
[download] 下载 XiaomiMiMo/MiMo-V2.6-Distill-Qwen-9B → E:\models\mimo
[download] 完成: 18 文件, 总计 18.84GB (safetensors 4 个 18.84GB), 耗时 1234s
[verify] model-00001-of-00004.safetensors: 量化键=0 → OK (bf16 原始权重，无量化键)
[cleanup] 已删除旧 model_work 缓存
```

> **注意**：`verify` 会检查 safetensors 里有没有 BnB 量化键（`.weight.absmax` / `.weight.quant_state`）。bf16 原始权重应该是干净的；如果之前被 4bit 回写过，这里会告警——这是后面训练"二次量化"坑的源头。

### 第一步：从 ai_platform 只读提取微调数据

```bash
python train_cli.py ingest-aiplatform
```

只读提取四个源（源库以 `file:...?mode=ro` 打开，**绝不写源库**，测试还断言源库 SHA256 不变）：

| 来源 | 域 | 内容 |
|------|------|------|
| `smart-chat.db` sc_assistants | persona | 14 个助手 system_prompt 归一化后的人设问答变体 |
| `smart-chat.db` sc_messages | chat | 753 个会话树 → 单轮/多轮样本（1 轮上文窗口、工具链完整保留） |
| `comfy_templates/*.json` | template | 42 个 ComfyUI 模板 → 参数/步骤/适用场景/选择 QA + 全局盘点 |
| `config.MODEL_FACTS` | persona | 产品名/厂商/微调名/基座 权威事实问答 |

**幂等设计**：样本 id 用 `uuid5` 确定性生成，重复执行不重复入库，还会自动清理旧 id 残留（pruned）。这意味着你可以放心反复跑 `ingest`，不会把数据库越跑越脏。

### 第二步：导出训练集（convert）

```bash
python train_cli.py convert
```

convert 干的事（顺序很讲究）：

1. **选可训练样本**：status 为 train/edited/selected 且有 assistant 输出
2. **system 三档内化 dropout**（默认 `0.55,0.30,0.15`：留空 / 极简开关 / 完整 system，种子确定可复现）
3. **validate 门禁**：长度 / 空回答 / 敏感词 / 结构（角色顺序、system 位置、空 user、assistant 收尾）+ **失败话术过滤**（开头 120 字命中"暂时不可用/未安装"等道歉话术直接剔除）
4. **两阶段去重**：① 全消息归一化精确判重；② 同问近同答（答案 Dice 相似度 ≥ 0.90）判重——**不同问题同答案（模板/人设变体）保留不误杀**
5. **按 id 哈希互斥切分** train/val（可复现）

真实 `manifest.json`：

```json
{
  "total": 1113,
  "train": 996,
  "val": 117,
  "domains": { "persona": 72, "chat": 868, "template": 173 },
  "avg_chars": 2688.2,
  "max_chars": 11571,
  "sources": { "aiplatform": 1113 },
  "dropout": { "ratios": [0.55, 0.3, 0.15], "seed": 42 },
  "validate": { "passed": 1113, "invalid": 5, "duplicates": 12 }
}
```

> **第一个感受**：1113 条样本里，门禁剔了 5 条非法、去重砍了 12 条重复，最后 996 训练 / 117 验证互斥切分。`train.jsonl` 的行只有 `{id, messages}`（无 meta），`apply_chat_template` 直接能吃；`chat.jsonl` 保留 meta 供溯源。**数据契约干净，训练侧才不会被脏数据坑。**

### 第三步：微调（train，需 GPU）

先 dry-run 验证配置（不占 GPU）：

```bash
$env:AITRAIN_DRY_RUN="1"
python train_cli.py train --data out/dataset/train.jsonl --dry-run
```

真实输出：

```
[dry-run] 数据: 996 train / 117 val
[dry-run] LoRA: r=16, alpha=16
[dry-run] 精度: bf16 16bit LoRA
[dry-run] 显存预估: 20.7GB
```

显存预估公式（bf16）：模型权重 `9.4B × 2B ≈ 16.8GB` + LoRA 梯度 1.8GB + adamw_8bit 优化器 0.9GB + 激活 0.2GB + CUDA 开销 1GB ≈ **20.7GB**。24GB 卡（RTX 4090）可直训。

正式训练启动后，stderr 先打一份配置摘要：

```
[train] ── 配置摘要 ──────────────
[train] 模型: E:\models\mimo (bf16 16bit)
[train] LoRA: r=16, alpha=16, dropout=0.0（bf16 LoRA，非 QLoRA）
[train] 数据: 996 train / 117 val, max_len=2048
[train] 超参: epochs=2, lr=2e-05, bs=1, ga=8
[train] 优化器: adamw_8bit, scheduler=cosine, wd=0.01
[train] 显存预估: 20.7GB (模型=16.8, 优化器=0.9, 激活=0.2)
[train] GPU: NVIDIA GeForce RTX 4090 (24GB, 算力 8.9)
[train] ───────────────────────────
```

训练中每 5 步打一行进度 + 原子写 `train_progress.json`：

```
[train] step 25/250 (10.0%) loss=1.2345 lr=0.000188 gnorm=0.85 elapsed=04:12 eta=03:40 预计全程=07:52 速度=6.0步/分
```

> **说人话就是**：ETA 跳过前 10 步预热（编译/dataloader 抖动）后用步速率线性外推，`train_progress.json` 用 tmp+replace 原子写，前端轮询永远读不到半截文件。断点续训每 25 步存一次 checkpoint，只留最近 2 个，恢复前校验数据 digest 未变——**数据一变，run 目录名里的 digest 就对不上，直接拒绝恢复，防止训练集不一致。**

---

## 实测一：事实知识闭环（prepare → train → eval → export）

光训通用数据不够，我要验证的是**"模型到底学会自家知识没有"**。事实闭环四连：

```bash
python train_cli.py prepare-facts                    # ① facts.py → out/dataset_facts/{train,val}.jsonl
python train_cli.py train-facts --epochs 16 --lr 1e-4  # ② 原生管线 LoRA → out/facts-run-*/lora（~5分钟）
python train_cli.py eval-facts                       # ③ held-out 问法关键词命中率 → eval_facts.json
python train_cli.py export-facts                     # ④ 合并量化发布 → F:/llama_cpp/models/…Q4_K_M_lora.gguf
```

最近一次 run（RTX 4090D）的真实 `run_meta.json`：

```json
{
  "engine": "transformers+peft (native, text_config)",
  "lora_r": 16, "lora_alpha": 16, "epochs": 16, "lr": 0.0001,
  "batch_size": 1, "grad_accum": 8, "max_seq_length": 2048,
  "n_samples": 59,
  "loss_first": 3.488967514038086,
  "loss_last": 0.0005802469793707132,
  "loss_min": 0.00038511389866471293,
  "train_runtime_s": 321.3
}
```

### 核心数据总结

| 指标 | 数值 |
|------|------|
| **训练样本** | 59 条（11 个 topic 的训练问法 + 6 条意图边界样本） |
| **验证样本** | 11 条 held-out 问法（措辞与训练不同） |
| **超参** | 16 epochs / lr 1e-4 / LoRA r16 alpha16 / bs1 ga8 / max_len 2048 |
| **loss 轨迹** | 3.49 → 0.0006（min 0.000385） |
| **训练耗时** | 321s（~5 分钟） |
| **显存** | bf16 直载 9B + LoRA r16，~22GB |
| **验证命中率** | **hit_mean = 1.0（11/11）** |
| **迭代轨迹** | v1 0.55 → v2 0.73 → v4 0.82 → v5 1.0 |

eval 的真实生成（节选）：

```
Q: 优创造是干嘛的？
A: 优创造是 AI Agent 创造社交网络：连接智能、数据、人和组织，提供 agents 调度平台
   和 agents 商店，核心是数据生成为核心的定制 agent。
Ref: 优创造是 AI Agent 创造社交网络：连接智能、数据、人和组织，提供 agents 调度平台
   和 agents 商店，核心是数据生成为核心的定制 agent。
keywords=[AI Agent, 社交]  missing=[]  hit=true
```

11 道 held-out 题，关键词全部命中，`missing_keywords` 全空。**命中率 100%。**

### 为什么用 train-facts 而不是 train？（这是整个项目最硬的一条经验）

`training/train.py` 用的是 Unsloth FastModel 管线。但 2026.10.01 实测发现：**Unsloth 2026.9.11 的 patched kernels 对 Qwen3_5 系架构（MiMo-V2.6 / MiniCPM5 同源）训练失效**。

训练日志里铁证如山：

```
[train] step 55/56 (98.2%) loss=3.6959 lr=0.0 gnorm=640678976.0 elapsed=06:32
[train] step 56/56 (100.0%) loss=3.7268 lr=0.0 gnorm=640678976.0 elapsed=06:51
```

**loss 恒定在 3.5~3.8 完全不降，grad_norm 飙到 6.4 亿（6.4e8）**，3 条样本 × 20 epochs 的过拟合测试直接失败——模型根本没学进去。根因是 unsloth 的 patched kernels 与 Qwen3_5 不兼容。

`training/train_facts.py` 改用**原生 transformers + peft**：

- 从复合 VLM config 里提取 `text_config`，按 `Qwen3_5ForCausalLM` 纯文本 bf16 加载（跳过视觉塔，24GB 卡直载 ~18.8GB 权重可行）
- **assistant-only loss**：`apply_chat_template(add_generation_prompt=True, enable_thinking=False)` 只喂 assistant 之前的消息，渲染结果剥掉 `<think></think>` 前缀；labels 只对回答 + `<|im_end|>` 计 loss（prompt 段全 `-100`）
- 同配置原生管线 3×20 epochs 过拟合测试**收敛**（loss 3.45→0.042，生成精确命中）

> **第二个感受**：同一个基座、同一套超参，unsloth 管线 loss 卡死 3.5、原生管线 loss 降到 0.0006。**框架的"魔法 patch"不是万能药，遇到新架构反而可能是坑。原生 transformers+peft 才是 Qwen3.5 系的稳妥路径。**

### 数据设计：facts.py 的 held-out 哲学

每条知识 = `Fact{topic, answer, train_questions[], eval_questions[], keywords[]}`：

- `answer` 短且确定（1~2 句）
- `eval_questions` 是 **held-out 问法**（措辞与训练问法不同）——测的是**知识内化，不是背诵**
- `prepare` 保证训练/验证问题**零交集**（`ok:false` 会拦截重叠）
- `keywords` 命中全部即评测 hit

11 个 topic：项目名 / 域名 / 项目定位 / 厂商 / 产品矩阵 / 智能体架构 / 数据分析 / 技术栈 / 目录模块 / 本子项目 / 拒答边界。

**踩过的坑（作者原话教训）**：新加 eval 问法时不要同步加进 train_questions（会被 prepare 的零交集检查拦截）；易混事实（架构 vs 技术栈）要加对比性样本。

---

## 实测二：导出 GGUF，挂到 llama.cpp 实测

```bash
python train_cli.py export-facts
```

一条龙：合并 LoRA → `convert_hf_to_gguf.py`（`--no-mtp`）转 f16 → `llama-quantize` 量化 Q4_K_M → 发布到 `F:/llama_cpp/models/MiMo-V2.6-Distill-Qwen-9B-Q4_K_M_lora.gguf`。

llama.cpp 实测结果：

| 场景 | 结果 |
|------|------|
| **9 条事实问答** | 全对（~120 t/s，GPU offload） |
| **1 条 held-out 问法** | Q4 量化下混淆到相邻事实 |

> **注意**：这条混淆在 HF bf16 下没有，属**量化边界**。想改善要么加训练样本，要么换 Q5/Q6 量化。**bf16 训练满分 ≠ 量化后满分**，导出量化版要留一手验证。

导出环节还踩了三个真实的坑，代码里都做了兜底：

| 坑 | 现象 | 代码里的解法 |
|------|------|------|
| **peft ↔ torchao 版本冲突** | `only versions above 0.16.0 are supported`（环境是旧 torchao 0.9.0） | 导入 peft 前把 `find_spec("torchao")` 返回 None，跳过版本校验 |
| **convert 报 `MistralTokenizerType`** | 回退到 site-packages 里过旧的 gguf 包 | 改用自带最新 gguf-py 的 `E:\Unsloth\llama.cpp` |
| **`blk.32.attn_norm.weight not found`** | config 声明 `mtp_num_hidden_layers:1`，但 text_only LoRA 不产出 mtp 权重，block_count 被多算成 33 | `_merged_has_mtp()` 扫权重无 `mtp.*` 就自动加 `--no-mtp`，block_count 保持 32 |

---

## 代码架构：这套闭环是怎么搭起来的？

把代码拆开看，几个设计点值得说：

**① 统一样本 schema + 状态机（schema.py）**

所有样本都是 `FtSample{id, domain, intent, messages[], meta{...}}`，状态机：

```
raw → selected → edited → train
旁路：rejected（可回 raw）/ feedback（回流后回 raw）
```

`transition()` 带校验，非法迁移直接 `raise`。`id` 贯穿全链路，`source_ref` 记录溯源（原始语料 / 源会话 / 父样本 / 训练 run）。`messages` 支持 OpenAI 工具格式（`assistant.tool_calls[]` + `tool` 角色带 `tool_call_id`）。

**② 只读 + 幂等 + 确定性 id（ingest_aiplatform.py）**

源库 `mode=ro` 打开；样本 id 用 `uuid5(namespace, "chat|session|node|head")` 确定性生成；对话树用 `parent_id` 回溯祖先链取上文、`children_json` 向下收集工具链回答；工具消息序列用 `_sanitize_msgs` 修正（丢孤儿 tool 结果、丢未应答的 tool_calls、必须以非空 assistant 收尾）。超预算时逐级退化：丢上文 → 截工具输出。

**③ 可复现的切分（convert.py ↔ train.py 同一算法）**

`split_train_val` 和 `train.py` 的兜底切分用**完全相同的哈希算法**（`md5(id) % 1000 < ratio*1000`）。这意味着不管你是 convert 时切、还是 train 时没给 val 文件现场切，train/val 划分**一模一样**——评测才有意义。

**④ 文本微调的"排雷"（train.py）**

MiMo 是多模态 VLM 架构（带 vision_config），Unsloth 默认按 VLM 载 AutoProcessor，SFTTrainer 会对文本里的图片路径调 `decode_image` 崩溃。所以：
- `TEXT_ONLY=1`（默认）→ 只载文本解码器 + 纯 tokenizer
- `_strip_image_paths` 用 5 条正则剥掉 data URI / markdown 图 / Windows 路径 / 裸图片文件名
- `_repair_tool_calls` 把 `function.arguments` 从 JSON 字符串解析成 object（Qwen3.5 chat_template 要求 object，传字符串会触发模板 `raise_exception`）

**⑤ 数值护栏（train.py）**

- LoRA 可训练参数审计：`lm_head` / `embed` 参与训练会显式告警（大词表矩阵以 LoRA 量级 lr 训练极易梯度爆炸）
- 等效学习率审计：`eff_lr = lr × alpha/r`，> 1e-4 告警
- `max_grad_norm=0.5`、`warmup_ratio=0.1`、lr 建议 1e-5~5e-5（2e-4 是全参 SFT 量级，bf16 下也会梯度溢出 NaN）

**⑥ 断点续训 + 实时进度（train.py）**

`--resume latest` 扫描 `out/run-*` 取最新含 checkpoint、未完成、数据 digest 一致的 run；`train_progress.json` 原子写 status/step/percent/eta_s；失败写 `error`/`oom` + 降配建议 + `error_snapshot.json`。

**⑦ FastAPI 服务（server.py）**

`POST /train` 起后台线程训练（stderr 分流落盘），`GET /train/status` 查状态，`POST /factory` / `POST /ingest/aiplatform` / `POST /export` / `POST /feedback` 全暴露给 Electron 前端 DataFactoryPanel。

**⑧ 49 个单测（tests/）**

schema 状态机 / validate 去重 / convert 切分 / store 往返 / 断点续训逻辑 / 对话树工具链重建 / 模板 QA / facts held-out……**全部无需 GPU 就能跑**，连"train.py 无 GPU 也能 import"都有专门测试（延迟 import 的功劳）。

---

## 9B 本地微调闭环，体验如何？

### 优点

| 优点 | 说明 |
|------|------|
| **知识刻进权重** | 11 道 held-out 题命中 11/11，不是靠 system prompt 硬塞 |
| **闭环可自我改进** | eval 低分样本 → feedback 回流 → 数据工厂下一轮改进 |
| **全程可复现** | 确定性 id、哈希切分、dropout 种子、数据 digest 校验 |
| **数据契约干净** | 门禁 + 两阶段去重 + 失败话术过滤，脏数据进不了训练集 |
| **bf16 直训 9B** | 24GB 卡（4090）显存预估 20.7GB，可直训，不碰 QLoRA |
| **导出即用** | 合并 → Q4_K_M GGUF → 挂 llama.cpp，~120 t/s |
| **测试兜底** | 49 个无 GPU 单测，重构不怕崩 |

### 不足

| 不足 | 说明 |
|------|------|
| **unsloth 管线对 Qwen3_5 失效** | 必须走原生 transformers+peft，绕开 patched kernels |
| **bf16 吃显存** | 9B bf16 LoRA ~22GB，<24GB 卡要降配或 4bit 回退（质量有损） |
| **量化有边界** | bf16 满分，Q4 下个别 held-out 问法会混淆到相邻事实 |
| **多模态要排雷** | 文本微调得手动剥图片路径、修 tool_calls arguments，否则 processor 崩溃 |
| **transformers 必须 v5** | Qwen3.5 系硬要求 v5，旧版本直接 ImportError |
| **事实闭环样本小** | 59 训练样本只够"记住事实"，通用能力还得靠大数据集 |

---

## 给你的建议

如果你也想搭一套"数据 ↔ 微调"闭环，我的建议是：

| 建议 | 说明 |
|------|------|
| **先跑事实闭环验证管线** | 59 样本 / 5 分钟就能验证"数据→训练→评测"整条链路通不通，别一上来就训 1000 条 |
| **Qwen3.5 系优先原生管线** | unsloth FastModel 对新架构可能失效，train-facts 的 transformers+peft 更稳 |
| **held-out 问法别抄训练问法** | 测内化不是测背诵，eval_questions 措辞要和 train_questions 不同 |
| **bf16 优先，4bit 是最后手段** | 官方不推荐 Qwen3.5 系 QLoRA；显存不够先降 max-len / lora-r，再考虑 4bit |
| **数据 id 用确定性 uuid5** | 幂等 ingest + 可复现切分 + 断点续训 digest 校验，全靠它 |
| **导出量化后一定要再验一遍** | bf16 满分不代表 Q4 满分，held-out 边界要单独测 |
| **无 GPU 也先把单测跑绿** | 49 个测试不占 GPU，先把数据/切分/状态机逻辑锁死再上卡 |

---

## 总结：搭一套本地微调闭环，值不值？

回到最开始的问题：**花精力搭一套 MiMo-V2.6-Distill-Qwen-9B 的「数据 ↔ 微调」闭环，值不值？**

> 如果你的需求是**把平台/产品的专有知识内化进模型、要能持续迭代数据、要代码和知识全留本地**——**值**。11/11 命中率、loss 3.49→0.0006、导出 Q4_K_M 挂 llama.cpp 9 条全对，零 API 费用，闭环还能自我改进。
>
> 如果你的需求是**通用能力的全面提升、超大数据集的大规模微调**——**还得再权衡**。事实闭环只证明"能学会知识"，通用能力要靠 1000+ 样本的大数据集，而 bf16 显存天花板和量化边界也摆在那里。

这次实测让我验证了一个判断：**本地微调能不能落地，关键不在模型参数量有多大，而在能不能把「数据产出 → 训练 → 评测 → 回流」拼成一条可复现、可自我改进的闭环流水线。**

MiMo 这个子项目用"确定性 id + 哈希切分 + 状态机 + held-out 评测 + feedback 回流"证明了：**一块 24G 的 4090D，就能跑通 9B 模型从数据到 GGUF 发布的完整闭环**——而且当 unsloth 魔法失效时，退回原生 transformers+peft 反而把 loss 从卡死的 3.5 拉到了 0.0006。以前我觉得"本地微调"是炼丹玄学，但现在我觉得，**对于让模型学会自家知识这类任务，一套干净的闭环比堆参数、堆算力更靠谱**。

**微调不是目的，学得会、改得动、跑得通闭环才是。**

---

## 参考资料

- 基座模型：XiaomiMiMo/MiMo-V2.6-Distill-Qwen-9B（Qwen3.5-9B 蒸馏 SFT 检查点）
- Unsloth 官方：https://github.com/unslothai/unsloth
- transformers（Qwen3.5 系需 v5）：https://github.com/huggingface/transformers
- peft（LoRA）：https://github.com/huggingface/peft
- llama.cpp（GGUF 导出/量化）：https://github.com/ggml-org/llama.cpp
