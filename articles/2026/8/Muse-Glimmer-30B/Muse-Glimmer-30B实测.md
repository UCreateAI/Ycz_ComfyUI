# Muse-Glimmer-30B 实测


## 写在前面：为什么还要测 Meta 的模型？

Meta 是最早把 LLM 开源的"源神"，LLAMA 就是其著名的开源大模型，至今"LLAMA"也是响亮的名字。时过境迁，现在的源神可能是 DeepSeek、Qwen、MiniMaxAI、MoonshotAI、Zai-Org 等。

最近 Meta 开源了 **Muse-Glimmer-30B**，能力比 Qwen3.8 27B 至少中文感觉应该是不如的，活跃度下载量都是不如的。但用 llama.cpp 测试 Meta 最新的开源模型也是有意思的事情，还是测一测来致敬开源贡献。

**结论先说：dflash 方式跑，速度比 Qwen3.8 27B 还快一点。**

---

## 模型下载

Muse-Glimmer-30B 的 GGUF 版本在 HuggingFace 镜像站：

```
https://hf-mirror.com/meta-models/Muse-Glimmer-30B-GGUF
```

下载后直接用 llama.cpp 加载测试。

---

## 测试总结

![测试总结](images/image.webp)

---

## 实测一：dflash 方式

### 执行日志

```
1.34.361.065 I slot print_timing: id  3 | task 0 | prompt processing, n_tokens =   1257, progress = 0.71, t =   3.90 s / 322.61 tokens per second
1.34.684.143 I slot print_timing: id  3 | task 0 | prompt processing, n_tokens =   1769, progress = 1.00, t =   4.39 s / 402.63 tokens per second
1.37.773.831 I slot print_timing: id  3 | task 0 | n_gen =    220, tg =  72.31 t/s, tg_3s =  72.64 t/s
1.40.797.241 I slot print_timing: id  3 | task 0 | n_gen =    437, tg =  72.04 t/s, tg_3s =  71.77 t/s
1.43.797.864 I slot print_timing: id  3 | task 0 | n_gen =    672, tg =  74.12 t/s, tg_3s =  78.32 t/s
1.46.799.910 I slot print_timing: id  3 | task 0 | n_gen =    907, tg =  75.16 t/s, tg_3s =  78.28 t/s
1.49.200.936 I slot print_timing: id  3 | task 0 | prompt eval time =    4711.13 ms /  1773 tokens (    2.66 ms per token,   376.34 tokens per second)
1.49.200.940 I slot print_timing: id  3 | task 0 |        eval time =   14455.62 ms /  1078 tokens (   13.42 ms per token,    74.50 tokens per second)
1.49.200.941 I slot print_timing: id  3 | task 0 |       total time =   19166.75 ms /  2851 tokens
1.49.200.942 I slot print_timing: id  3 | task 0 |    graphs reused =        392
1.49.200.962 I slot print_timing: id  3 | task 0 | draft acceptance = 0.57179 (  681 accepted /  1191 generated), mean len =  2.72
1.49.201.221 I slot      release: id  3 | task 0 | stop processing: n_tokens = 2851, truncated = 0
```

### 关键数据

| 指标 | 数值 |
|------|------|
| **Prompt 处理速度** | **376.34 tokens/s** (1773 tokens / 4.71s) |
| **生成速度（平均）** | **74.50 tokens/s** (1078 tokens / 14.46s) |
| **生成速度（峰值）** | 78.32 tokens/s (tg_3s) |
| **Draft 接受率** | 57.18% (681/1191) |
| **平均 Draft 长度** | 2.72 |
| **Graphs 复用** | 392 次 |
| **总耗时** | 19.17s / 2851 tokens |

---

## 实测二：MTP Qwen3.8 27B 对比

### 执行日志

```
[56591] 0.23.958.731 I slot get_availabl: id  0 | task -1 | selected slot by LRU, t_last = -1
[56591] 0.23.958.788 I slot launch_slot_: id  0 | task 0 | processing task, is_child = 0
[56591] 0.28.259.089 I slot print_timing: id  0 | task 0 | n_gen =    212, tg =  69.75 t/s, tg_3s =  70.07 t/s
[56591] 0.31.267.509 I slot print_timing: id  0 | task 0 | n_gen =    429, tg =  70.94 t/s, tg_3s =  72.13 t/s
[56591] 0.34.269.615 I slot print_timing: id  0 | task 0 | n_gen =    644, tg =  71.16 t/s, tg_3s =  71.62 t/s
[56591] 0.37.291.294 I slot print_timing: id  0 | task 0 | n_gen =    812, tg =  67.26 t/s, tg_3s =  55.60 t/s
[56591] 0.38.249.794 I slot print_timing: id  0 | task 0 | prompt eval time =    1274.92 ms /  1661 tokens (    0.77 ms per token,  1302.82 tokens per second)
[56591] 0.38.249.798 I slot print_timing: id  0 | task 0 |        eval time =   13015.83 ms /   864 tokens (   15.08 ms per token,    66.30 tokens per second)
[56591] 0.38.249.799 I slot print_timing: id  0 | task 0 |       total time =   14290.75 ms /  2525 tokens
[56591] 0.38.249.800 I slot print_timing: id  0 | task 0 |    graphs reused =        321
[56591] 0.38.249.804 I slot print_timing: id  0 | task 0 | draft acceptance = 0.55658 (  541 accepted /   972 generated), mean len =  2.67
[56591] 0.38.249.994 I slot      release: id  0 | task 0 | stop processing: n_tokens = 2526, truncated = 0
```

### 关键数据

| 指标 | 数值 |
|------|------|
| **Prompt 处理速度** | **1302.82 tokens/s** (1661 tokens / 1.27s) |
| **生成速度（平均）** | **66.30 tokens/s** (864 tokens / 13.02s) |
| **生成速度（峰值）** | 72.13 tokens/s (tg_3s) |
| **Draft 接受率** | 55.66% (541/972) |
| **平均 Draft 长度** | 2.67 |
| **Graphs 复用** | 321 次 |
| **总耗时** | 14.29s / 2525 tokens |

---

## 两个模型对比

| 维度 | Muse-Glimmer-30B (dflash) | Qwen3.8 27B (MTP) |
|------|--------------------------|-------------------|
| **Prompt 处理速度** | 376.34 t/s | **1302.82 t/s** ⚡ |
| **生成速度（平均）** | **74.50 t/s** ⚡ | 66.30 t/s |
| **生成速度（峰值）** | **78.32 t/s** | 72.13 t/s |
| **Draft 接受率** | **57.18%** | 55.66% |
| **平均 Draft 长度** | **2.72** | 2.67 |
| **总耗时** | 19.17s / 2851 tokens | 14.29s / 2525 tokens |

**结论：dflash 方式的 Muse-Glimmer-30B，生成速度比 Qwen3.8 27B 还快一点（74.50 vs 66.30 t/s）。**

---

## 我的使用感受

用了一段时间下来，几个真实感受：

**1. 速度确实快**

dflash 方式跑 Muse-Glimmer-30B，生成速度 74.50 t/s，比 Qwen3.8 27B 的 66.30 t/s 还快一点。这个速度在日常使用中完全够用，不会打断创作节奏。

**2. Prompt 处理速度差距大**

Qwen3.8 27B 的 Prompt 处理速度是 1302.82 t/s，而 Muse-Glimmer-30B 只有 376.34 t/s，差距接近 3.5 倍。这意味着如果输入长 Prompt，Qwen3.8 27B 会更快完成预处理。

**3. Draft 接受率差不多**

Muse-Glimmer-30B 的 Draft 接受率是 57.18%，Qwen3.8 27B 是 55.66%。这说明 Muse-Glimmer-30B 在 speculative decoding 方面效率略高。

**4. 两个模型各有用途**

Muse-Glimmer-30B-GGUF 可能的用途是英文的一些内容的获取，Qwen3.8 27B 对中文知识。两个模型的围栏不同，可以有不同用法。

**主力肯定 Qwen3.8 27B。**

---

## 总结

Muse-Glimmer-30B 是 Meta 最新的开源模型，用 llama.cpp 的 dflash 方式跑，速度比 Qwen3.8 27B 还快一点。但中文能力和活跃度下载量都不如 Qwen3.8 27B。

> 写于 Muse-Glimmer-30B 开源后。Meta 还是那个 Meta，开源贡献值得致敬。但主力还是 Qwen3.8 27B，Muse-Glimmer-30B 用来处理英文内容也不错。

---

## 参考资料

- [Muse-Glimmer-30B-GGUF HuggingFace](https://hf-mirror.com/meta-models/Muse-Glimmer-30B-GGUF) — 模型下载
- [llama.cpp GitHub](https://github.com/ggml-org/llama.cpp) — 本地推理框架
