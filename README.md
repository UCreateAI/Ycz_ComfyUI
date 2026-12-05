# 优创造ComfyUI 工作流共享库

这里收集我用 [ComfyUI](https://github.com/comfyanonymous/ComfyUI) 生成的作品，并为每张图片保留**完整可还原的工作流**。

每张图片旁边都有一份同名 `.json`，那就是工作流本体；把 `.json` 或图片直接**拖进 ComfyUI 画布**即可打开并复现。图片本身也内嵌了 `prompt` / `workflow` 元数据（WebP 走 EXIF，PNG 走文本块），所以拖图片同样有效。

- ComfyUI：`0.46.0`（Python 3.11）
- 主要模型：Z-Image Turbo、Krea 2、Qwen-Image 2.1
- 附带自研保存节点：[`YczSaveImages`](custom_nodes/YczSaveImages/README.md)

## 图片精选 · Gallery

每张 WebP 里都内嵌了生成时的 ComfyUI 提示词（EXIF `prompt:` 标签），下面就是按这些提示词整理的分类。共 **1996** 张，每类分页全部展示；点图片或分类名进入第 1 页。

<table>
<tr><td colspan="4" align="left"><a href="gallery/oriental_1.md"><b>东方古韵 · Oriental & Traditional</b></a> — 251 张 / 5 页</td></tr>
<tr><td align="center" valign="top" width="25%"><a href="gallery/oriental_1.md"><img src="img/zimg/img_00079.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/oriental_1.md"><img src="img/zimg/img_01394.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/oriental_1.md"><img src="img/zimg/img_01382.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/oriental_1.md"><img src="img/zimg/img_01395.webp" width="220" loading="lazy"></a></td></tr>
<tr><td colspan="4" align="left"><a href="gallery/anime_1.md"><b>二次元动漫 · Anime & Cartoon</b></a> — 62 张 / 2 页</td></tr>
<tr><td align="center" valign="top" width="25%"><a href="gallery/anime_1.md"><img src="img/zimg/img_00216.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/anime_1.md"><img src="img/zimg/img_00004.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/anime_1.md"><img src="img/zimg/img_00291.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/anime_1.md"><img src="img/zimg/img_01376.webp" width="220" loading="lazy"></a></td></tr>
<tr><td colspan="4" align="left"><a href="gallery/fantasy_1.md"><b>幻想魔法 · Fantasy & Magic</b></a> — 121 张 / 3 页</td></tr>
<tr><td align="center" valign="top" width="25%"><a href="gallery/fantasy_1.md"><img src="img/krea2/img_00014.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/fantasy_1.md"><img src="img/krea2/img_00011.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/fantasy_1.md"><img src="img/krea2/img_00026.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/fantasy_1.md"><img src="img/krea2/img_00091.webp" width="220" loading="lazy"></a></td></tr>
<tr><td colspan="4" align="left"><a href="gallery/scifi_1.md"><b>科幻机械 · Sci-Fi & Machines</b></a> — 64 张 / 2 页</td></tr>
<tr><td align="center" valign="top" width="25%"><a href="gallery/scifi_1.md"><img src="img/krea2/img_00160.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/scifi_1.md"><img src="img/krea2/img_00312.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/scifi_1.md"><img src="img/krea2/img_00124.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/scifi_1.md"><img src="img/zimg/img_00090.webp" width="220" loading="lazy"></a></td></tr>
<tr><td colspan="4" align="left"><a href="gallery/animal_1.md"><b>动物生灵 · Animals</b></a> — 74 张 / 2 页</td></tr>
<tr><td align="center" valign="top" width="25%"><a href="gallery/animal_1.md"><img src="img/krea2/img_00071.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/animal_1.md"><img src="img/krea2/img_00075.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/animal_1.md"><img src="img/krea2/img_00032.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/animal_1.md"><img src="img/krea2/img_00202.webp" width="220" loading="lazy"></a></td></tr>
<tr><td colspan="4" align="left"><a href="gallery/architecture_1.md"><b>建筑空间 · Architecture</b></a> — 41 张 / 1 页</td></tr>
<tr><td align="center" valign="top" width="25%"><a href="gallery/architecture_1.md"><img src="img/krea2/img_00251.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/architecture_1.md"><img src="img/krea2/img_00217.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/architecture_1.md"><img src="img/krea2/img_00189.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/architecture_1.md"><img src="img/krea2/img_00173.webp" width="220" loading="lazy"></a></td></tr>
<tr><td colspan="4" align="left"><a href="gallery/landscape_1.md"><b>山水风景 · Landscape</b></a> — 66 张 / 2 页</td></tr>
<tr><td align="center" valign="top" width="25%"><a href="gallery/landscape_1.md"><img src="img/krea2/img_00193.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/landscape_1.md"><img src="img/zimg/img_00960.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/landscape_1.md"><img src="img/krea2/img_00136.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/landscape_1.md"><img src="img/krea2/img_00002.webp" width="220" loading="lazy"></a></td></tr>
<tr><td colspan="4" align="left"><a href="gallery/artstyle_1.md"><b>艺术静物 · Art & Still Life</b></a> — 30 张 / 1 页</td></tr>
<tr><td align="center" valign="top" width="25%"><a href="gallery/artstyle_1.md"><img src="img/krea2/img_00219.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/artstyle_1.md"><img src="img/krea2/img_00069.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/artstyle_1.md"><img src="img/krea2/img_00024.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/artstyle_1.md"><img src="img/krea2/img_00115.webp" width="220" loading="lazy"></a></td></tr>
<tr><td colspan="4" align="left"><a href="gallery/portrait_1.md"><b>人像写真 · Portraits</b></a> — 1282 张 / 22 页</td></tr>
<tr><td align="center" valign="top" width="25%"><a href="gallery/portrait_1.md"><img src="img/zimg/img_01286.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/portrait_1.md"><img src="img/zimg/img_01494.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/portrait_1.md"><img src="img/zimg/img_00082.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/portrait_1.md"><img src="img/zimg/img_00253.webp" width="220" loading="lazy"></a></td></tr>
<tr><td colspan="4" align="left"><a href="gallery/other_1.md"><b>其他杂项 · Others</b></a> — 5 张 / 1 页</td></tr>
<tr><td align="center" valign="top" width="25%"><a href="gallery/other_1.md"><img src="img/krea2/img_00168.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/other_1.md"><img src="img/krea2/img_00129.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/other_1.md"><img src="img/krea2/img_00110.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/other_1.md"><img src="img/krea2/img_00118.webp" width="220" loading="lazy"></a></td></tr>
</table>

| 分类 | 数量 | 页数 | 画廊 |
| --- | ---: | ---: | --- |
| 东方古韵 | 251 | 5 | [进入第 1 页](gallery/oriental_1.md) |
| 二次元动漫 | 62 | 2 | [进入第 1 页](gallery/anime_1.md) |
| 幻想魔法 | 121 | 3 | [进入第 1 页](gallery/fantasy_1.md) |
| 科幻机械 | 64 | 2 | [进入第 1 页](gallery/scifi_1.md) |
| 动物生灵 | 74 | 2 | [进入第 1 页](gallery/animal_1.md) |
| 建筑空间 | 41 | 1 | [进入第 1 页](gallery/architecture_1.md) |
| 山水风景 | 66 | 2 | [进入第 1 页](gallery/landscape_1.md) |
| 艺术静物 | 30 | 1 | [进入第 1 页](gallery/artstyle_1.md) |
| 人像写真 | 1282 | 22 | [进入第 1 页](gallery/portrait_1.md) |
| 其他杂项 | 5 | 1 | [进入第 1 页](gallery/other_1.md) |

分类页之间可以互相跳转，全部页码见 [`gallery/README.md`](gallery/README.md)。

## 目录结构

```
Ycz/
├─ img/                           # 图像作品（图片 + 同名工作流 JSON）
│  ├─ zimg/                       # Z-Image Turbo 系列，1600 张
│  ├─ krea2/                      # Krea 2 Turbo，374 张
│  └─ qwen_image_2.1/             # Qwen-Image 2.1，22 张
├─ gallery/                       # 按 WebP 内嵌提示词分类的画廊（分页，见 gallery/README.md）
├─ captions/                      # 分类结果 + Florence-2 画面描述（备用）
├─ video/                         # 视频样片（仅成品，无工作流）
│  ├─ composed/                   # 合成短片
│  ├─ minimax_h3/
│  ├─ sulphur3/
│  ├─ wan_anime_2/
│  └─ flash_talk/
├─ audio/                         # AI 歌曲（歌词由我构思，见 audio/README.md）
│  ├─ ace_step_1.5_turbo/         # ACE-Step 1.5，20 首
│  ├─ YuE2/                       # YuE2，2 首
│  └─ minimax_music3/             # MiniMax Music 3，1 首
├─ input/                         # 部分工作流用到的输入素材
└─ custom_nodes/
   └─ YczSaveImages/              # 多格式保存节点（图片 + 同名 JSON）
```

图片命名规则为 `img_00001.webp` ↔ `img_00001.json`，一一对应。

## 快速开始

```bash
# 仓库约 560 MB，建议浅克隆
git clone --depth 1 <仓库地址>
```

打开工作流有三种方式，任选其一：

1. 把图片旁同名的 `.json` 拖进 ComfyUI 画布；
2. 直接把 `.webp` 图片拖进画布（内嵌了工作流）；
3. 菜单 **Workflow → Open**，选择 `.json` 文件。

工作流里用到的都是 ComfyUI 自带节点（`ResolutionSelector`、`TextEncodeQwenImage21`、`QwenImage21Cache`、`BatchImagesNode`、`ComfySwitchNode` 等均来自 `comfy_extras`），**不需要额外安装自定义节点**，只推荐安装本仓库的 `YczSaveImages`。

如果打开时提示缺少模型，按下面的表格把模型放到对应目录，然后刷新或重启 ComfyUI。

## 模型依赖

| 目录 | 扩散模型 → `models/diffusion_models/` | 文本编码器 → `models/text_encoders/`（CLIPLoader 的 type） | VAE → `models/vae/` |
| --- | --- | --- | --- |
| `img/zimg` | `z_image_turbo_int8_convrot.safetensors` | `qwen_3_4b.safetensors`（`lumina2`） | `ae.safetensors` |
| `img/krea2` | `krea2_turbo_fp8_scaled.safetensors` | `qwen3vl_4b_fp8_scaled.safetensors`（`krea2`） | `qwen_image_vae.safetensors` |
| `img/qwen_image_2.1` | `qwen_image_2.1_int8_convrot.safetensors` | `qwen3vl_8b_int8_convrot.safetensors`（`qwen_image`） | `qwen_image_2.1_vae_bf16.safetensors` |

Qwen-Image 2.1 的三个模型来自 Hugging Face 官方仓库 [`Comfy-Org/Qwen-Image-2.1`](https://huggingface.co/Comfy-Org/Qwen-Image-2.1)，工作流里已经写好了下载地址（`properties.models[].url`），ComfyUI 会提示缺失并引导下载。其余模型请从对应模型的官方发布页获取。

## 工作流文件里有什么

从 ComfyUI 界面保存的 JSON 是标准工作流文件（`nodes` / `links` / `extra` / `definitions` …），并额外附带：

| 字段 | 说明 |
| --- | --- |
| `prompt` | API 格式的提示词（节点 id → `{class_type, inputs}`），方便脚本化调用 |
| `ycz` | 保存信息：格式、文件名、宽高、保存时间 |
| `text` | 保存时填写的备注（可选） |

```json
{
  "nodes": ["...标准工作流..."],
  "links": ["..."],
  "prompt": { "1": { "class_type": "VAEDecode", "inputs": { "...": "..." } } },
  "ycz": {
    "node": "YczSaveImages",
    "format": "webp",
    "image": "img_00001.webp",
    "width": 1088,
    "height": 1920,
    "created_at": "2026-12-04T10:00:00+08:00"
  }
}
```

内嵌元数据（`embed_metadata`）：

- **WebP**：EXIF ASCII 标签，`ImageDescription` = `workflow:<json>`、`Artist` = `prompt:<json>`，与 ComfyUI 前端读取逻辑一致，因此图片可直接拖回画布；
- **PNG**：文本块 `prompt` / `workflow`；
- **JPEG / TIFF / BMP**：ComfyUI 前端不支持从这些格式读取工作流，请使用同名的 `.json`。

## 图片分类与打标

`img/` 里的作品是这样归类的：

1. 每张 WebP 的 EXIF 里都有 `YczSaveImages` 写入的 `prompt:` 元数据（生成时的完整 API 工作流），从中取出**正向提示词**文本；
2. 对提示词（英文或中文）做关键词打分，归入人像写真、东方古韵、二次元、幻想、科幻、动物、建筑、风景、艺术静物等分类，没把握的进「其他杂项」；
3. 结果生成 [`gallery/`](gallery/README.md) 里的分页画廊，每张图的分类记在 [`captions/categories.json`](captions/categories.json)。

[`captions/florence2_captions.json`](captions/florence2_captions.json) 是之前用 [`workflow/florence2_caption_api.json`](workflow/florence2_caption_api.json)（Florence-2 `detailed_caption`）跑的逐张画面描述，仅作参考、在提示词缺失时兜底；分类以图片内嵌的生成提示词为准。

想重新分类：只要图片带有 `prompt:` EXIF，直接解析提示词即可，不需要再跑 Florence-2。

## 视频与音频

`video/` 里只有成品文件（`.mp4`），**没有内嵌工作流**，仅作效果展示。

`audio/` 是 AI 歌曲：主题、框架、情感和歌词初稿都由我提供，DeepSeek 免费服务负责润色字句，ACE-Step 1.5 / MiniMax Music 3 / YuE2 负责编曲与演唱。每首 MP3 的 ID3 `TXXX` 帧里都存了生成它的 API 格式 prompt（`class_type` / `inputs`，含歌词、`tags`、BPM、调性和种子），可走 `/prompt` 接口还原。

创作流程、曲目表、模型依赖和生成参数见 [`audio/README.md`](audio/README.md)。

## YczSaveImages 节点

ComfyUI 自带的 `Save Image (Advanced)` 只支持 png / exr / avif，这个节点补齐了 **jpeg / webp / bmp / tiff**，并把 `prompt`、`workflow` 写成与图片同名的 `.json`，保存后立刻能在浏览器里看到 WebP 预览。

完整说明见 [`custom_nodes/YczSaveImages/README.md`](custom_nodes/YczSaveImages/README.md)。

```powershell
# 在 ComfyUI/custom_nodes 下创建 junction（改代码即时生效）
powershell -ExecutionPolicy Bypass -File .\custom_nodes\YczSaveImages\install.ps1

# 复制安装（发布环境）
powershell -ExecutionPolicy Bypass -File .\custom_nodes\YczSaveImages\install.ps1 -Copy
```

安装后重启 ComfyUI，在 **Add Node → ycz/image** 里找到 **Save Images (Ycz 多格式)**。

## 添加自己的作品

1. 用 `YczSaveImages` 保存，格式选 `webp` 或 `png`；
2. 保持 `save_metadata_json` 和 `embed_metadata` 开启（默认开启）；
3. 把图片和同名 `.json` 一起放进 `img/<模型或系列名>/`；
4. 提交前建议在 ComfyUI 里重新拖入一次，确认工作流能正常还原。

## 说明

- 仓库其中大多是图片和视频；可以拖拽入comfyui画布复现效果。注意 video/composed 目录里有些视频是后期简单拼接剪切而成，没有workflow信息。
- 作品均由 AI 生成，请自行判断是否适合浏览。
- 模型、节点、生成内容的版权与许可归各自作者所有，本仓库仅用于学习交流。