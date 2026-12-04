# MiniMax Music 3 实测

> 之前我的音乐主力模型是 Ace-Step，MiniMax Music 3 一开源我就按捺不住了——毕竟 MiniMax 最近是真的在发力，视频模型 H3 刚登顶过开源圈，现在音乐模型也来了。ComfyUI 第一时间支持，下载、跑通、出歌，全程比想象中顺利。

---

## 写在前面：为什么是 Music 3？

事情是这样的。

我之前一直用 Ace-Step 生成音乐，日常够用，但总差那么一口气——长一点的结构就开始"飘"，人声和编曲的质感也差点意思。

MiniMax 最近的动作有点密集：视频生成 H3 刚在开源圈登顶过，现在 Music 3 也开源了。看到消息的那一刻我就想：这不得下载测测？

结果 ComfyUI 第一时间就支持了，从下载到出歌，比想象中顺利得多。

**结论先说：长曲结构、人声音色、编曲质感，都比 Ace-Step 强了，尤其是中国风方向，调优得非常细。人声的口齿Ace-Step有时不清，Music 3 目前测试没有遇到该问题。**

---

## MiniMax Music 3 到底是什么来头？

MiniMax Music 3 是一款高性能音乐生成模型，核心能力是**以歌词和详细的音乐描述为条件，生成最长五分钟的完整歌曲**。

注意，是"完整歌曲"，不是"一段旋律"。它能在长序列中保持音乐主题、节奏、人声特质和编曲发展的连贯性，支持完整的歌曲结构——前奏、主歌、前副歌、副歌、桥段、器乐间奏、尾声，该有的都有。

### 三个让我觉得"有点东西"的特性

**1. 五分钟完整歌曲，长程不"飘"**

很多音乐模型生成 30 秒还行，一拉长就开始重复、走调、结构混乱。Music 3 原生支持最长五分钟的完整歌曲，长程连贯性做得相当扎实。

**2. 精细音乐控制：歌词 + 结构化描述**

模型接受两种互补的输入：

- **歌词**：定义演唱内容，可包含明确的段落标签，如 `[Intro]`、`[Verse]`、`[Pre-Chorus]`、`[Chorus]`、`[Bridge]`、`[Instrumental]`、`[Outro]`
- **音乐描述**：定义风格、情感走向、人声表现、乐器配置、编曲和制作特征

官方建议用"三段式"结构化描述（Structured Caption）：

| 部分 | 内容 |
|------|------|
| **全局元数据** | 流派、子流派、BPM、调性、音阶、情感走向、聆听场景、制作特征 |
| **人声细节** | 人声性别、音色、演唱风格、和声、伴唱、人声效果 |
| **编曲** | 主要和次要乐器、段落级乐器演变、律动、贝斯、打击乐、织体、空间效果 |

这种表示方式让模型不仅能遵循全局风格，还能跟随歌曲随时间的音乐发展——简单说，它"听得懂"你想让歌怎么起、怎么转、怎么收。

**3. 中国风方向，专业级调优**

这一点是我实测中最惊喜的。Music 3 在中国区域音乐曲库方面做了专业级的扩展，特别针对**中国风（中国传统融合）、古风流行和民谣**等标志性子流派进行了精细调优。

做国风内容的朋友，这个点值得单独记一下。

---

## 技术架构：两个 LLM + 连续隐状态合成

完整的 Music 3 系统采用分层自回归架构，把"全局音乐建模"和"局部声学建模"分开了：

| 模块 | 规模 | 职责 |
|------|------|------|
| **全局 LLM** | 8B（基于 Qwen3-8B 初始化） | 逐帧预测第一个 RVQ 码本，建模歌曲的长程语义和结构进展 |
| **局部 LLM** | 0.6B | 预测每帧内剩余的声学码本，恢复细粒度的声学信息 |
| **Flow Matching** | 2.4B | 融合全局和局部 LLM 的最终隐状态，做连续隐状态合成 |
| **Flow-VAE 解码器** | 123M | 从隐空间解码出 32 kHz 立体声音频 |

> 💡 **一个关键设计**：合成模块不是从离散的 RVQ token 解码，而是融合全局和局部 LLM 的最终隐状态。这些连续表示保留了更丰富的声学信息——人声发音、乐器质感、时间连续性，都靠这个。

输出规格：**32 kHz、16-bit 立体声 WAV**。

---

## 本地实测：ComfyUI 跑通全流程

### 部署步骤

**第一步：下载模型**

到镜像站下载模型文件，放入 ComfyUI 对应位置：

https://hf-mirror.com/Comfy-Org/MiniMax-Music-3

![模型下载与放置](images/image-1.webp)

**第二步：在 ComfyUI 里找到工作流**

在 ComfyUI 里搜索 "music"，就能找到 MiniMax Music 3 的模板：

![ComfyUI 搜索 music 模型](images/image.webp)

**第三步：使用模板开始生成**

直接套用模板，填上歌词和音乐描述，开跑：

![使用模板生成](images/image-2.webp)

### 生成速度实测

```
100%|██████████████████████████████████████████████████████████████████████████████████| 30/30 [00:39<00:00,  1.31s/it]
[INFO] Requested to load MiniMaxMusic3DAV
[INFO] loaded completely;  206.60 MB loaded, full load: True
[INFO] Prompt executed in 91.24 seconds
```

**1分钟的歌曲，30 步采样，39 秒跑完，整个流程 91 秒出歌。** 这个速度，日常创作完全够用。

```
[INFO] Requested to load MiniMaxMusic3TEModel
[INFO] Model MiniMaxMusic3TEModel prepared for dynamic VRAM loading. 8758MB Staged. 0 patches attached. Force pre-loaded 154 weights: 674 KB.
AR sampling:  46%|█████████████████████████████▌                                   | 3417/7501 [01:32<01:50, 37.05it/s]
[INFO] Found quantization metadata version 1
[INFO] Detected mixed precision quantization
[INFO] Using mixed precision operations
[INFO] Native ops: int8_tensorwise, asym_w4a8_int8, convrot_w4a4, float8_e5m2, float8_e4m3fn , emulated ops: nvfp4, mxfp8
[INFO] model weight dtype torch.float16, manual cast: torch.float16
[INFO] model_type FLOW
[INFO] Requested to load MiniMaxMusic3
[INFO] Model MiniMaxMusic3 prepared for dynamic VRAM loading. 2385MB Staged. 0 patches attached. Force pre-loaded 73 weights: 580 KB.
100%|██████████████████████████████████████████████████████████████████████████████████| 30/30 [01:33<00:00,  3.10s/it]
[INFO] Requested to load MiniMaxMusic3DAV
[INFO] loaded completely;  206.60 MB loaded, full load: True
[INFO] Prompt executed in 211.98 seconds
```

**2分多钟的歌曲，30 步采样，39 秒跑完，整个流程 211 秒出歌。** 这个速度，日常创作完全够用。

---

## 实测效果展示

### 效果一

<audio controls src="media/m_00001.mp3" title="Title"></audio>

### 效果二

<audio controls src="media/m_00002.mp3" title="Title"></audio>

### 效果三

<audio controls src="media/m_00004.mp3" title="Title"></audio>

### 听感总结

| 维度 | 实际表现 |
|------|----------|
| **人声** | 超写实的人声音色，主旋律线条极具吸引力，听感接近真人演唱 |
| **编曲/配器** | 地道的乐句处理，能反映出真实的演奏技巧，混音中空间深度出色 |
| **中国风** | 中国传统融合、古风流行、民谣等子流派调优精细，国风内容直接能用 |
| **长曲结构** | 完整歌曲结构连贯，前奏到尾声不"飘"，主题和节奏保持稳定 |

---

## 应用场景：它能干什么？

Music 3 的商用级能力，我整理了一下我觉得实用的方向：

- **短视频配乐**：按歌词和风格描述直接生成完整 BGM，省去找曲库的麻烦
- **国风内容创作**：中国风、古风流行、民谣方向调优精细，做国风视频/音频内容直接可用
- **播客/有声书配乐**：长程连贯性支持完整歌曲结构，适合做节目片头片尾
- **音乐 Demo 快速验证**：写一段歌词 + 描述，91 秒出 Demo，快速验证创作想法
- **品牌主题曲**：按品牌调性定制风格、情感走向、人声表现，生成完整主题曲

---

## 开源与部署

- **开源地址**：
  - 镜像站: hf-mirror.com/Comfy-Org/MiniMax-Music-3
- **支持框架**：**ComfyUI**（第一时间支持）
- **输出格式**：32 kHz、16-bit 立体声 WAV
- **最大时长**：5 分钟完整歌曲

> ComfyUI 第一时间支持了，需要更新到最新版才能用。

---

## 我的最终方案

```
MiniMax Music 3 本地音乐生成
├── 框架: ComfyUI (最新版)
├── 模型: MiniMax Music 3 (镜像站下载)
├── 输入: 歌词 + 结构化音乐描述（三段式）
├── 输出: 32 kHz 16-bit 立体声 WAV
├── 最大时长: 5 分钟完整歌曲
└── 生成速度: 30 步采样约 39 秒，全流程约 91 秒
```

简单总结：

| 问题 | 实际情况 |
|------|----------|
| 部署麻烦吗 | 不麻烦，ComfyUI 搜 "music" 就有模板，下载模型放进去就能跑 |
| 速度能接受吗 | 1分钟音乐91 秒，日常创作够用 |
| 效果怎么样 | 长曲结构、人声音色、编曲质感比 Ace-Step 强了 |
| 中国风能用吗 | 能，而且调优得很细，国风内容直接可用 |
| 和 Ace-Step 比呢 | 人声对齐明显更好，Ace-Step 可以退二线 |

---

## 给你的建议

如果你也想试试 MiniMax Music 3，我的建议是：

| 建议 | 说明 |
|------|------|
| **先跑通再说** | ComfyUI 搜 "music" 找模板，下载模型放进去，91 秒就能出第一首歌 |
| **用结构化描述** | 别只写"一首中国风歌曲"，用三段式描述（全局元数据 + 人声细节 + 编曲），效果差距很大 |
| **歌词加段落标签** | `[Intro]`、`[Verse]`、`[Chorus]`、`[Bridge]`、`[Outro]` 这些标签能让歌曲结构更清晰 |
| **中国风方向重点试** | 中国传统融合、古风流行、民谣这几个子流派调优最细，做国风内容优先用这个模型 |
| **从短曲开始** | 先试 1-2 分钟的歌曲，确认风格和人声满意后再拉长到 5 分钟 |

---

这次实测让我确认了一件事：**MiniMax 在开源投入是认真的。** 从 H3 视频模型到 Music 3 音乐模型，开源节奏和质量都在往上走。对于做内容创作的人来说，本地跑一个"能出完整歌曲"的音乐模型，91 秒一首歌，这个体验确实比之前好太多了。

> 写于 MiniMax Music 3 开源后。ComfyUI 在后台安静地跑着，91 秒后一首完整的歌出来了。Ace-Step 可以退二线了。

---

## 参考资料

- [MiniMax Music 3 模型下载](https://hf-mirror.com/Comfy-Org/MiniMax-Music-3) — ComfyUI 模型与文档
- [MiniMax Music 3 Demo](https://hf-mirror.com/MiniMaxAI/MiniMax-Music-3) — 官方模型
