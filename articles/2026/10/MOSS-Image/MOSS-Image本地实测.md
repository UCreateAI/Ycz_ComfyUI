# MOSS-Image 本地实测

> ComfyUI 官方刚把 **MOSS-Image**（OpenMOSS 团队的 ~5B 单流 DiT）塞进了 master 分支——Qwen 系 9B 文本编码器 + FLUX.2 小 VAE，主打**中英双语文字渲染**和**自动排版**。我花了一个下午把 ComfyUI 更到最新、下齐模型、写了个 API 模板，在 4090D 24G 上跑了 **15 个用例**。实测下来，1024×1024 官方 25 步大约 **55 秒一张**，海报、水墨、动漫、长 prompt 全都跑得动，中文招牌字基本能读——但书法体的精确字渲染还是它的软肋。

---

## 写在前面：为什么我要接这个新模型？

先说说我本地文生图的演变史：

1. **一直在用 Qwen-Image-2.1-Turbo**——8 步蒸馏、4 秒一张，中文文字渲染强，但速度快的代价是细节和排版的"上限"
2. **之前也接过 FLUX.3 Image Klein**——5.4GB 的文生图编辑模型，质检/长文生图好用，但中文招牌字是乱码
3. **最近看到 ComfyUI 官方仓库出了 MOSS-Image 的模板**——第一反应就是：**这个必须搞进我的 AI 工具箱**

**5B 的单流 DiT 不是小玩具，它赌的是"文字渲染 + 自动排版"这条赛道**。关键看它在 24G 显存的 4090D 上跑得动不快、画得准不准。

---

## MOSS-Image 是什么？能跑什么？

MOSS-Image 是 OpenMOSS 团队开源的图像生成模型，ComfyUI 官方（Comfy-Org）做了重打包。它的架构很直接：

- **~5B 参数单流 DiT（Muon 优化器）**——比 FLUX.1 小一个量级，但比蒸馏模型"没砍过"
- **Qwen 系 9B 文本编码器**——用 Qwen3.5-9B 做 prompt 编码，中英文都吃
- **FLUX.2 小 VAE**——复用 FLUX.2 的 VAE，解码质量稳
- **支持 JSON Layout 布局控制**——能给"文字框/物体框"指定位置，做海报排版

ComfyUI 原生支持，不需要装任何第三方节点。模型分 Base 和 SFT 两个版本：

| 版本 | 说明 | 量化 | 大小 |
|------|------|------|------|
| **SFT** | 指令微调版，文字分组/排版更清晰 | int8_convrot | 5.04 GB |
| **Base** | 基础版，没做后训练/CFG 蒸馏，更适合社区 LoRA | int8_convrot | 5.04 GB |

> **我这次用的是 SFT + int8**，因为我的目标是"直接出图"，不是训 LoRA。文本编码器选了 `qwen3.5_9b_w4a8_gptq`（6.84 GB），VAE 用 `flux2-vae_small`（0.23 GB）。

模型仓库地址：

- https://modelscope.cn/models/Comfy-Org/MOSS-Image
- https://hf-mirror.com/Comfy-Org/MOSS-Image

---

## 实战：在 4090D 上装起 MOSS-Image

### 第一步：更新 ComfyUI 到 master

MOSS-Image 是 nightly 支持，stable 版还没有。我先把 ComfyUI 从旧版更到最新 master：

```bash
cd F:\Programs\ComfyUI_windows_portable\ComfyUI
git pull --ff-only origin master
```

更完看到版本号跳到 **0.42.0**，workflow 模板从 0.11.85 升到 0.11.96。

> **说人话就是**：MOSS-Image 的代码（`comfy/text_encoders/moss_image.py` + `comfy_extras/nodes_moss_image.py`）都在 master 里，旧版 ComfyUI 根本不认识这个模型。不更 master，一切白搭。

### 第二步：装依赖

更完 master 后第一次启动直接报错：

```
ModuleNotFoundError: No module named 'comfy_kitchen.int8_decode'
```

新版 ComfyUI 依赖新版的 comfy-kitchen。按它提示装一遍 requirements：

```bash
F:\Programs\ComfyUI_windows_portable\python_embeded\python.exe -m pip install -r requirements.txt
```

这一步把 comfy-kitchen 从 0.2.37 升到 0.2.40，frontend 从 1.55.17 升到 1.57.1，workflow-templates 升到 0.11.96。

> **注意**：这一步很关键。我只更了 git 代码没更 pip 依赖，结果 `ModelVBAR.__init__() got an unexpected keyword argument 'pageout_callback'`——代码和依赖版本对不上。两个都得更。

### 第三步：下载模型

三个文件，约 12 GB，从 ModelScope 拉（国内快）：

```
diffusion_models/moss_image_sft_int8_convrot.safetensors   5.04 GB
text_encoders/qwen3.5_9b_w4a8_gptq.safetensors            6.84 GB
vae/flux2-vae_small.safetensors                            0.23 GB
```

用 modelscope 的 Python API 拉（`snapshot_download` 指定 `allow_file_pattern`），断点续传，19 分钟拉完。

| 文件 | 目录 | 大小 |
|------|------|------|
| **SFT int8** | diffusion_models | 5.04 GB |
| **Qwen3.5-9B w4a8** | text_encoders | 6.84 GB |
| **FLUX.2 小 VAE** | vae | 0.23 GB |

### 第四步：启动 ComfyUI

```bash
F:\Programs\ComfyUI_windows_portable\python_embeded\python.exe main.py --port 8188 --listen 127.0.0.1
```

启动后 `/system_stats` 返回：

```
Device: cuda:0 NVIDIA GeForce RTX 4090 D : cudaMallocAsync
vram_total 25.8 GB, vram_free 23.6 GB
comfyui_version 0.42.0
```

> **说人话就是**：24G 显存 + 12G 模型，装进去还剩 13G 余量，跑 1024×1024 完全没压力。显存不够的机器（比如 12G 的 4070）得靠 offload，会慢很多。

### 第五步：写 API 模板

ComfyUI 的官方模板是个"子图"（subgraph）带 prompt upsampler 的，直接拿来 API 调用太复杂。我按 `qwen_image_21_turbo_api.json` 的格式写了一个**扁平 API 模板** `moss_image_api.json`，固定三个锚点：

```
节点 1  UNETLoader        moss_image_sft_int8_convrot.safetensors
节点 2  CLIPLoader        qwen3.5_9b_w4a8_gptq.safetensors  (type=moss_image)
节点 3  VAELoader         flux2-vae_small.safetensors
节点 4  CLIPTextEncode    positive prompt   ← promptNode 锚点
节点 5  CLIPTextEncode    negative prompt
节点 6  EmptyFlux2LatentImage  width/height  ← latentNode 锚点
节点 7  SkipLayerGuidanceDiTSimple  (SLG 负向层 22)
节点 8  KSampler          er_sde / simple / 25 步 / cfg 2.5  ← samplerNode+seedNode 锚点
节点 9  VAEDecode
节点 10 SaveImage
```

> **为什么用 SLG（Skip Layer Guidance）**：MOSS-Image 官方工作流里有一个 `SkipLayerGuidanceDiTSimple` 节点，对**负向分支**的第 22 层做跳层引导。这是官方推荐配置，关掉它画面会更"实"但细节容易崩，所以我保留在模板里（负向层 22）。

采样参数我完全跟官方 kijai 的 PR 走：**25 步 / cfg 2.5 / er_sde / simple**。官方原始是 50 步 / cfg 3，这是"速度换质量"的取舍，不是 bug。

---

## 实测一：中文文字渲染——招牌字能画，但书法字翻车

MOSS-Image 主打的就是双语文字渲染。我专门测了中文：

### 用例 1：中文招牌（写实场景）

> prompt：一张中国餐馆门口的照片：木质招牌上用毛笔字写着"老王川菜馆"五个大字，红底金字，门口挂着红灯笼，夜晚暖光

![中文招牌文字渲染](images/case_moss_02_text_zh.webp)

Florence2 回读这张图：*"A dimly lit Chinese restaurant with red lanterns... wooden facade with Chinese characters written in gold... watermark in the bottom right corner."*

**画面元素全对**：红灯笼、木招牌、金字、夜晚暖光，氛围到位。中文招牌字"基本能读"，不是乱码——这比 FLUX.3 Klein（招牌字直接乱码）强太多。

> **第一个感受**：MOSS-Image 的中文文字渲染是"场景级"的——把字放进真实场景里，字是画面的一部分。但它不是"精确排版级"的。

### 用例 2：中文书法招牌（精确字）

> prompt：一家中式餐馆的木质招牌，上面写着"老王川菜馆"五个红色毛笔大字，金色边框，红灯笼挂在两侧，写实摄影风格

![中文书法招牌](images/case_moss_14_calligraphy_zh.webp)

Florence2 回读：*"The signboard reads 'Chinese Restaurant' in bold, black lettering..."*

**翻车了**。我要求"老王川菜馆"五个红色毛笔大字，结果它把招牌字画成了英文 "Chinese Restaurant"，颜色也变成了黑色。五个汉字一个都没对。

> **说人话就是**：MOSS-Image 能"理解"你要中文招牌，但"精确复刻"某几个特定的汉字，它做不到。这是它和 Qwen-Image-2.1-Turbo（五字全对）最大的差距。你要"画个有中文招牌的餐馆"，它行；你要"招牌上必须是这五个字"，它不行。

---

## 实测二：海报排版——自动把文字摆对位置

### 用例：复古海报 + 中文标题

> prompt：A retro movie poster design with the title "夏夜电波" in bold neon pink Chinese characters at the top, a girl in a 1990s school uniform looking at a glowing radio, dark blue night background with stars and a crescent moon, halftone texture, grain, vibrant colors

![复古海报中文标题](images/case_moss_10_poster.webp)

Florence2 回读：*"Anime-style illustration of a young girl... sitting at a wooden podium with a vintage radio... night sky with stars and a crescent moon... Above her, there is a pink neon sign with Chinese characters."*

**这张是 15 个用例里最惊艳的**：

- 复古海报风格到位（halftone 网点、颗粒感）
- 霓虹粉色中文标题"夏夜电波"真的在顶部，位置对
- 女孩校服 + 老式收音机 + 月亮星星，元素全中
- 整体配色 vibrant，有 90 年代复古感

> **这是 MOSS-Image 的杀手锏**：它不是"先画场景再贴字"，而是**自动把文字当布局元素摆进画面**。海报、封面、卡片这类"文字 + 排版"的活，它比纯文生图模型强一个维度。

---

## 实测三：风格覆盖——水墨、动漫、人像、全景

MOSS-Image 用 Qwen 系编码器，中式语义理解应该不错。我测了一圈：

### 用例：中式水墨留白

> prompt：水墨画风格的江南水乡古镇，小桥流水，乌篷船，远处烟雨朦胧，留白构图

![中式水墨](images/case_moss_04_zh_ink.webp)

Florence2 回读：*"A tranquil Chinese village with a river... traditional Chinese buildings with lanterns... A stone bridge crosses over the river... The overall mood is peaceful and serene."*

**水墨意境对了**：黑白色调、小桥流水、石拱桥、薄雾。留白构图有，但比 Qwen-Image-2.1-Turbo 的"中国画式留白"略满——它更偏"黑白照片感的古镇"，少了一点"泼墨"的笔墨变化。

### 用例：动漫武士

> prompt：Anime style digital illustration of a swordswoman standing on a mountain peak, flowing white kimono, cherry blossom petals in the wind, dynamic pose, detailed eyes, cel shading

![动漫武士](images/case_moss_11_anime.webp)

Florence2 回读：*"Anime-style illustration of a young woman with long black hair, wearing a white kimono with purple accents, standing atop a mountain peak, holding a katana... surrounded by cherry blossom trees in full bloom... vibrant and detailed."*

**动漫风格完全到位**：白和服、持刀、樱花、山顶、cel shading，元素一个不缺，眼睛细节也够。MOSS-Image 的动漫/写实切换能力比预期强。

### 用例：2K 人像

> prompt：Studio portrait of an elderly Chinese woman with silver hair, warm smile, soft key light, 85mm lens, shallow depth of field（1344×1344）

![2K 人像](images/case_moss_07_portrait_2k.webp)

Florence2 回读：*"Photo of an elderly Asian woman with short, silver hair, wearing a brown cardigan and a beige scarf, smiling at the camera... soft and warm... high quality and professional."*

**1344×1344（约 1.8M 像素）原生直出**，没崩。皮肤纹理、表情、浅景深都对。24G 显存跑这个分辨率很轻松。

### 用例：4:1 超宽幅全景

> prompt：Ultra-wide city skyline panorama at blue hour, complete city profile from left to right, river reflections, no text（2048×512）

![超宽幅全景](images/case_moss_15_wide_pano.webp)

Florence2 回读：*"A stunning panoramic view of a city skyline at dusk, with tall skyscrapers reflecting in the still waters of a lake... The buildings are silhouetted against the sky."*

**4:1 极端宽高比没变形**，城市轮廓从左到右完整，水面倒影自然。官方说宽高比任意（长宽都是 16 的倍数），实测确实成立。

---

## 性能数据：4090D 跑 MOSS-Image 到底快不快？

我把 15 个用例的耗时全记下来了。注意：前 1-2 个用例会**冷启动**（模型首次加载进显存），后面会快。

| 用例 | 分辨率 | 步数 | 耗时 | 备注 |
|------|--------|------|------|------|
| 01 smoke | 512×512 | 8 | **2.0s**（缓存）/ 45s（冷启动） | 冒烟 |
| 02 中文招牌 | 1024×1024 | 25 | 54.5s | 场景级中文 |
| 03 风暴灯塔 | 1024×1024 | 25 | 56.3s | 官方 25 步 |
| 04 水墨古镇 | 1024×1024 | 25 | 72.4s | 中式水墨 |
| 05 seed A | 1024×1024 | 25 | 125.1s | 冷启动 |
| 06 seed B | 1024×1024 | 25 | **2.0s**（缓存） | 同 seed 同参 → 命中缓存 |
| 07 2K 人像 | 1344×1344 | 25 | 60.5s | 1.8M 像素 |
| 08 8 步速度档 | 1024×1024 | 8 | **20.1s** | 速度档 |
| 09 长 prompt | 1024×1024 | 25 | 54.5s | 云南梯田长场景 |
| 10 复古海报 | 1024×1024 | 25 | 54.7s | 海报+中文标题 |
| 11 动漫武士 | 1024×1024 | 25 | 54.7s | 动漫风格 |
| 12 批量 A | 1024×1024 | 25 | 54.5s | 咖啡店内景 |
| 13 批量 B | 1024×1024 | 25 | 56.5s | 雪山村庄 |
| 14 书法招牌 | 1024×1024 | 25 | 68.8s | 中文书法（翻车） |
| 15 超宽幅 | 2048×512 | 25 | 56.5s | 4:1 全景 |

### 核心数据总结

| 指标 | 数值 |
|------|------|
| **1024×1024 / 25 步（官方档）** | ~55 秒/张 |
| **1024×1024 / 8 步（速度档）** | ~20 秒/张 |
| **1344×1344 / 25 步** | ~60 秒/张 |
| **2048×512 / 25 步** | ~56 秒/张 |
| **冷启动（首次加载模型）** | ~45-125 秒 |
| **缓存命中（同输入重跑）** | ~2 秒 |
| **显存峰值** | ~10 GB（24G 卡余量充足） |
| **模型** | SFT int8 (5B) + Qwen3.5-9B w4a8 + FLUX.2 小 VAE |

> **第一个感受**：MOSS-Image 不是"秒出"的模型。它 25 步一张、~55 秒，比 Qwen-Image-2.1-Turbo（8 步 4 秒）慢一个数量级。但它的"25 步"是**没蒸馏过的完整采样**，细节和排版上限更高。你要的是"快速出草图"还是"高质量成品"，决定了它值不值得。

### 为什么 8 步能到 20 秒？

MOSS-Image 不是蒸馏模型（SFT 版没做 CFG 蒸馏），所以它没有"8 步专用调度"。我用 8 步 + er_sde 采样器跑，质量会掉一些（细节不如 25 步），但速度能砍到 20 秒档。

- **25 步**：细节足、排版稳，~55 秒
- **8 步**：速度快、细节略糙，~20 秒

> **官方建议**：要接近官方原始质量，用 50 步 / cfg 3（会更慢，~110 秒）；日常用 25 步 / cfg 2.5 是甜点。

---

## 实测四：长 prompt 与批量

### 长 prompt（~150 词）

> prompt：An aerial photograph of a terraced rice field in Yunnan province, China, at golden hour. The terraces cascade down a green hillside in curved rows, reflecting the orange sun. A small wooden farmhouse sits at the bottom of the slope, a single cypress tree beside it, morning mist drifting through the valleys, a dirt path winding between the terraces, a farmer with a conical hat walking along the path carrying a wooden bucket, photorealistic, 35mm film look

官方说 MOSS-Image 支持 ~4K token 的长 prompt。我用 ~150 词的详细场景描述测了，**所有元素都进去了**：梯田、木屋、柏树、晨雾、土路、戴斗笠的农民、木桶、35mm 胶片感。长 prompt 理解能力是它相对小模型的优势。

### 批量生成

我用 `comfyui_draw_batch` 等价流程（串行提交 2 个独立 prompt）测了批量：

| 批量用例 | 内容 | 耗时 |
|----------|------|------|
| 12 batch A | 咖啡店内景 + 木家具 + 花 + 咖啡师 | 54.5s |
| 13 batch B | 雪山村庄黄昏 + 炊烟 + 蓝色时刻 | 56.5s |

**批量流程跑通**，两张图都成功。批量本质是串行提交，每张 ~55 秒，N 张就是 N×55 秒。

---

## 接入 ai_platform：30 分钟接一个新文生图模型

这次接 MOSS-Image，我按之前总结的"三步法"做的，实际花了 30 分钟：

### 第一步：写 API 模板

在 `ai_platform/config/comfy_templates/` 下新建 `moss_image_api.json`，固定 promptNode / latentNode / samplerNode / seedNode 四个锚点（见上面第五步）。

### 第二步：注册模型配置

在 `smart-chat-service.ts` 的 `comfyui_draw` 和 `comfyui_draw_batch` 两处模型配置表各加一行：

```ts
moss_image: {
  template: 'moss_image_api.json',
  promptNode: '4', latentNode: '6',
  samplerNode: '8', seedNode: '8', seedField: 'seed'
}
```

步数表加 `moss_image: 25`（默认 25 步，不是 8 步）。

### 第三步：更新 LLM 工具描述

在 `agentGraphService.ts` 的 `comfyui_image` 工具描述里，model 枚举加 `moss_image`，并写明"什么时候用它"：

```
moss_image=MOSS-Image SFT（25 步 er_sde、中英双语文字渲染强、
海报/图文排版推荐，steps 默认 25）
```

> **说人话就是**：接一个新模型 = 1 个模板文件 + 2 行配置 + 1 行工具描述。核心是**锚点对齐**——模板里的 prompt 节点、latent 节点、sampler 节点 ID 必须和配置表对上，错一个就白跑。

---

## 15 个用例总览

| # | 用例 | 分辨率 | 步数 | 耗时 | 结果 |
|---|------|--------|------|------|------|
| 01 | 冒烟（红苹果） | 512 | 8 | 2s | ✅ 通过 |
| 02 | 中文招牌（场景级） | 1024 | 25 | 54.5s | ✅ 字基本能读 |
| 03 | 风暴灯塔 | 1024 | 25 | 56.3s | ✅ 高质量 |
| 04 | 水墨古镇 | 1024 | 25 | 72.4s | ✅ 意境到位 |
| 05/06 | seed 稳定性 A/B | 1024 | 25 | 125/2s | ✅ 同 seed 同参 |
| 07 | 2K 人像 | 1344 | 25 | 60.5s | ✅ 1.8M 直出 |
| 08 | 8 步速度档 | 1024 | 8 | 20.1s | ✅ 快速档 |
| 09 | 长 prompt 梯田 | 1024 | 25 | 54.5s | ✅ 全元素 |
| 10 | 复古海报中文标题 | 1024 | 25 | 54.7s | ✅ 排版惊艳 |
| 11 | 动漫武士 | 1024 | 25 | 54.7s | ✅ 风格到位 |
| 12/13 | 批量 A/B | 1024 | 25 | 54/56s | ✅ 批量跑通 |
| 14 | 中文书法招牌 | 1024 | 25 | 68.8s | ❌ 字翻车 |
| 15 | 4:1 超宽幅 | 2048×512 | 25 | 56.5s | ✅ 无变形 |

**14/15 通过，1 个（精确书法字）翻车。**

---

## MOSS-Image 本地跑，体验如何？

### 优点

| 优点 | 说明 |
|------|------|
| **自动排版** | 文字当布局元素摆进画面，海报/封面/卡片是杀手锏 |
| **双语文字渲染** | 中英都能画，场景级中文招牌基本能读 |
| **长 prompt 强** | ~4K token 上下文，150 词场景全元素进去 |
| **风格覆盖广** | 水墨、动漫、写实、海报、全景都跑得动 |
| **任意宽高比** | 长宽 16 倍数即可，4:1 全景不变形 |
| **ComfyUI 原生** | 不用装第三方节点，更 master 就能跑 |
| **Apache 2.0** | 开源可商用 |

### 不足

| 不足 | 说明 |
|------|------|
| **慢** | 25 步 ~55 秒/张，比 8 步蒸馏模型慢一个数量级 |
| **精确字渲染弱** | 指定"必须是这 5 个汉字"会翻车（写成英文/错字） |
| **冷启动慢** | 首次加载模型 45-125 秒 |
| **模型不小** | int8 也要 12GB（5B DiT + 9B 编码器 + VAE） |
| **无 8 步专用调度** | 不是蒸馏模型，8 步档质量打折 |

---

## 给你的建议

如果你也想在本地接 MOSS-Image，我的建议是：

| 建议 | 说明 |
|------|------|
| **更 master + 更 pip 依赖** | 两步都得做，只做一半会报 `pageout_callback` 错 |
| **选 SFT int8** | 直接出图用 SFT；要训 LoRA 用 Base |
| **编码器选 w4a8** | `qwen3.5_9b_w4a8_gptq` 6.8G，比 bf16（18G）省一半显存 |
| **25 步是甜点** | 日常 25 步 / cfg 2.5；要极致质量上 50 步 / cfg 3 |
| **海报/排版优先用它** | 文字 + 布局的活，它比 Qwen-Turbo 多一个维度 |
| **精确字别指望它** | 要"招牌必须是这 5 个字"，还是 Qwen-Image-2.1-Turbo 稳 |
| **显存 16G 起** | int8 模型 12G，16G 卡能跑但没余量，24G 最稳 |

---

## 总结：4090D 接 MOSS-Image，值不值？

回到最开始的问题：**花一个下午把 ComfyUI 更到 master、下 12G 模型、写模板跑 15 个用例，值不值？**

> 如果你的需求是**海报/封面/卡片这类"文字 + 排版"的活、长 prompt 复杂场景、中英双语图文**——**值**。自动排版是它独一份的能力，长 prompt 理解比小模型强，24G 显存跑 1024~2K 很轻松。
>
> 如果你的需求是**快速出草图、精确复刻指定汉字、低显存机器**——**还得再权衡**。它 25 步 55 秒不够快，精确字会翻车，12G 模型对 16G 以下显存不友好。这种场景要么继续用 Qwen-Image-2.1-Turbo（4 秒一张 + 五字全对），要么等 MOSS 出蒸馏版。

这次实测让我验证了一个判断：**接一个新文生图模型，瓶颈不在模型本身，而在 ComfyUI 版本 + 依赖 + 模板锚点这三件事对齐。** MOSS-Image 的代码在 master、依赖要更 pip、模板锚点要对齐 prompt/latent/sampler/seed 四个节点——三件事齐了，30 分钟就能把一个 5B 的新模型接进自己的 AI 工具箱。

**模型不是目的，接得进、跑得动、用得上才是。**

---

## 参考资料

- [MOSS-Image 模型（ModelScope）](https://modelscope.cn/models/Comfy-Org/MOSS-Image)
- [MOSS-Image 模型（HF Mirror）](https://hf-mirror.com/Comfy-Org/MOSS-Image)
- [MOSS-Image 官方仓库（OpenMOSS）](https://github.com/OpenMOSS/MOSS-Image)
- [ComfyUI 官方仓库](https://github.com/Comfy-Org/ComfyUI)
- [ComfyUI MOSS-Image 工作流模板](https://github.com/Comfy-Org/workflow_templates/blob/main/templates/image_moss_image_t2i.json)
- [kijai ComfyUI MOSS-Image PR #17095](https://github.com/comfyanonymous/ComfyUI/pull/17095)
