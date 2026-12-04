# Wan-Animate-2 实测

> 阿里又开源了。这次不是大语言模型，而是能让静态照片变成角色动画的 Wan-Animate-2。效果比我预想的好太多。

---

## 写在前面：从"照片会动"到"角色动画"

事情是这样的。

之前看到那些 AI 让照片动起来的效果，总觉得"差不多就这样了"——面部表情还行，但一旦涉及全身动作，要么僵硬得像木偶，要么人物的脸就变了。

直到我遇到了 **Wan-Animate-2**。

这是阿里最新开源的端到端角色动画框架。它做的事情很简单：**给一张人物照片 + 一段驱动视频，就能生成高保真的角色动画**。而且不需要中间的动作提取器，直接在 Diffusion Transformer 里完成。

抱着"反正模型都现成了，试试又不花钱"的心态，我在 ComfyUI 里跑了一下。

然后，效果让我沉默了。

---

## 什么是 Wan-Animate-2？

先说人话。

Wan-Animate-2 的核心能力是：**让静态图片里的人物按照驱动视频的动作动起来**。

它的工作原理：

| 输入 | 说明 |
|------|------|
| **参考图片** | 一张人物照片（保持身份特征不变） |
| **驱动视频** | 一段动作视频（提供动作参考） |
| **文本提示（可选）** | 控制视角、场景等额外参数 |

| 输出 | 说明 |
|------|------|
| **角色动画视频** | 参考图中的人物按照驱动视频的动作表演，身份特征保持高度一致 |

它解决了两个关键问题：

1. **动作高保真**：不再需要中间的动作提取模块，直接在重新设计的 Diffusion Transformer 中消耗驱动视频，动作还原度大幅提升
2. **身份保持**：生成动画时，人物的面部特征、体型等身份信息不会"漂移"

> **额外亮点**：它还支持文本驱动的视角控制，可以把输出视频的相机视角和驱动视频解耦。也就是说，驱动视频是正面跳舞，你可以让输出变成侧面视角——这个功能很酷。

---

## 上手体验：ComfyUI 里的 Wan-Animate-2

### 第一步：找模板

打开 ComfyUI，在模板搜索栏输入 `wan animate`，就能找到官方提供的 workflow 模板。

![ComfyUI 模板搜索](images/image-2.webp)

模板来源：[Comfy-Org/workflow_templates](https://github.com/Comfy-Org/workflow_templates)

这个仓库里不仅有 Wan-Animate-2 的模板，还有大量其他 workflow 模板，堪称 ComfyUI 的"官方示例库"。

Wan-Animate-2 的具体模板文件在这里：

```
https://github.com/Comfy-Org/workflow_templates/blob/main/templates/video_wan_animate2.json
```


### 第二步：下载模型

模型下载地址（推荐用镜像站，速度快）：

| 资源 | 地址 |
|------|------|
| **官方模型库** | [Wan-AI/Wan2.2-Animate-2-14B](https://hf-mirror.com/Wan-AI/Wan2.2-Animate-2-14B) |
| **ComfyUI 专用模型** | [Comfy-Org/Wan-Animate-2](https://hf-mirror.com/Comfy-Org/Wan-Animate-2) |

![ComfyUI 模型下载](images/image-1.webp)

### 第三步：跑起来

加载模板后，配置好输入图片、驱动视频和提示词，点击执行。

输出分辨率：**1024×576 像素**

实际运行日志：

```
100%|████████████████████████████████████████████████████████████████████████████████████| 6/6 [04:03<00:00, 40.63s/it]
[INFO] Model WanVAE prepared for dynamic VRAM loading. 241MB Staged. 0 patches attached. Force pre-loaded 60 weights: 61 KB.
[INFO] Prompt executed in 325.23 seconds
```

**大约 5.5 分钟**，一个角色动画视频就出来了。

---

## 效果展示

让我们先来看看实际生成的效果：（非常妖娆哦）

<video controls src="media/ComfyUI_00023_.mp4"></video>

<video controls src="media/ComfyUI_00021_.mp4"></video>

<video controls src="media/ComfyUI_00019_.mp4"></video>

<video controls src="media/ComfyUI_00017_.mp4"></video>

<video controls src="media/ComfyUI_00015_.mp4"></video>

<video controls src="media/ComfyUI_00013_.mp4"></video>

<video controls src="media/ComfyUI_00011_.mp4"></video>

<video controls src="media/ComfyUI_00009_.mp4"></video>


<video controls src="media/ComfyUI_00027_.mp4"></video>

说实话，看到这些效果的时候，我第一反应是——**这真的不需要动作捕捉设备？**

人物的动作流畅度、身份保持的稳定性，都超出了我的预期。尤其是面部表情的还原，几乎没有"恐怖谷"的感觉。

---

## 我的 Workflow

这是我在 ComfyUI 中实际使用的 workflow 结构：

![Workflow 截图](images/image.webp)

核心节点流程：

```
参考图片 → Wan-Animate-2 模型 → 驱动视频 → 扩散生成 → 输出动画视频
```

相比传统的"图片→动作提取→动画生成"三步流程，Wan-Animate-2 省掉了中间的动作提取环节，直接在 Diffusion Transformer 里端到端完成。这不仅简化了 pipeline，也减少了误差累积。

---

## Wan-Animate-2 的技术亮点

### 1. 端到端，没有中间商

| 传统方案 | Wan-Animate-2 |
|----------|---------------|
| 图片 → 动作提取器 → 动画生成器 | 图片 + 驱动视频 → Diffusion Transformer → 动画 |
| 多阶段，误差累积 | 单阶段，端到端优化 |
| 身份保持依赖额外模块 | 原生身份保持 |

### 2. 文本驱动的视角控制

这是一个很容易被忽略但非常实用的功能。你可以用文字描述来控制输出视频的相机视角，和驱动视频的动作解耦。

比如：
- 驱动视频是正面跳舞 → 输出可以是侧面视角
- 驱动视频是平视行走 → 输出可以是俯视镜头

### 3. Wan-Animate-2-Lite：实时动画

阿里还推出了 **Lite 版本**，将推理延迟降低到了实时阈值。这意味着什么？

> 意味着你可以做**流式角色动画**——实时输入驱动视频，几乎无延迟地输出动画。这对直播、虚拟主播等场景来说，是游戏级的改变。

---

## 性能参考

| 指标 | 数值 |
|------|------|
| **模型大小** | 14B 参数 |
| **输出分辨率** | 1024×576 |
| **单条生成耗时** | ~5.5 分钟 |
| **显存需求** | 建议 24G+（RTX 4090 可流畅运行） |
| **推理步数** | 6 步 |

---

## 给你的建议

如果你也对角色动画感兴趣，我的建议是：

| 建议 | 说明 |
|------|------|
| **先用模板上手** | ComfyUI 模板搜索 `wan animate`，加载官方 workflow，5 分钟就能跑起来 |
| **驱动视频质量很重要** | 动作清晰、背景干净的驱动视频，输出效果会好很多 |
| **参考图选正面清晰照** | 人物面部清晰、光线均匀的正面照片，身份保持效果最佳 |
| **试试 Lite 版本** | 如果你关注实时性能，Wan-Animate-2-Lite 值得单独测试 |
| **关注视角控制** | 用文本提示词控制相机视角，可以让同一个驱动视频产出不同角度的动画 |

---

## 写在最后

阿里这次开源的 Wan-Animate-2，让我看到了角色动画领域的一个新方向：**端到端、高保真、身份保持**。

以前做角色动画，要么需要昂贵的动作捕捉设备，要么效果差强人意。现在，一张照片 + 一段视频 + 一台显卡，就能生成质量相当不错的角色动画。

> 写于 Wan-Animate-2 生成第 10 条视频之后。ComfyUI 在后台安静地跑着，每次看到输出视频里的人物流畅地动起来，还是会有"这居然是 AI 生成的"那种感觉。开源的力量，真的很可怕。

---

## 参考资料

- [Wan2.2-Animate-2-14B (HuggingFace)](https://hf-mirror.com/Wan-AI/Wan2.2-Animate-2-14B) — 模型主页
- [Comfy-Org/Wan-Animate-2 (HuggingFace)](https://hf-mirror.com/Comfy-Org/Wan-Animate-2) — ComfyUI 模型下载
- [Comfy-Org/workflow_templates (GitHub)](https://github.com/Comfy-Org/workflow_templates) — 官方 Workflow 模板库
- [Wan-Animate-2 模板文件](https://github.com/Comfy-Org/workflow_templates/blob/main/templates/video_wan_animate2.json)
