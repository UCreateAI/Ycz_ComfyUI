# MiniMax H3 Image 实测

> MiniMax 把 H3 从视频做到了静态图：**一个 21GB 的 int8 扩散模型 + 25GB 的 Qwen3-VL 文本编码器**，6 步、CFG=1，就能直出一千六百万像素的成品图。ComfyUI master 已经原生支持，不用装任何自定义节点。我在 24G 显存的 4090D 上跑了 14 个用例——中文招牌、教育信息图、杂志封面、人像毛孔、水墨山水、4:1 全景全部通过，**文字一次写对，细节也可以。代价是：每张 22~31 秒，显存吃满 24G，磁盘占 45.9GB。

---

## 写在前面：为什么我要试这个模型

先交代一下我的本地出图工具箱，现在已经有点"分工"的意思了：

1. **Z-Image Turbo**——3 秒一张，批量草图、图标、快速试错，人物图不错
2. **Krea2**——艺术效果图不错
2. **Qwen-Image-2.1**——中文文字渲染，图片编辑的性价比之王
3. **FLUX.3 Image Klein**——画质和人物编辑不换脸
4. **MOSS-Image**——海报、图文排版、中英双语

那还缺什么？缺一个**"高分辨率成品图"**的位置。

之前的做法是：小图快速出，挑一张再放大。但放大终究是猜细节，木纹、皮肤、文字边缘都会变软。MiniMax H3 Image 的卖点正好戳在这里：**原生支持 4096*4096 图片生成，6 步蒸馏。

---

## MiniMax H3 Image 是什么？

说人话：**它是 MiniMax H3 视频模型的"静止图兄弟"**。共用 Qwen3-VL 32B 文本编码器，但扩散主干和 VAE 是专门为静态图重新做的。

| 项目 | 说明 |
|------|------|
| 权重来源 | `Comfy-Org/MiniMax-H3-Image`（Comfy 官方重新打包） |
| ComfyUI 支持 | master `ede4e5fe`（`feat: Support MiniMax-H3-image`）起原生支持 |
| 采样 | **6 步 PDD 蒸馏，euler + simple，CFG=1**（负向提示词无效） |
| 画布 | 节点按 2048×2048 面积调优，有效区间约 4~20MP，官方建议 16MP |
| Latent | `[1, 24, 1, H/16, W/16]` 的单帧，24 通道 |
| 特长 | 高分辨率细节、摄影质感、长提示词、海报/版式/文字 |
| 附带能力 | 同一个节点接参考图就是**图像编辑**（prompt 里用 `<Picture 1>` 指代） |

> **注意**：这里说的 4MP 是本文的测试上限（2048×2048）。官方模板默认从 4MP 起步，推荐 16MP；但 24G 卡跑 16MP 的耗时和显存我没测，本文所有数据都在 **≤2048×2048** 范围内。

---

## 实战：把 ComfyUI 更新到能跑 H3 Image

### 第一步：更新 ComfyUI 到 master

原生支持是 11 月 10 日才合进去的，老版本打开工作流会提示节点不存在。

```bash
cd F:\Programs\ComfyUI_windows_portable\ComfyUI
git fetch origin master
git pull --ff-only origin master
```

更新前后：

```
5f415e31 (11-04)  →  0228a9d7 (11-10)
comfyui_version: 0.45.0
```


在模板库搜索 MiniMax H3 Image 模板，或直接下载工作流：文生图：https://github.com/Comfy-Org/workflow_templates/blob/main/templates/image_minimax_h3_image_t2i.json
图像编辑：https://github.com/Comfy-Org/workflow_templates/blob/main/templates/image_minimax_h3_image_edit.json3. 按模板提示下载模型，并按指定位置存放模型下载：
Hugging Face：https://huggingface.co/Comfy-Org/MiniMax-H3-Image
ModelScope 国内：https://modelscope.cn/models/Comfy-Org/MiniMax-H3-Image


### 第二步：下载三个文件

```
ComfyUI/models/
├── diffusion_models/minimax_h3_image_pruned_int8_convrot.safetensors   19.5 GB
├── text_encoders/qwen3vl_32b_minimax_h3_int8_convrot.safetensors       25.3 GB
└── vae/minimax_h3_image_vae_fp16.safetensors                            1.09 GB
```

合计 **45.9GB**。用 HF 镜像下载（hf-mirror 实测约 5~10MB/s，两个文件并行拉）：

```python
import os
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
from huggingface_hub import hf_hub_download

hf_hub_download("Comfy-Org/MiniMax-H3-Image",
                "diffusion_models/minimax_h3_image_pruned_int8_convrot.safetensors",
                local_dir=r"F:\Programs\ComfyUI_windows_portable\ComfyUI\models")
# 文本编码器 / VAE 同理
```

> **说人话就是**：这三个文件缺一不可。文本编码器不能拿别的 Qwen3-VL 顶替，VAE 也不是视频版那个——H3 Image 有自己的一套。

### 第三步：8 个节点的工作流


文生图：

![alt text](images/image.webp)

![alt text](images/img_00035_.webp)

人物勉强过关，生成高清人物时，放大有瑕疵。

多图编辑：

![alt text](images/image-1.webp)

![alt text](images/img_00050_.webp)

复杂的多参考能完成，但是进一步更多复杂文字会崩，不稳定。个人评价 图片编辑 不如 qwen image 2.1.

虽然能在多时间内生成4096*4096的图片，感觉是所有生成 4096*4096图片综合最好的，
---


## 实测：14 个用例，14 个通过

按 **2048×2048 上限**重新定尺寸：

| # | 用例 | 尺寸 | 像素 | 耗时 |
|---|------|------|------|------|
| 001 | 基础连通冒烟 | 2048×2048 | 4.19MP | 28.6s* |
| 002 | 英文海报文字渲染 | 2048×2048 | 4.19MP | 30.6s |
| 003 | 中文招牌书法字 | 2048×2048 | 4.19MP | 30.6s |
| 004 | 中文教育信息图 | 1536×2048 | 3.15MP | 28.6s |
| 005 | 水墨山水意境 | 2048×1152 | 2.36MP | 27.1s |
| 006 | 赛博朋克城市夜景 | 2048×1152 | 2.36MP | 26.5s |
| 007 | 写实人像皮肤细节 | 1440×2048 | 2.95MP | 24.7s |
| 008 | 产品白底棚拍 | 2048×2048 | 4.19MP | 28.6s |
| 009 | 超宽幅城市全景 4:1 | 2048×512 | 1.05MP | 22.6s |
| 010 | 1080P 城市夜景 | 2048×1152 | 2.36MP | 28.6s |
| 011 | 3MP 中文杂志封面 | 1536×2048 | 3.15MP | 29.1s |
| 012 | 2048² 细节上限 | 2048×2048 | 4.19MP | 28.6s |
| 013 | 种子复现性 | 1536×1536 | 2.36MP | 26.5s |
| 014 | 低分辨率对照 | 1024×1024 | 1.05MP | 22.5s |


---

## 实测一：1MP 和 4MP，差的不只是像素

同一句 prompt、同一个 seed 42，只改尺寸。


![4MP 基础冒烟](images/h3i_001_.webp)


原木的纹理、屋檐的积雪厚度、门廊的桌椅、灯罩下的光晕、飘雪的前后景深全都出来了


---

## 实测二：文字渲染，中文一次全对

这是我最意外的部分。之前中文文字渲染我只信 Qwen-Image-2.1-Turbo，这次 H3 直接对上了。

### 中文招牌（5 字全对）

![中文招牌书法字](images/h3i_003_.webp)

**"老王川菜馆"五个字一个没错**，红字金边、木纹、灯笼、门框都对。这个难度其实不低——招牌是斜视角度，字还要保持书法结构。

### 中文教育信息图

![中文教育信息图](images/h3i_004_.webp)

"光合作用"、"吸收阳光"、"吸收水分"、"释放氧气"、"植物的能量工厂"——**5 组文字全对**，三个步骤框 + 箭头 + 底部总结框的版式也没乱，手绘课堂笔记风格。

### 3MP 中文杂志封面

![中文杂志封面](images/h3i_011_.webp)

大标题"科技未来"、底部"算力 / 模型 / 创作"三栏，蓝色调、留白、图片框的位置都符合杂志封面逻辑。

> **评价**：H3 Image 的中文文字能力已经和 Qwen-Image-2.1-Turbo 同一档，而且在 3~4MP 下版式更稳。如果你的需求是"海报/封面/信息图一次成型"，它值得进候选名单。

---

## 实测三：人像、产品、风格、全景

### 写实人像

![写实人像皮肤细节](images/h3i_007_.webp)

毛孔、皱纹、胡茬、头发的高光都到位，皮肤不是"磨皮假脸"。细看眉毛附近有一点点糊，但整体已经是商业可用级别。

### 产品白底

![产品白底棚拍](images/h3i_008_.webp)

纯白背景干净，充电盒和耳机的材质反射合理。耳机本体的几何略有"设计发挥"，做电商主图建议多出几张挑。

### 水墨山水

![水墨山水意境](images/h3i_005_.webp)

墨色浓淡、云雾层次、留白都对中国画的味道，不是"灰蒙蒙的滤镜"。

### 色彩风格 + 城市

![赛博朋克城市夜景](images/h3i_006_.webp)

![1080P 城市夜景](images/h3i_010_.webp)

霓虹、雨夜反射、车流光轨都能打；夜景的高光没有大面积过曝。

### 4:1 超宽全景

![超宽幅城市全景](images/h3i_009_.webp)

2048×512 的极端比例，左右边缘没有拉伸变形，天际线完整。

### 2048*2048 测试

![2048*2048 测试](images/h3i_012_.webp)

青绿山水、亭台人物、渔船、松针、印章——信息量越大，越能看出它的底子。

---

## 性能数据：RTX4090D上 20~30 秒一张4百万像素图片，显存吃满，需要共享GPU内存

[INFO] Model MiniMaxH3Image prepared for dynamic VRAM loading. 19999MB Staged. 0 patches attached. Force pre-loaded 210 weights: 1175 KB.
100%|████████████████████████████████████████████████████████████████████████████████████| 6/6 [00:20<00:00,  3.47s/it]
[INFO] Comfy model compiler graph breaks: 1, rogues: 0
[INFO] 0 models unloaded.
[INFO] Model MiniMaxH3ImageVAE prepared for dynamic VRAM loading. 1114MB Staged. 0 patches attached. Force pre-loaded 104 weights: 153 KB.
[INFO] Prompt executed in 24.78 seconds

[INFO] Model MiniMaxH3Image prepared for dynamic VRAM loading. 19999MB Staged. 0 patches attached. Force pre-loaded 210 weights: 1175 KB.
100%|████████████████████████████████████████████████████████████████████████████████████| 6/6 [00:16<00:00,  2.82s/it]
[INFO] Comfy model compiler graph breaks: 0, rogues: 0
[INFO] Requested to load MiniMaxH3ImageVAE
[INFO] Model MiniMaxH3ImageVAE prepared for dynamic VRAM loading. 1114MB Staged. 0 patches attached. Force pre-loaded 104 weights: 153 KB.
[INFO] Prompt executed in 50.79 seconds

4096*4096图片50秒完成，还不错（速度很可以)

[INFO] Model MiniMaxH3Image prepared for dynamic VRAM loading. 19999MB Staged. 0 patches attached. Force pre-loaded 210 weights: 1175 KB.
100%|████████████████████████████████████████████████████████████████████████████████████| 6/6 [00:19<00:00,  3.18s/it]
[INFO] Comfy model compiler graph breaks: 1, rogues: 0
[INFO] Model MiniMaxH3ImageVAE prepared for dynamic VRAM loading. 1114MB Staged. 0 patches attached. Force pre-loaded 104 weights: 153 KB.
[INFO] Prompt executed in 27.04 seconds

如果缓存同样提示词，4096*4096图片接近30秒完成，相当的猛（目前见过的能生成 4096*4096开源模型中速度最快的）
而且输出图片的多样化也不错。但是不要高兴的太早，个人感觉4096*4096的有效性并不好。全身人物像4k高清图片居然还是有瑕疵和模糊。正常2k图片都比该模型生成的4096*4096图片感觉更好。蒸馏的原因？
---

## 体验：优点和不足

### 优点

| 优点 | 说明 |
|------|------|
| **原生支持** | ComfyUI master 自带节点，不用装插件 |
| **6 步出图** | 蒸馏到位，CFG=1，没有调参负担 |
| **中文文字强** | 招牌/信息图/杂志封面全部一次通过 |
| **一个模型两种活** | 接参考图就是编辑，后续可扩展 |

### 不足

| 不足 | 说明 |
|------|------|
| **吃显存** | 24G 卡跑满，还需要内存（共享GPU内存) |
| **低分辨率吃亏** | 1MP 明显发平，不建议低于 2MP |
| **CFG 固定 1** | 负向提示词完全无效，别浪费 token |
| **官方建议 16MP** | 24G 卡上 16MP 可以 |

---

## 给你的建议

| 建议 | 说明 |
|------|------|
| **先看显存** | 24G 是底线，低于这个数会频繁换入换出 |
| **别用 1024** | 起步 2048×2048，否则细节优势发挥不出来 |
| **文字类需求优先试** | 中文招牌、信息图、封面，H3 的成功率很高 |
| **批量试错交给 Qwen/Z-Image** | 先用快模型定构图和 prompt，再用 H3 出成品 |
| **负向提示词留空** | CFG=1，写了也不生效 |
| **宽高取 32 的倍数** | 2048×2048 / 1536×2048 / 2048×1152 都是安全值 |
| **编辑能力可以期待** | 同一个节点接 `<Picture 1>` 就能改图，后续接进平台 |


总结就是：突出的亮点是 4096*4096图片生成速度，质量也还行。但是个人感觉实用性不强，虽然超高像素下，人像复杂提示词还可以。但是普通手写提示词表现不佳，人物图片脸容易崩，没有特别的优势。开源图片编辑模型对比中，个人感觉明显不如qwen image 2.1开源版本。

---


---

## 参考资料

- [Comfy-Org / MiniMax-H3-Image（HF 镜像）](https://hf-mirror.com/Comfy-Org/MiniMax-H3-Image)
- [MiniMaxAI / MiniMax-H3-Image 原版权重](https://huggingface.co/MiniMaxAI/MiniMax-H3-Image)
- [ComfyUI 原生支持提交（ede4e5fe）](https://github.com/comfyanonymous/ComfyUI/commit/ede4e5fe)
- [ComfyUI 官方工作流模板](https://github.com/Comfy-Org/workflow_templates)
- [测试用例来源：ai_test/test_suite/comfyui/image](https://github.com/)

---

*测试环境：RTX 4090D 24GB / Windows / ComfyUI 0.45.0 (master 0228a9d7) / Python 3.11.6 / int8_convrot 权重；所有出图上限 2048×2048，seed 42（复现性用例 seed 1234）。*
