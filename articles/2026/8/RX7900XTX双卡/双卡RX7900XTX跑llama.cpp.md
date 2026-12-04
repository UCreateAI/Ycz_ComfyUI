# 双卡 RX 7900 XTX 跑 llama.cpp

> 一块 RX 7900 XTX 的 24G 显存，跑个 27B 模型还行，但想跑更大的模型或者给上下文拉到 256K？显存直接爆掉。于是我又买了一块 7900 XTX，凑齐了 48G 显存——结果发现，双卡跑 llama.cpp 并没有我想象中那么简单。

---

## 写在前面：为什么我又买了一块显卡？

我的配置：Ubuntu 系统，**2 块 AMD RX 7900 XTX（单卡 24G 显存，合计 48G）**。

之前已经有一块 7900 XTX 在跑 llama.cpp，日常用用 Qwen、Llama 这些模型没问题。但有两个痛点越来越明显：

1. **显存不够**——想跑更大的模型（比如 70B+），24G 根本装不下
2. **上下文不够**——即使 27B 的模型，想把 context 拉到 128K 以上，显存也捉襟见肘

于是决定：**再买一块 7900 XTX，凑 48G 显存**。

> **一个小插曲**：现在的显卡体积太大了，主板虽然有两个以上 PCIe 插槽，但两张卡根本插不进去。最后买了**显卡延长线**，把第二张卡延长到机箱外面。机箱旁边多了一个"外挂显卡"，朋友来看到底以为我在搞什么矿机 😂

---

## 硬件环境：双卡就位

装机完成后，在 Ubuntu 下查看显卡设备：

| 显卡识别 | 设备信息 |
|----------|----------|
| ![显卡设备列表](images/image.webp) | ![显卡详情](images/image-1.webp) |

接口类型确认：

![接口类型](images/image-2.webp)

两块 24G 的 RX 7900 XTX，合计 **48G 显存**，硬件到位了。

但问题来了——**怎么让两块显卡共同运行一个模型？**

---

## llama.cpp 多 GPU 的核心：--split-mode

在 llama.cpp 中使用多块显卡，核心是通过 **`--split-mode`（简写 `-sm`）** 参数来控制模型如何在多张 GPU 上分配。

### 四种拆分模式一览

| 模式 | 说明 | 适用场景 |
|------|------|----------|
| **layer**（默认） | 流水线并行，将模型的不同层分配到不同 GPU | **扩展显存**以载入大模型，对 GPU 间互联速度要求不高 |
| **tensor**（实验性） | 张量并行，将每一层的计算拆分到多个 GPU 协同完成 | 追求更低推理延迟，但需要高速 GPU 互联（如 NVLink），目前对 NVIDIA CUDA 支持较好 |
| **none** | 单 GPU 模式，配合 `--main-gpu` 指定使用哪一块 | 只用一张卡时 |
| **row** | 已弃用 | ❌ 不推荐使用 |

### 控制显存分配：--tensor-split

`--tensor-split`（简写 `-ts`）用于手动指定模型层在 GPU 间的分配比例：

- **不指定**：llama.cpp 会根据各 GPU 的可用显存**自动分配**
- **手动指定**：例如 `-ts 3,1` 意味着将模型按 **75% : 25%** 的比例分配给 GPU 0 和 GPU 1

> **建议**：如果两块显卡型号相同，不指定 `-ts` 让系统自动均分即可。

---

## 实战：layer 模式实测

### 启动命令

```bash
#!/bin/bash
/home/$username/ai_projects/llama_cpp/llama-b9856-bin-ubuntu-vulkan-x64/llama-b9856/llama-server \
  -sm layer \
  --ctx-size 256000 \
  -ctk q4_0 \
  -ctv q4_0 \
  --reasoning off \
  --models-preset /home/$username/ai_projects/llama_cpp/models/models.ini \
  --models-max 1 \
  --no-models-autoload \
  -fa on \
  -np 1 \
  --spec-type draft-mtp \
  --spec-draft-n-max 3
```

**关键参数解读：**

| 参数 | 值 | 含义 |
|------|-----|------|
| `-sm layer` | layer | 使用分层（流水线并行）模式 |
| `--ctx-size` | 256000 | 上下文窗口 256K tokens |
| `-ctk q4_0` | q4_0 | KV Cache 量化为 4bit |
| `-fa on` | on | 启用 Flash Attention |
| `--spec-type draft-mtp` | draft-mtp | 启用投机解码（Speculative Decoding） |

### 测试模型：Qwen2.5-27B Q4_K_M + MTP

启动后加载 Qwen2.5-27B（Q4_K_M 量化），效果如下：

| 模型加载 | 显存分配 |
|----------|----------|
| ![模型加载界面](images/image-4.webp) | ![显存分配详情](images/image-3.webp) |

**可以看到 layer 模式自动均分了显存**，两块卡各承担约一半的模型层。我们把 context 设为了 **256K**——这在单卡 24G 显存下是根本做不到的。

---

## 性能数据：速度到底有没有提升？

跑一段实际的推理任务，看看性能数据：

```
[40809] 1.04.958.341 I slot print_timing: id  0 | task 0 | n_decoded =    155, tg =  51.46 t/s, tg_3s =  51.45 t/s
[40809] 1.07.971.939 I slot print_timing: id  0 | task 0 | n_decoded =    301, tg =  49.96 t/s, tg_3s =  48.45 t/s
[40809] 1.11.001.039 I slot print_timing: id  0 | task 0 | n_decoded =    447, tg =  49.37 t/s, tg_3s =  48.20 t/s
[40809] 1.13.646.030 I slot print_timing: id  0 | task 0 | prompt eval time =    1187.42 ms /   675 tokens (    1.76 ms per token,   568.46 tokens per second)
[40809] 1.13.646.033 I slot print_timing: id  0 | task 0 |        eval time =   11699.79 ms /   556 tokens (   21.04 ms per token,    47.52 tokens per second)
[40809] 1.13.646.034 I slot print_timing: id  0 | task 0 |       total time =   12887.20 ms /  1231 tokens
[40809] 1.13.646.038 I slot print_timing: id  0 | task 0 |    graphs reused =        188
[40809] 1.13.646.042 I slot print_timing: id  0 | task 0 | draft acceptance = 0.64561 (  368 accepted /   570 generated), mean len =  2.94
```

### 核心数据总结

| 指标 | 双卡 layer 模式 | 单卡（参考） |
|------|----------------|-------------|
| **Token 生成速度** | ~50 t/s | ~58左右 t/s（峰值） |
| **Prompt 处理速度** | 568 t/s | — |
| **最大 Context** | **256K** | ~100K-140K（受显存限制） |
| **可运行模型大小** | **更大**（48G 显存） | 受限于 24G |

> **第一个感受**：速度**没有提升**，反而比单卡慢了。单卡峰值我能跑到 70 多 t/s，平均能跑58t/s,双卡 layer 模式只有 50 t/s 左右。

---

## 为什么 layer 模式不提升速度？

这恐怕是很多人和我一样的疑问。花了钱买第二张卡，结果速度还慢了？

### layer 模式的工作原理

layer 模式采用的是**"流水线并行"（Pipeline Parallelism）**策略：

```
GPU 0：计算模型的前半部分层
    ↓ （通过 PCIe 总线传输中间结果）
GPU 1：计算模型的后半部分层
    ↓ （结果传回）
→ 生成一个 token
→ 重复上述过程，生成下一个 token
```

### 核心瓶颈：三个"拦路虎"

**1. GPU 闲置**

在数据传输和对方计算时，另一块 GPU 是**空闲的**。生成每个 token 都要等数据来回传，两块卡无法真正并行工作。

**2. PCIe 传输开销**

RX 7900 XTX 之间没有 NVLink 这种高速互联通道，只能通过 PCIe 总线传输中间结果。每生成一个 token，数据就要在两块卡之间来回跑一趟，**额外的传输开销反而拖慢了速度**。

**3. 官方定位就不是为了提速**

llama.cpp 官方文档明确指出，layer 模式适用于**"可以容忍慢速 GPU 互联速度"**的场景，其优先目标是：

- ✅ **扩展显存**以载入更大的模型
- ✅ **提升 Prompt 处理（Prefill）速度**
- ❌ **不是**为了提升 Token 生成速度

> 说人话就是：**layer 模式的设计初衷是让你能跑更大的模型，而不是跑得更快。** 感觉速度没达到预期？那是正常的。

---

## 那 layer 模式的价值在哪里？

虽然速度没有提升，但 layer 模式有两个**不可替代的价值**：

### 1. 显存翻倍，模型上限大幅提升

| 场景 | 单卡 24G | 双卡 48G（layer 模式） |
|------|----------|----------------------|
| **27B Q4 模型 + 大 Context** | 勉强能跑，Context 受限 | 轻松跑，Context 可以拉到 256K |
| **70B+ Q4 模型** | 装不下 | 可以跑 |
| **多模型切换** | 受限 | 更灵活 |

**这才是我买第二张卡的核心原因**——不是为了快，而是为了**能跑之前跑不了的模型和上下文长度**。

---

## 给你的建议

如果你也在考虑用多张 AMD 显卡跑 llama.cpp，我的建议是：

| 建议 | 说明 |
|------|------|
| **明确你的目标** | 如果想跑更大的模型/更长的上下文 → layer 模式很有价值；如果想提速 → layer 模式帮不了你 |
| **不要期望速度翻倍** | layer 模式的 Token 生成速度不会超过单卡，反而可能略慢 |
| **关注 Prompt 处理速度** | Prefill 阶段确实能加速，长提示词场景下体感不错 |
| **AMD 双卡注意 PCIe 瓶颈** | 没有 NVLink，PCIe 传输是瓶颈，速度下降是正常的 |
| **考虑 tensor 模式（NVIDIA 用户）** | 如果你有 NVIDIA 显卡 + NVLink，tensor 模式才能真正提速 |
| **量化 + 大 Context 是刚需** | `-ctk q4_0 -ctv q4_0` 配合 `--ctx-size 256000`，让长上下文成为可能 |

---

## 总结：双卡 layer 模式，值不值？

回到最开始的问题：**我又买一块 RX 7900 XTX 值不值？**

> 如果我的目标是**跑更大的模型、给上下文拉到 256K**——**值**。单卡 24G 根本做不到这些。
>
> 如果我的目标是**让推理速度翻倍**——**不值**。layer 模式做不到，AMD 显卡也没有 NVLink。

layer 模式让我重新思考了一个问题：**在多 GPU 跑大模型时，速度和容量到底哪个更重要？**

以前我的答案是"速度优先"。但现在我觉得，**能跑之前跑不了的模型，比跑得快更重要**——因为有些任务，单卡连门都进不去。

---

## 参考资料

- [llama.cpp 官方文档 - 多 GPU 支持](https://github.com/ggerganov/llama.cpp)
- [llama.cpp --split-mode 参数说明](https://github.com/ggerganov/llama.cpp/blob/master/docs/multigpu.md)
