# Strata 跑千亿模型实测

> Strata 能在普通 PC 上跑 **125B 参数量化版 Qwen3.8-Flash-Next** 了——GPU + 系统内存 + CPU 三件套一起上，把千亿 MoE 塞进一台 24G 显存的 4090D。不花一分钱 API 费用，不上传一行代码到云端。实测下来，输出速度一路飙到 **90 多 t/s**，接上 opencode 让它生成 SVG 武侠人物、3D 体素网页，居然真的能跑通。

---

## 写在前面：为什么我要折腾千亿参数的本地模型？

先说说我的本地模型演变史：

1. **一直用 Qwen3.8-27B 量化版**——日常够用，但 27B 的能力天花板摆在那里，复杂任务心里没底
2. **之前用 Codex + llama.cpp 搭全本地编程环境**——55 t/s 跑通了"委托式"开发，但模型规模始终是那道坎
3. **最近看到 Strata 能跑 125B 的 Qwen3.8-Flash-Next 量化模型**——第一反应就是：**这个必须搞进我的 AI 工具箱**

**千亿参数不是云端专属，普通 PC 也能啃得动**。关键看框架怎么把显存、内存、CPU 这三块资源拼起来用。

---

## Strata 是什么？能跑什么模型？

Strata 的思路很直接：**在一台普通 PC 上（一块 GPU + 系统内存 + CPU）跑超大 MoE 模型**。它底层用的是 llama.cpp（3cf0325），但把专家网络的调度做成了"分层加载"。

启动方式简单到离谱，两行搞定：

```bash
git clone https://github.com/Niko1221/Strata.git
./START-HERE.bat
```

### 可选的模型清单

Strata 启动时会让你选模型，主要供选择的就是下面这几个：

| 选项 | 模型 | 说明 |
|------|------|------|
| **1** | Qwen3.8-Flash-Next | ISTA-DASLab 的 GSQ-RCO 量化，**原版模型** |
| **2** | Swift 1.5 | UkisAI 的微调版，思考短很多（-63% 思考 token，作者称回答快 1.8 倍） |
| **3** | Qwen3.8-Flash-Next Coder | ISTA-DASLab 的编程版，砍掉一半专家（保留代码/工具/图像），需 ~32GB 内存，更快，但编程外变弱 |
| **4** | Qwen3.8-Flash-Next (Unsloth) | Unsloth 的 ~4bit 量化，UD-IQ4_XS 下载 94GB；内存不足时部分专家从 SSD 读 |

模型仓库地址：

- https://hf-mirror.com/ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF
- https://hf-mirror.com/ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-Coder-GGUF

---

## 实战：在 4090D 上装起 Strata

### 第一步：环境自检

Strata 会先扫描你的硬件，确认能不能跑：

```
Strata - Qwen3.8-Flash-Next on a normal PC (a GPU + system RAM + CPU)

=== Step 1: checking your PC ===
  [ok] GPU: NVIDIA GeForce RTX 4090 D, 24.0 GB VRAM, compute capability 8.9, driver 610.88
  [ok] RAM: 64 GB
  [ok] CPU: 11th Gen Intel(R) Core(TM) i9-11950H @ 2.60GHz (AVX-512)
```

> **说人话就是**：24G 显存 + 64G 内存 + 带 AVX-512 的 i9，这套配置就是 Strata 跑千亿模型的"入场券"。显存不够别慌，它靠内存和 CPU 补。

### 第二步：选模型、选量化、选上下文

自检通过后，Strata 会让你一步步选配置。我这次选的是 **原版 Qwen3.8-Flash-Next + IQ3_XXS 量化 + 128K 上下文**：

```
=== Step 2: your choices ===
  Which model? [1]:  → [ok] model: Qwen3.8-Flash-Next

  1) Q2_0     2-bit, the fastest; download 66 GB, uses ~34 GB of RAM
  2) IQ2_XS   2-bit i-quant, a little better quality, close in speed; download 68 GB, uses ~36 GB of RAM
  3) IQ3_XXS  3-bit i-quant, better quality, slower; download 76 GB, uses ~43 GB of RAM
  4) IQ3_S    3.5-bit i-quant, the best quality (matches the full model), the slowest; needs a 64 GB PC
  Which size? [3]:  → [ok] size: IQ3_XXS

  Context? [4]:  → [ok] context: 131072 tokens   (128K，官方推荐给我的 GPU)

  KV cache? [1]:  → [ok] KV cache: 8-bit   (推荐：所有公开数据都是这么测的)

  Do you want images? [n]: n  → [ok] images: off
```

| 配置项 | 我的选择 | 含义 |
|--------|----------|------|
| **模型** | Qwen3.8-Flash-Next | 原版 GSQ-RCO 量化 |
| **量化精度** | IQ3_XXS | 3-bit i-quant，质量更好，稍慢，下载 76GB / 占 ~43GB 内存 |
| **Context** | 128K tokens | 4090D 24G 显存的推荐值 |
| **KV Cache** | 8-bit | 精度优先（4-bit 省内存但长文档略降精度） |
| **图像能力** | off | 关掉省显存、提速 |

> **注意**：上下文越长，KV Cache 越吃显存，能塞进 GPU 的专家就越少。24G 显存选 128K 是甜点，256K 起就要 ~70GB 内存，64G 的机器可能爆内存。

### 第三步：下载引擎和模型

Strata 会自动拉取引擎、CUDA 库和模型文件：

```
=== Step 4: the Strata engine ===
  [ok] llama.cpp 3cf0325 (gguf-py, ggml, mtmd)
  [ok] Strata engine downloaded (0.12 GB)
  [ok] ready-made engine 0.1.39 for sm_75, sm_86, sm_89, sm_120 (CUDA 13.0)
  [ok] NVIDIA CUDA libraries (cuBLAS, CUDA runtime; ~0.4 GB) installed

=== Step 5: downloading Qwen3.8-Flash-Next IQ3_XXS ===
  Downloading from https://hf-mirror.com (HF_ENDPOINT)
  Qwen3.8-Flash-Next-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf:  47.02 / 47.04 GB (100%)
  Qwen3.8-Flash-Next-GSQ-RCO-IQ3_XXS-00002-of-00002.gguf:  28.78 / 28.80 GB (100%)
  [ok] model files present
```

启动完成后出现这个界面：

![Strata 启动完成界面](images/image-3.webp)

### 第四步：配置 opencode


模型跑起来后，配置 opencode ：
![opencode 配置](images/image-4.webp)

配置成功，打开opencode可以看到

![opencode 配置模型成功](images/image-2.webp)

---

## 实测一：让模型生成 10 个彩色武侠人物 SVG

环境搭好了，来点实际的。我在 opencode 里输入指令：

> **"生成 10 个彩色武侠人物 svg 图片**

![opencode 输入指令](images/image-6.webp)

先看系统占用——可以看到 GPU、内存、CPU **满负荷占用**：

![系统满负荷占用情况](images/image-7.webp)

### 性能数据：Strata 生成速度

运行期间 Strata 的速度输出：

```
[strata] thinking: 194 of max 32000 tokens, 39.6 tok/s, 8 s
[strata] thinking: 242 of max 32000 tokens, 40.8 tok/s, 10 s
[strata] thinking: 304 of max 32000 tokens, 43.7 tok/s, 11 s
[strata] answering: 379 of max 32000 tokens, 47.6 tok/s, 12 s
[strata] done: 385 tokens in 12 s (48.0 tok/s) (stop, cancel=False), expert cache 81.7% hit (+1.2% of the routed experts over PCIe)

...

[strata] writing a tool call: write: 1390 of max 32000 tokens, 89.4 tok/s, 35 s
[strata] writing a tool call: write: 1488 of max 32000 tokens, 89.6 tok/s, 36 s
[strata] writing a tool call: write: 1578 of max 32000 tokens, 89.3 tok/s, 37 s
[strata] writing a tool call: write: 1673 of max 32000 tokens, 89.5 tok/s, 38 s
[strata] writing a tool call: write: 1784 of max 32000 tokens, 90.4 tok/s, 39 s
```

**我们发现输出 token 的速度越来越快，符合预期，最终可以达到 90 多 tok/s，速度相当不错。**

### 核心数据总结

| 指标 | 数值 |
|------|------|
| **思考阶段速度** | 39~44 t/s |
| **回答阶段速度** | 47~48 t/s |
| **工具调用（写文件）速度** | 89~90 t/s |
| **专家缓存命中率** | 81.7%（仅 1.2% 走 PCIe） |
| **模型** | Qwen3.8-Flash-Next 125B（激活 ~6B）+ IQ3_XXS |
| **Context** | 128K |

> **第一个感受**：速度为什么会越跑越快？这正是 Strata 混合推理的精髓——下面单独讲。

### 为什么越跑越快？

Strata 跑的是 Qwen3.8-Flash-Next，**总参数 125B，但每次只激活约 6B**。它有大量专家网络，不可能全放显存。

Strata 的做法是：**高频专家放 VRAM，低频专家放 RAM/SSD，按需加载**。

对话主题通常有连续性，激活的专家会高度重叠。越往后，热门专家越可能已经在 VRAM 里，命中率上升，不用再等 I/O，所以生成更快。这就是为什么速度从 40 t/s 一路爬到 90 t/s。

### 任务完成

最终生成了 SVG grid：

![生成的武侠人物 SVG grid](images/image-5.webp)

**感觉不够精细，但基本的 SVG 生成感觉是对的。**

---

## 实测二：生成 3D 体素风格网页

光测 SVG 不过瘾，我们测下生成 3D 体素的能力：

![测试 3D 体素生成能力](images/image-8.webp)

最终生成了 **3D 体素风格（Voxel Style）「宝塔花园」互动网页**：

![3D 体素风格宝塔花园网页](images/image-9.webp)

效果不错。

还能复刻网页：

![复刻网页效果](images/image-10.webp)

效果也不错

---

## 千亿参数本地跑，体验如何？

### 优点

| 优点 | 说明 |
|------|------|
| **零 API 费用** | 完全本地推理，不花一分钱 |
| **代码不出门** | 所有代码都在本地，隐私安全 |
| **普通 PC 跑千亿** | 24G 显存 + 64G 内存就能啃 125B MoE |
| **速度够用** | 90 t/s 对于委托式任务完全 OK |
| **越跑越快** | 专家缓存命中率高，长对话速度反而提升 |
| **开源可控** | Strata + llama.cpp 全开源，想改就改 |

### 不足

| 不足 | 说明 |
|------|------|
| **模型体积大** | IQ3_XXS 就要下载 76GB，占 ~43GB 内存，硬盘内存都得够 |
| **量化有取舍** | 3-bit 已属"质量更好但更慢"，2-bit 快但质量打折 |
| **长上下文吃显存** | 128K 是甜点，256K 起 64G 内存可能爆 |
| **精细度有限** | SVG 生成方向对，但细节还不够精细 |
| **满负荷运行** | GPU/内存/CPU 全占满，同时干别的活会卡 |

---

## 给你的建议

如果你也想在普通 PC 上跑千亿 MoE，我的建议是：

| 建议 | 说明 |
|------|------|
| **内存也很关键** | Strata 靠内存兜底专家，64GB 内存是跑 125B 的底气 |
| **量化按内存选** | 内存充裕选 IQ3_XXS（质量/速度平衡）；内存紧张考虑 Coder 版（~32GB）或更低量化 |
| **上下文别贪** | 24G 显存选 128K 最稳，256K 以上先看内存够不够 |
| **KV Cache 优先 8-bit** | 公开数据都是 8-bit 测的，4-bit 省内存但长文档精度会掉 |
| **编程任务可上 Coder 版** | 只干代码/工具/图像，砍一半专家更快，但编程外会变弱 |
| **委托式使用，别盯着看** | 把任务丢给 opencode + Strata，去喝杯咖啡，回来收成果 |

---

## 总结：一台 4090D 跑千亿模型，值不值？

回到最开始的问题：**花精力在普通 PC 上装一套 Strata + Qwen3.8-Flash-Next 125B 环境，值不值？**

> 如果你的需求是**本地跑超大 MoE、委托式编程、生成 SVG/3D 网页这类创意任务**——**值**。零费用、代码不出门、90 t/s 完全够用，而且越跑越快。
>
> 如果你的需求是**极致精细的视觉输出、超长上下文大项目**——**还得再权衡**。量化精度和显存天花板摆在那里，这种场景要么上更高内存的机器，要么交给云端旗舰模型。

这次实测让我验证了一个判断：**千亿参数能不能本地跑，关键不在显存有多大，而在框架能不能把 GPU + 内存 + CPU 拼成一条完整的推理流水线。**

Strata 用"高频专家进显存、低频专家进内存/SSD"的分层调度证明了：**一块 24G 的 4090D + 64G 内存，就能跑通 125B MoE 的完整闭环**——而且因为专家缓存命中率会随对话升高，速度还能从 40 t/s 爬到 90 t/s。以前我觉得"普通 PC 跑千亿模型"是噱头，但现在我觉得，**对于日常绝大多数编程和创意任务，本地千亿 MoE 已经够用了**。

**大参数不是目的，跑得动、够用才是。**

---

## 参考资料

- [Strata 开源项目](https://github.com/Niko1221/Strata)
- [Qwen3.8-Flash-Next GSQ-RCO GGUF](https://hf-mirror.com/ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF)
- [Qwen3.8-Flash-Next Coder GGUF](https://hf-mirror.com/ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-Coder-GGUF)
- [llama.cpp 官方仓库](https://github.com/ggerganov/llama.cpp)
