# LTX-2.5 实测

> MiniMax H3开源后， LTX 2.5 也开源了，发现它更像是一个"快刀手"——出活快、质量不错，但理解力还得再练练。

---

## 写在前面：为什么我又回头测 LTX 2.5？

之前 LTX 2.3 出来的时候，我测过，觉得是个不错的开源视频生成模型，一直在用来做短视频。但 MiniMax H3 开源之后，我大部分时间都切到了 MiniMax H3——它的提示词理解能力确实强，生成的视频更"听话"。

直到最近，LTX 2.5 有限开源发布了。社区里有人说它速度快、效果好，我心想：这次总该有点新东西了吧？

抱着"对比一下，看看有没有特定情况使用的必要"的心态，我开始了一轮实测。

---

## 测试环境

```
显卡: RTX 4090D (24G 显存)
平台: ComfyUI (Windows)
对比模型: MiniMax H3
测试维度: 文生视频、首尾帧控制、图生视频、生成速度、提示词遵循度
```

---

## 第一步：ComfyUI 里的 LTX 2.5 工作流

ComfyUI 左侧目录栏有内置模板，直接搜索 `ltxv2.5` 相关节点即可加载。

![ComfyUI LTX 2.5 模板搜索](images/image.webp)

这一步没什么好说的，开箱即用，节点拖进去就能跑。

---

## 文生视频对比：同样的提示词，不同的命运

### LTX 2.5 生成结果

![LTX 2.5 文生视频预览](images/image-2.webp)

<video controls src="media/v_00001_-1.mp4" title="LTX 2.5 文生视频"></video>

### MiniMax H3 生成结果

<video controls src="media/v_00012_.mp4" title="MiniMax H3 文生视频"></video>

**直观感受**：各有千秋。LTX 2.5 的画面流畅度不错，动态不错，MiniMax H3 也不错，但个人偏好LTX2.5。

---

## 首尾帧控制测试：LTX 2.5 翻车了

这是让我比较意外的一组测试。

### 测试用例：机器人手部能量效果

| 首帧 | 尾帧 |
| --- | --- |
| ![机器人手-首帧](images/robot_hand_energy.webp) | ![机器人手-尾帧](images/robot_hand_back.webp) |

<video controls src="media/v_00002_.mp4" title="LTX 2.5 首尾帧测试"></video>

**LTX 2.5 日志输出**：

```
[INFO] Model LTXAV prepared for dynamic VRAM loading. 20484MB Staged. 0 patches attached. Force pre-loaded 608 weights: 3303 KB.
100%|███████████████████████████████████████████████| 8/8 [00:27<00:00,  3.44s/it]
[INFO] Requested to load AudioVAE
[INFO] loaded completely;  693.46 MB loaded, full load: True
[INFO] 0 models unloaded.
[INFO] Model VideoVAE prepared for dynamic VRAM loading. 1384MB Staged. 0 patches attached.
[INFO] Prompt executed in 62.86 seconds
```

### 同样的提示词，MiniMax H3 的表现

<video controls src="media/v_00004_.mp4" title="MiniMax H3 首尾帧测试"></video>

**MiniMax H3 日志输出**：

```
100%|███████████████████████████████████████████████| 8/8 [01:12<00:00,  9.04s/it]
[INFO] h3_motion_context: saved AV latent to ...clip_00001.safetensors
[INFO] Requested to load MiniMaxH3AudioVAE
[INFO] Model MiniMaxH3AudioVAE prepared for dynamic VRAM loading. 576MB Staged.
[INFO] Model MiniMaxH3VideoVAE prepared for dynamic VRAM loading. 4965MB Staged.
[INFO] Prompt executed in 133.46 seconds
```


### 关键对比

| 指标 | LTX 2.5 | MiniMax H3 |
|------|---------|------------|
| **生成耗时** | 62.86 秒 | 133.46 秒 |
| **每步耗时** | 3.44 秒/步 | 9.04 秒/步 |
| **首尾帧遵循度** | ❌ 有问题，过渡不自然 | ✅ 单次生成，效果完整 |
| **显存占用** | ~20GB | ~5.5GB |
| **提示词理解** | 偏弱 | 较强 |

**结论很明确**：这个用例 LTX 2.5 本地测试是有问题的，提示词让翻手掌，LTX2.5是什么鬼？MiniMax H3完胜。同样的提示词 MiniMax H3 直接单次生成就能搞定。LTX 2.5 的能力在首尾帧控制上确实弱一些，但速度优势非常明显——**快了将近一倍**。

---

## 第二轮首尾帧测试：换个场景试试

| 首帧 | 尾帧 |
| --- | --- |
| ![场景二-首帧](images/img_00716_.webp) | ![场景二-尾帧](images/img_00712_.webp) |

<video controls src="media/v_00005_.mp4" title="LTX 2.5 第二轮首尾帧测试"></video>

这一组效果比上一组好一些， LTX 2.5 和 MiniMax H3 各有千秋。

---

## LTX 2.5 的隐藏技巧：用图片+提示词改进生成

发现一个实用的工作流：LTX 支持用**图片 + 原始提示词**来改进生成效果。

![LTX 图生视频工作流](images/image-1.webp)

这个方式感觉对其他模型也适用——先给模型一张参考图，再配合提示词，生成的质量会明显提升。

---

## 更多 LTX 2.5 生成样本

### 图生视频测试

<video controls src="media/LTX-2.5_i2v_00001_.mp4" title="LTX 2.5 图生视频"></video>

### 其他文生视频测试

<video controls src="media/v_00005_-1.mp4" title="LTX 2.5 文生视频"></video>

整体效果还不错，画面流畅，运动自然。

---

## 综合对比：LTX 2.5 vs MiniMax H3

| 维度 | LTX 2.5 | MiniMax H3 | 胜出方 |
|------|---------|------------|--------|
| **生成速度** | ~63 秒/8步 | ~133 秒/8步 | 🏆 LTX 2.5（快近1倍） |
| **提示词遵循度** | 偏弱，需要反复调试 | 强，一次成型 | 🏆 MiniMax H3 |
| **首尾帧控制** | 过渡不自然，有翻车风险 | 稳定可靠 | 🏆 MiniMax H3 |
| **画面质量** | 流畅，细节一般 | 细节丰富，质感好 | 各有千秋 |
| **工作流复杂度** | 简单，开箱即用 | 相对复杂 | 🏆 LTX 2.5 |
| **适用场景** | 快速出活、迭代多稿 | 精细控制、高质量交付 | 看需求 |

---

## 我的最终判断

```
LTX 2.5 定位
├── 优势: 速度快（接近 MiniMax H3 的 2 倍）
├── 优势: 工作流简单，ComfyUI 模板开箱即用
├── 优势: 画面流畅度不错，部分场景质量体感与 H3 相当
├── 劣势: 提示词理解能力弱于 MiniMax H3
├── 劣势: 首尾帧控制不稳定，有翻车风险
├── 劣势: 显存占用高（~20GB）
└── 最佳用法: 配合图片+提示词改进生成，效果更可控
```

简单总结：

| 问题 | 我的看法 |
|------|----------|
| LTX 2.5 能替代 MiniMax H3 吗？ | 不能完全替代，但可以作为"快速出稿"的备选方案 |
| 什么时候用 LTX 2.5？ | 需要快速迭代、多稿对比、对提示词精度要求不高的场景 |
| 什么时候用 MiniMax H3？ | 需要精细控制、首尾帧对齐、高质量交付的场景 |
| 有没有折中方案？ | 用 LTX 2.5 的"图片+提示词"工作流，可以在速度和可控性之间找到平衡 |

---

## 给你的建议

如果你也在 ComfyUI 里折腾视频生成模型，我的建议是：

| 建议 | 说明 |
|------|------|
| **两个模型都留着** | LTX 2.5 和 MiniMax H3 各有千秋，互补使用效率最高 |
| **快速出稿选 LTX 2.5** | 速度接近翻倍，适合需要快速迭代、多方案对比的场景 |
| **精细控制选 MiniMax H3** | 提示词理解强、首尾帧稳定，适合对质量要求高的项目 |
| **善用"图片+提示词"技巧** | LTX 2.5 配合参考图生成，效果比纯文生视频好很多，这个技巧对其他模型也适用 |

---

这次实测让我调整了对 LTX 2.5 的预期：**它不是 MiniMax H3 的替代品，而是一个定位不同的工具**。速度快是它最大的卖点，但提示词理解能力的差距短期内恐怕难以弥补。

> 写于 LTX 2.5 实测完成之后。ComfyUI 的队列里又排了几个任务，LTX 2.5 在后台飞快地跑着，63 秒出一支视频，确实让人上瘾。只是每次看到提示词没被准确理解的时候，还是会忍不住想："要是 H3 也这么快就好了。"

---

## 参考资料

- [LTX 2.5 官方发布](https://github.com/Lightricks/LTX-Video) — Lightricks 开源视频生成模型
- [MiniMax H3 开源](https://github.com/MiniMax-AI) — MiniMax 多模态模型
- [ComfyUI LTX 2.5 工作流](https://github.com/comfyanonymous/ComfyUI) — ComfyUI 内置模板支持
