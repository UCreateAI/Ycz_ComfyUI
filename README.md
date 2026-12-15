# 优创造ComfyUI 工作流共享库

<a id="wechat"></a>
## 关注微信公众号 · 优创造智能

本项目与公众号 **「优创造智能」** 配套。公众号主要分享 **AI 使用、AI 模型与实测、本地 AI 部署、AI 创作** 相关内容；仓库里的图片、视频、音乐和实测文章，大多会在公众号连载，欢迎扫码关注。

<table>
<tr><td align="center" valign="top">
<a href="img/wechat_qrcode.jpg"><img src="img/wechat_qrcode.jpg" width="280" alt="优创造智能 公众号二维码"></a>
<br><sub>微信扫一扫，关注「优创造智能」</sub>
</td></tr>
</table>

这里收集我用 [ComfyUI](https://github.com/comfyanonymous/ComfyUI) 生成的作品，并为每张图片保留**完整可还原的工作流**。

每张图片旁边都有一份同名 `.json`，那就是工作流本体；把 `.json` 或图片直接**拖进 ComfyUI 画布**即可打开并复现。图片本身也内嵌了 `prompt` / `workflow` 元数据（WebP 走 EXIF，PNG 走文本块），所以拖图片同样有效。

- ComfyUI：`0.46.0`（Python 3.11）
- 主要模型：Z-Image Turbo、Krea 2、Qwen-Image 2.1
- 附带自研保存节点：[`YczSaveImages`](custom_nodes/YczSaveImages/README.md)
- 实测文章：**48 篇**，按主题索引见 [文章 · Articles](#articles)

## 图片精选 · Gallery

每张 WebP 里都内嵌了生成时的 ComfyUI 提示词（EXIF `prompt:` 标签），下面就是按这些提示词整理的分类。共 **1996** 张，每类分页全部展示；每类页内按画面尺度由含蓄到大胆排序，越往后越大胆。点图片或分类名进入第 1 页。

<table>
<tr><td colspan="4" align="left"><a href="gallery/oriental_1.md"><b>东方古韵 · Oriental & Traditional</b></a> — 262 张 / 5 页</td></tr>
<tr><td align="center" valign="top" width="25%"><a href="gallery/oriental_1.md"><img src="img/zimg/img_00079.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/oriental_1.md"><img src="img/zimg/img_00660.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/oriental_1.md"><img src="img/zimg/img_00098.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/oriental_1.md"><img src="img/zimg/img_00465.webp" width="220" loading="lazy"></a></td></tr>
<tr><td colspan="4" align="left"><a href="gallery/anime_1.md"><b>二次元动漫 · Anime & Cartoon</b></a> — 69 张 / 2 页</td></tr>
<tr><td align="center" valign="top" width="25%"><a href="gallery/anime_1.md"><img src="img/zimg/img_00216.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/anime_1.md"><img src="img/zimg/img_00291.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/anime_1.md"><img src="img/zimg/img_01022.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/anime_1.md"><img src="img/zimg/img_00457.webp" width="220" loading="lazy"></a></td></tr>
<tr><td colspan="4" align="left"><a href="gallery/fantasy_1.md"><b>幻想魔法 · Fantasy & Magic</b></a> — 125 张 / 3 页</td></tr>
<tr><td align="center" valign="top" width="25%"><a href="gallery/fantasy_1.md"><img src="img/krea2/img_00014.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/fantasy_1.md"><img src="img/krea2/img_00026.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/fantasy_1.md"><img src="img/krea2/img_00091.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/fantasy_1.md"><img src="img/krea2/img_00048.webp" width="220" loading="lazy"></a></td></tr>
<tr><td colspan="4" align="left"><a href="gallery/scifi_1.md"><b>科幻机械 · Sci-Fi & Machines</b></a> — 64 张 / 2 页</td></tr>
<tr><td align="center" valign="top" width="25%"><a href="gallery/scifi_1.md"><img src="img/krea2/img_00160.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/scifi_1.md"><img src="img/krea2/img_00312.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/scifi_1.md"><img src="img/krea2/img_00124.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/scifi_1.md"><img src="img/zimg/img_00090.webp" width="220" loading="lazy"></a></td></tr>
<tr><td colspan="4" align="left"><a href="gallery/animal_1.md"><b>动物生灵 · Animals</b></a> — 68 张 / 2 页</td></tr>
<tr><td align="center" valign="top" width="25%"><a href="gallery/animal_1.md"><img src="img/krea2/img_00071.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/animal_1.md"><img src="img/krea2/img_00075.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/animal_1.md"><img src="img/krea2/img_00032.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/animal_1.md"><img src="img/krea2/img_00202.webp" width="220" loading="lazy"></a></td></tr>
<tr><td colspan="4" align="left"><a href="gallery/architecture_1.md"><b>建筑空间 · Architecture</b></a> — 48 张 / 1 页</td></tr>
<tr><td align="center" valign="top" width="25%"><a href="gallery/architecture_1.md"><img src="img/krea2/img_00251.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/architecture_1.md"><img src="img/krea2/img_00217.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/architecture_1.md"><img src="img/krea2/img_00189.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/architecture_1.md"><img src="img/krea2/img_00173.webp" width="220" loading="lazy"></a></td></tr>
<tr><td colspan="4" align="left"><a href="gallery/landscape_1.md"><b>山水风景 · Landscape</b></a> — 60 张 / 1 页</td></tr>
<tr><td align="center" valign="top" width="25%"><a href="gallery/landscape_1.md"><img src="img/krea2/img_00193.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/landscape_1.md"><img src="img/zimg/img_00960.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/landscape_1.md"><img src="img/krea2/img_00136.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/landscape_1.md"><img src="img/krea2/img_00204.webp" width="220" loading="lazy"></a></td></tr>
<tr><td colspan="4" align="left"><a href="gallery/artstyle_1.md"><b>艺术静物 · Art & Still Life</b></a> — 35 张 / 1 页</td></tr>
<tr><td align="center" valign="top" width="25%"><a href="gallery/artstyle_1.md"><img src="img/krea2/img_00219.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/artstyle_1.md"><img src="img/krea2/img_00069.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/artstyle_1.md"><img src="img/krea2/img_00024.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/artstyle_1.md"><img src="img/krea2/img_00115.webp" width="220" loading="lazy"></a></td></tr>
<tr><td colspan="4" align="left"><a href="gallery/portrait_1.md"><b>人像写真 · Portraits</b></a> — 1263 张 / 22 页</td></tr>
<tr><td align="center" valign="top" width="25%"><a href="gallery/portrait_1.md"><img src="img/zimg/img_01286.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/portrait_1.md"><img src="img/zimg/img_00082.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/portrait_1.md"><img src="img/zimg/img_00495.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/portrait_1.md"><img src="img/zimg/img_00248.webp" width="220" loading="lazy"></a></td></tr>
<tr><td colspan="4" align="left"><a href="gallery/other_1.md"><b>其他杂项 · Others</b></a> — 2 张 / 1 页</td></tr>
<tr><td align="center" valign="top" width="25%"><a href="gallery/other_1.md"><img src="img/krea2/img_00129.webp" width="220" loading="lazy"></a></td><td align="center" valign="top" width="25%"><a href="gallery/other_1.md"><img src="img/krea2/img_00118.webp" width="220" loading="lazy"></a></td></tr>
</table>

| 分类 | 数量 | 页数 | 画廊 |
| --- | ---: | ---: | --- |
| 东方古韵 | 262 | 5 | [进入第 1 页](gallery/oriental_1.md) |
| 二次元动漫 | 69 | 2 | [进入第 1 页](gallery/anime_1.md) |
| 幻想魔法 | 125 | 3 | [进入第 1 页](gallery/fantasy_1.md) |
| 科幻机械 | 64 | 2 | [进入第 1 页](gallery/scifi_1.md) |
| 动物生灵 | 68 | 2 | [进入第 1 页](gallery/animal_1.md) |
| 建筑空间 | 48 | 1 | [进入第 1 页](gallery/architecture_1.md) |
| 山水风景 | 60 | 1 | [进入第 1 页](gallery/landscape_1.md) |
| 艺术静物 | 35 | 1 | [进入第 1 页](gallery/artstyle_1.md) |
| 人像写真 | 1263 | 22 | [进入第 1 页](gallery/portrait_1.md) |
| 其他杂项 | 2 | 1 | [进入第 1 页](gallery/other_1.md) |

分类页之间可以互相跳转，全部页码见 [`gallery/README.md`](gallery/README.md)。

## 目录结构

```
Ycz/
├─ articles/                      # 实测文章 48 篇（按 年/月/主题 归档）
├─ img/                           # 图像作品（图片 + 同名工作流 JSON）
│  ├─ zimg/                       # Z-Image Turbo 系列，1600 张
│  ├─ krea2/                      # Krea 2 Turbo，374 张
│  └─ qwen_image_2.1/             # Qwen-Image 2.1，22 张
├─ gallery/                       # 按 WebP 内嵌提示词分类的画廊（分页，见 gallery/README.md）
├─ captions/                      # 分类结果 + Florence-2 画面描述（备用）
├─ video/                         # 视频样片（仅成品；缩略图在 video/thumbs/，见 video/README.md）
│  ├─ composed/                   # 合成短片
│  ├─ minimax_h3/
│  ├─ sulphur3/
│  ├─ wan_anime_2/
│  └─ flash_talk/
├─ audio/                         # AI 歌曲（歌词由我构思，见 audio/README.md；波形图在 audio/waveforms/）
│  ├─ ace_step_1.5_turbo/         # ACE-Step 1.5，20 首
│  ├─ ace_music_v1_flash/         # ACE Music V1 Flash，9 首（6 首独立程序 + 3 首 ComfyUI 版）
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
2. 对提示词（英文或中文）做关键词打分，归入人像写真、东方古韵、二次元、幻想、科幻、动物、建筑、风景、艺术静物等分类，没把握的进「其他杂项」；提示词过于笼统时（例如只写「美女」），用 Florence-2 的描述交叉校验，补出韩服/和服、恶魔、龙等风格线索，并把 `snake-like`、`mermaid-style` 这类比喻词排除，避免把花瓶认成蛇、把婚纱认成人鱼；
3. 结果生成 [`gallery/`](gallery/README.md) 里的分页画廊，每张图的分类记在 [`captions/categories.json`](captions/categories.json)。

[`captions/florence2_captions.json`](captions/florence2_captions.json) 是之前用 [`workflow/florence2_caption_api.json`](workflow/florence2_caption_api.json)（Florence-2 `detailed_caption`）跑的逐张画面描述，仅作参考、在提示词缺失时兜底；分类以图片内嵌的生成提示词为准。

想重新分类：只要图片带有 `prompt:` EXIF，直接解析提示词即可，不需要再跑 Florence-2。

## 视频作品 · Videos

`video/` 里是成品 MP4，共 **60** 条，按生成方式分成 5 个系列。MiniMax H3 / Sulphur 3 / Wan Anime 2 的视频内嵌了 `prompt`（部分还有完整 `workflow`），可直接拖回 ComfyUI；合成短片与 Flash Talk 没有元数据。点缩略图播放或下载，带音轨的可以直接听。

<table>
<tr><td colspan="4" align="left"><a href="video/README.md#composed"><b>合成短片 · composed</b></a> — 15 条</td></tr>
<tr><td align="center" valign="top" width="25%"><a href="video/composed/丛林冒险动画.mp4"><img src="video/thumbs/composed/丛林冒险动画.webp" width="220" loading="lazy" alt="丛林冒险动画"></a><br><sub>丛林冒险动画 · 0:39</sub></td><td align="center" valign="top" width="25%"><a href="video/composed/竹林美女.mp4"><img src="video/thumbs/composed/竹林美女.webp" width="220" loading="lazy" alt="竹林美女"></a><br><sub>竹林美女 · 0:05</sub></td><td align="center" valign="top" width="25%"><a href="video/composed/老人配音.mp4"><img src="video/thumbs/composed/老人配音.webp" width="220" loading="lazy" alt="老人配音"></a><br><sub>老人配音 · 0:06</sub></td><td align="center" valign="top" width="25%"><a href="video/composed/雪林美女.mp4"><img src="video/thumbs/composed/雪林美女.webp" width="220" loading="lazy" alt="雪林美女"></a><br><sub>雪林美女 · 0:05</sub></td></tr>
<tr><td colspan="4" align="left"><a href="video/README.md#minimax_h3"><b>MiniMax H3 · minimax_h3</b></a> — 23 条</td></tr>
<tr><td align="center" valign="top" width="25%"><a href="video/minimax_h3/v_00002_.mp4"><img src="video/thumbs/minimax_h3/v_00002_.webp" width="220" loading="lazy" alt="Editorial tech product film. The…"></a><br><sub>Editorial tech product film. The… · 0:05</sub></td><td align="center" valign="top" width="25%"><a href="video/minimax_h3/v_00031_.mp4"><img src="video/thumbs/minimax_h3/v_00031_.webp" width="220" loading="lazy" alt="孙悟空从天而降，踏碎巨石后定格于战斗姿态，随后飞走。镜头之间硬切，无叠化。"></a><br><sub>孙悟空从天而降，踏碎巨石后定格于战斗姿态，随后飞走。镜头之间硬切，无叠化。 · 0:10</sub></td><td align="center" valign="top" width="25%"><a href="video/minimax_h3/v_00086_.mp4"><img src="video/thumbs/minimax_h3/v_00086_.webp" width="220" loading="lazy" alt="电影级中景镜头，一位中国绝美少女，身穿流光溢彩的金色异域舞衣，头戴镶嵌宝石的金色冠饰，身…"></a><br><sub>电影级中景镜头，一位中国绝美少女，身穿流光溢彩的金色异域舞衣，头戴镶嵌宝石的金色冠饰，身… · 0:10</sub></td><td align="center" valign="top" width="25%"><a href="video/minimax_h3/video_00229-audio.mp4"><img src="video/thumbs/minimax_h3/video_00229-audio.webp" width="220" loading="lazy" alt="video_00229-audio"></a><br><sub>video_00229-audio · 0:05</sub></td></tr>
<tr><td colspan="4" align="left"><a href="video/README.md#sulphur3"><b>Sulphur 3 · sulphur3</b></a> — 14 条</td></tr>
<tr><td align="center" valign="top" width="25%"><a href="video/sulphur3/v__00001_.mp4"><img src="video/thumbs/sulphur3/v__00001_.webp" width="220" loading="lazy" alt="A cinematic close-up of a snow leopard…"></a><br><sub>A cinematic close-up of a snow leopard… · 0:05</sub></td><td align="center" valign="top" width="25%"><a href="video/sulphur3/v__00009_.mp4"><img src="video/thumbs/sulphur3/v__00009_.webp" width="220" loading="lazy" alt="A woman with fire hair in black dress. The…"></a><br><sub>A woman with fire hair in black dress. The… · 0:05</sub></td><td align="center" valign="top" width="25%"><a href="video/sulphur3/v__00014_.mp4"><img src="video/thumbs/sulphur3/v__00014_.webp" width="220" loading="lazy" alt="A woman with pink curly hair in white tulle…"></a><br><sub>A woman with pink curly hair in white tulle… · 0:05</sub></td><td align="center" valign="top" width="25%"><a href="video/sulphur3/v__00018_.mp4"><img src="video/thumbs/sulphur3/v__00018_.webp" width="220" loading="lazy" alt="A woman with rainbow ribbon hair. The scene…"></a><br><sub>A woman with rainbow ribbon hair. The scene… · 0:05</sub></td></tr>
<tr><td colspan="4" align="left"><a href="video/README.md#wan_anime_2"><b>Wan Anime 2 · wan_anime_2</b></a> — 7 条</td></tr>
<tr><td align="center" valign="top" width="25%"><a href="video/wan_anime_2/v_00001_.mp4"><img src="video/thumbs/wan_anime_2/v_00001_.webp" width="220" loading="lazy" alt="voluptuous orange tabby catgirl dancing"></a><br><sub>voluptuous orange tabby catgirl dancing · 0:05</sub></td><td align="center" valign="top" width="25%"><a href="video/wan_anime_2/v_00003_.mp4"><img src="video/thumbs/wan_anime_2/v_00003_.webp" width="220" loading="lazy" alt="chinese young girl dance"></a><br><sub>chinese young girl dance · 0:08</sub></td><td align="center" valign="top" width="25%"><a href="video/wan_anime_2/v_00005_.mp4"><img src="video/thumbs/wan_anime_2/v_00005_.webp" width="220" loading="lazy" alt="A majestic adult gorilla doing doing actions"></a><br><sub>A majestic adult gorilla doing doing actions · 0:05</sub></td><td align="center" valign="top" width="25%"><a href="video/wan_anime_2/v_00007_.mp4"><img src="video/thumbs/wan_anime_2/v_00007_.webp" width="220" loading="lazy" alt="A girl doing energetic street dance with…"></a><br><sub>A girl doing energetic street dance with… · 0:03</sub></td></tr>
<tr><td colspan="4" align="left"><a href="video/README.md#flash_talk"><b>Flash Talk · flash_talk</b></a> — 1 条</td></tr>
<tr><td align="center" valign="top" width="25%"><a href="video/flash_talk/v_0001.mp4"><img src="video/thumbs/flash_talk/v_0001.webp" width="220" loading="lazy" alt="v_0001"></a><br><sub>v_0001 · 0:03</sub></td></tr>
</table>

| 系列 | 数量 | 说明 | 全部视频 |
| --- | ---: | --- | --- |
| 合成短片 | 15 | 多条 AI 片段后期拼接、剪辑而成，没有内嵌工作流。 | [查看全部](video/README.md#composed) |
| MiniMax H3 | 23 | MiniMax H3 短视频，多数内嵌完整工作流，可拖回 ComfyUI。 | [查看全部](video/README.md#minimax_h3) |
| Sulphur 3 | 14 | Sulphur 3 短片，内嵌 API 格式 prompt。 | [查看全部](video/README.md#sulphur3) |
| Wan Anime 2 | 7 | Wan Animate 2 角色动画，内嵌工作流。 | [查看全部](video/README.md#wan_anime_2) |
| Flash Talk | 1 | Flash Talk 数字人口播短片（未内嵌元数据）。 | [查看全部](video/README.md#flash_talk) |

全部缩略图见 [`video/README.md`](video/README.md)。

## AI 音乐 · Music

`audio/` 是 AI 歌曲，共 **32** 首（约 112 MB）：主题、框架、情感和歌词初稿都由我提供，DeepSeek 免费服务负责润色字句，ACE-Step 1.5 / ACE Music V1 Flash / MiniMax Music 3 / YuE2 负责编曲与演唱。每首 MP3 的 ID3 `TXXX` 帧里都存了生成它的参数（ComfyUI 的 API 格式 prompt，或 ACE Music 的 caption / lyrics / seed / 计划字段），可还原。

<table>
<tr><td align="center" valign="top" width="25%"><a href="audio/ace_step_1.5_turbo/圣水寺的钟声.mp3"><img src="audio/waveforms/ace_step_1.5_turbo/圣水寺的钟声.webp" width="240" loading="lazy"></a><br><b>ACE-Step 1.5 Turbo</b><br><sub>20 首</sub></td><td align="center" valign="top" width="25%"><a href="audio/ace_music_v1_flash/圣水寺的钟声4.mp3"><img src="audio/waveforms/ace_music_v1_flash/圣水寺的钟声4.webp" width="240" loading="lazy"></a><br><b>ACE Music V1 Flash</b><br><sub>9 首</sub></td><td align="center" valign="top" width="25%"><a href="audio/YuE2/cover_00001.mp3"><img src="audio/waveforms/YuE2/cover_00001.webp" width="240" loading="lazy"></a><br><b>YuE2</b><br><sub>2 首</sub></td><td align="center" valign="top" width="25%"><a href="audio/minimax_music3/m_00004.mp3"><img src="audio/waveforms/minimax_music3/m_00004.webp" width="240" loading="lazy"></a><br><b>MiniMax Music 3</b><br><sub>1 首</sub></td></tr>
</table>

精选试听（波形来自音频本身，点击播放）：

| 曲目 | 风格 | 时长 | 波形 · 试听 |
| --- | --- | ---: | --- |
| 圣水寺的钟声 | 电子摇滚 · 三江口月光、涪江夜渡 | 2:00 | <a href="audio/ace_step_1.5_turbo/圣水寺的钟声.mp3"><img src="audio/waveforms/ace_step_1.5_turbo/圣水寺的钟声.webp" width="240" loading="lazy" alt="圣水寺的钟声"></a><br>[▶ 播放](audio/ace_step_1.5_turbo/圣水寺的钟声.mp3) |
| 丹心连九州 | 中国民族流行 · 长城、日月潭 | 2:00 | <a href="audio/ace_step_1.5_turbo/丹心连九州.mp3"><img src="audio/waveforms/ace_step_1.5_turbo/丹心连九州.webp" width="240" loading="lazy" alt="丹心连九州"></a><br>[▶ 播放](audio/ace_step_1.5_turbo/丹心连九州.mp3) |
| 老无所依 | 流行摇滚 · 中年离职与 AI 时代的自我怀疑 | 3:00 | <a href="audio/ace_step_1.5_turbo/老无所依.mp3"><img src="audio/waveforms/ace_step_1.5_turbo/老无所依.webp" width="240" loading="lazy" alt="老无所依"></a><br>[▶ 播放](audio/ace_step_1.5_turbo/老无所依.mp3) |
| 阿坝情怀 | 民族流行 · 若尔盖与四姑娘山 | 3:00 | <a href="audio/ace_step_1.5_turbo/阿坝情怀.mp3"><img src="audio/waveforms/ace_step_1.5_turbo/阿坝情怀.webp" width="240" loading="lazy" alt="阿坝情怀"></a><br>[▶ 播放](audio/ace_step_1.5_turbo/阿坝情怀.mp3) |
| 西域的美声 | 西域融合 · 都塔尔、热瓦普、达甫鼓 | 2:00 | <a href="audio/ace_step_1.5_turbo/西域的美声.mp3"><img src="audio/waveforms/ace_step_1.5_turbo/西域的美声.webp" width="240" loading="lazy" alt="西域的美声"></a><br>[▶ 播放](audio/ace_step_1.5_turbo/西域的美声.mp3) |
| 圣水寺的钟声4 | 中国摇滚 · ACE Music Flash 版，同一首词 | 2:00 | <a href="audio/ace_music_v1_flash/圣水寺的钟声4.mp3"><img src="audio/waveforms/ace_music_v1_flash/圣水寺的钟声4.webp" width="240" loading="lazy" alt="圣水寺的钟声4"></a><br>[▶ 播放](audio/ace_music_v1_flash/圣水寺的钟声4.mp3) |
| 涪江晚唱 | 国风流行 · 涪江夜、拆掉的旧桥 | 1:30 | <a href="audio/ace_music_v1_flash/涪江晚唱.mp3"><img src="audio/waveforms/ace_music_v1_flash/涪江晚唱.webp" width="240" loading="lazy" alt="涪江晚唱"></a><br>[▶ 播放](audio/ace_music_v1_flash/涪江晚唱.mp3) |
| 圣水寺的钟声（ComfyUI） | 中国摇滚 · 同一首词的 ComfyUI 版 | 2:00 | <a href="audio/ace_music_v1_flash/comfyui/圣水寺的钟声_ComfyUI.mp3"><img src="audio/waveforms/ace_music_v1_flash/comfyui/圣水寺的钟声_ComfyUI.webp" width="240" loading="lazy" alt="圣水寺的钟声 ComfyUI"></a><br>[▶ 播放](audio/ace_music_v1_flash/comfyui/圣水寺的钟声_ComfyUI.mp3) |
| cover_00001 | 爵士流行 · 午夜城市与陪伴 | 3:41 | <a href="audio/YuE2/cover_00001.mp3"><img src="audio/waveforms/YuE2/cover_00001.webp" width="240" loading="lazy" alt="cover_00001"></a><br>[▶ 播放](audio/YuE2/cover_00001.mp3) |
| t2m_00003 | 独立流行 · 晨光与街道 | 1:34 | <a href="audio/YuE2/t2m_00003.mp3"><img src="audio/waveforms/YuE2/t2m_00003.webp" width="240" loading="lazy" alt="t2m_00003"></a><br>[▶ 播放](audio/YuE2/t2m_00003.mp3) |
| m_00004 | 民谣 · 屋檐、炊烟、旧相册 | 2:17 | <a href="audio/minimax_music3/m_00004.mp3"><img src="audio/waveforms/minimax_music3/m_00004.webp" width="240" loading="lazy" alt="m_00004"></a><br>[▶ 播放](audio/minimax_music3/m_00004.mp3) |

完整曲目表、创作流程、模型依赖和生成参数见 [`audio/README.md`](audio/README.md)。

<a id="articles"></a>
## 文章 · Articles

`articles/` 里是我写的 **48 篇**实测与思考，按 `年/月/主题` 归档。下面按主题归类，点标题即可阅读；配图和音视频都在各自文章目录的 `images/`、`media/` 下，克隆后可以完全离线查看。完整索引见 [`articles/README.md`](articles/README.md)。

| 分类 | 篇数 |
| --- | ---: |
| [图像生成与编辑](#articles-image) | 15 |
| [视频生成与修复](#articles-video) | 4 |
| [3D 生成](#articles-3d) | 2 |
| [音乐生成](#articles-music) | 5 |
| [本地大模型](#articles-llm) | 7 |
| [Agent 与自动化](#articles-agent) | 7 |
| [行业观察](#articles-essay) | 8 |
| **合计** | **48** |

<a id="articles-image"></a>
### 图像生成与编辑

| 文章 | 日期 | 内容 |
| --- | --- | --- |
| [Boogu 模型实战](articles/2026/7/Boogu/Boogu模型实战.md) | 2026-07 | 10B 开源 Boogu-Image-0.1，抽卡式出图 |
| [FireRed 修图实战](articles/2026/7/FireRed/FireRed修图实战.md) | 2026-07 | FireRed 修图，与 Qwen Image Edit 对比 |
| [Mage-Flow 绘画模型实测](articles/2026/7/Mage-Flow/Mage-Flow绘画模型实测.md) | 2026-07 | Turbo 版 4 步出图，速度与画质兼顾 |
| [Qwen-Image-2.1 实测](articles/2026/9/Qwen-Image-2.1/Qwen-Image-2.1实测.md) | 2026-09 | 文生图 + 编辑合一：编辑惊艳，绘图偏弱 |
| [Qwen-Image-2.1-Turbo 实测](articles/2026/10/Qwen-Image-2.1-Turbo/Qwen-Image-2.1-Turbo实测.md) | 2026-10 | 8 步蒸馏、原生 2K，12 个用例全部通过 |
| [Qwen-Image-2.1-Turbo 中文渲染实测](articles/2026/10/Qwen-Image-2.1-Turbo/Qwen-Image-2.1-Turbo中文渲染实测.md) | 2026-10 | 书法招牌、信息图、英文海报的文字专项 |
| [Qwen-Image-2.1-Turbo 性能实测](articles/2026/10/Qwen-Image-2.1-Turbo/Qwen-Image-2.1-Turbo性能实测.md) | 2026-10 | 时延随像素线性、显存 16GB 稳定 |
| [本地文生图怎么选](articles/2026/10/Qwen-Image-2.1-Turbo/本地文生图怎么选.md) | 2026-10 | 24G 显存 5 个 Turbo 模型横评与决策表 |
| [FLUX.3 Klein 实测](articles/2026/10/FLUX.3-Klein/FLUX.3-Klein实测.md) | 2026-10 | 5.4GB 模型：4 秒出图、4K 5 分钟、编辑不换脸 |
| [MOSS-Image 本地实测](articles/2026/10/MOSS-Image/MOSS-Image本地实测.md) | 2026-10 | 中英双语文字渲染与自动排版，15 例实测 |
| [Z-Image-i2L 图片转 LoRA](articles/2026/10/Z-Image-i2L/Z-Image-i2L图片转LoRA.md) | 2026-10 | 几张参考图直接变风格 LoRA，免训练 |
| [MiniMax H3 Image 实测](articles/2026/11/MiniMax-H3-Image/MiniMax-H3-Image实测.md) | 2026-11 | H3 转静态图，1600 万像素 14 例实测 |
| [Z-Image 中文重测](articles/2026/11/Z-Image-Turbo/Z-Image中文重测.md) | 2026-11 | 62 例复测官方权重，大字中文真的能用了 |
| [SenseNova U1.6 实测](articles/2026/12/SenseNova-U1.6/SenseNova-U1.6实测.md) | 2026-12 | 理解 + 生成同主干，41 例含 5 参考图改图 |
| [Unlimited-SVG 实测](articles/2026/12/Unlimited-SVG/Unlimited-SVG实测.md) | 2026-12 | 3.34B 图转 SVG，图标/Logo 近 1:1 还原 |

<a id="articles-video"></a>
### 视频生成与修复

| 文章 | 日期 | 内容 |
| --- | --- | --- |
| [MiniMax H3 本地实测](articles/2026/7/MiniMax-H3/MiniMax-H3本地实测.md) | 2026-07 | 24G 显存跑视频模型，效果强过此前开源模型 |
| [Wan-Animate-2 实测](articles/2026/7/Wan-Animate/Wan-Animate-2实测.md) | 2026-07 | 静态照片变角色动画，全身动作与换脸 |
| [LTX-2.5 实测](articles/2026/8/LTX-2.5/LTX-2.5实测.md) | 2026-08 | “快刀手”视频模型，速度快、理解力待练 |
| [SeedVR2 视频修复实测](articles/2026/8/SeedVR2/SeedVR2视频修复实测.md) | 2026-08 | 低清修复有效，视频放大的显存坑 |

<a id="articles-3d"></a>
### 3D 生成

| 文章 | 日期 | 内容 |
| --- | --- | --- |
| [Pixal3D 实测](articles/2026/9/Pixal3D/Pixal3D实测.md) | 2026-09 | 单图生成带 PBR 贴图的 mesh，ComfyUI 原生 |
| [ComfyUI 跑通 Idol](articles/2026/10/Idol/ComfyUI跑通Idol.md) | 2026-10 | 单图生成 3D 高斯泼溅，全管线 40.4 秒 |

<a id="articles-music"></a>
### 音乐生成

| 文章 | 日期 | 内容 |
| --- | --- | --- |
| [ACE-Step 开源音乐实测](articles/2026/7/ACE-Step/ACE-Step开源音乐实测.md) | 2026-07 | 42 秒出一首 60 秒的完整歌曲 |
| [MiniMax Music 3 实测](articles/2026/8/MiniMax-Music-3/MiniMax-Music-3实测.md) | 2026-08 | 长结构更稳，人声与编曲质感提升 |
| [YuE2 音乐生成实测](articles/2026/9/YuE2/YuE2音乐生成实测.md) | 2026-09 | 可编辑 ABC 乐谱，支持 Agentic 迭代 |
| [ACE Music V1 Flash 实测](articles/2026/12/ACE-Music-V1-Flash/ACE-Music-V1-Flash实测.md) | 2026-12 | 24G 卡 2 分钟曲 186 秒出，中文提示词会被改写 |
| [ComfyUI 跑 ACE Music Flash](articles/2026/12/ACE-Music-V1-Flash-ComfyUI/ACE-Music-V1-Flash-ComfyUI实测.md) | 2026-12 | ComfyUI 0.49 原生支持，2 分钟曲 33 秒出 |

<a id="articles-llm"></a>
### 本地大模型

| 文章 | 日期 | 内容 |
| --- | --- | --- |
| [K3 开源模型](articles/2026/7/K3/K3开源模型.md) | 2026-07 | 2.8 万亿参数的开源权重来了 |
| [24G 显存跑 Qwen3.8-27B](articles/2026/8/Qwen3.8-27B/24G显存跑Qwen3.8-27B.md) | 2026-08 | Q4_K_M + MTP，60~70 t/s，148K 上下文 |
| [双卡 RX 7900 XTX 跑 llama.cpp](articles/2026/8/RX7900XTX双卡/双卡RX7900XTX跑llama.cpp.md) | 2026-08 | 48G 显存双卡组 llama.cpp 的踩坑记录 |
| [Muse-Glimmer-30B 实测](articles/2026/8/Muse-Glimmer-30B/Muse-Glimmer-30B实测.md) | 2026-08 | Meta 开源的 30B，llama.cpp 速度还略快 |
| [Laya 快速决策模型实测](articles/2026/9/Laya/Laya快速决策模型实测.md) | 2026-09 | 非自回归“System 1”，30ms 一次判断 |
| [MiMo-V2.6-9B 微调实测](articles/2026/10/MiMo-V2.6-9B/MiMo-V2.6-9B微调实测.md) | 2026-10 | 数据↔微调闭环，loss 3.49 → 0.0006 |
| [Strata 跑千亿模型实测](articles/2026/10/Strata/Strata跑千亿模型实测.md) | 2026-10 | GPU + 内存 + CPU 跑 125B，90+ t/s |

<a id="articles-agent"></a>
### Agent 与自动化

| 文章 | 日期 | 内容 |
| --- | --- | --- |
| [AI 资讯全自动流水线](articles/2026/7/AI资讯自动化/AI资讯全自动流水线.md) | 2026-07 | 脚本化采集、改写、排版、发布一条龙 |
| [从 Prompt 到 Graph 的自动化工作流](articles/2026/7/Graph自动化工作流/从Prompt到Graph的自动化工作流.md) | 2026-07 | Prompt → Agent → Graph 的演进与效率反思 |
| [24G 显存的创作 Agent](articles/2026/7/批量绘图Agent/24G显存的创作Agent.md) | 2026-07 | llama.cpp 与 ComfyUI 共存的显存调度 |
| [Krea2 身份保持生图](articles/2026/7/Krea2身份保持/Krea2身份保持生图.md) | 2026-07 | 24G 同跑 LLM 与身份保持出图的定制 agent |
| [Codex 本地编程实测](articles/2026/8/Codex本地编程/Codex本地编程实测.md) | 2026-08 | Codex + llama.cpp 全离线编程，55 t/s |
| [多机多卡并行编程实战](articles/2026/8/Codex多机多卡/多机多卡并行编程实战.md) | 2026-08 | 2 机 3 卡开 3 个 codex 并行写代码 |
| [30 分钟接入新文生图模型](articles/2026/10/Qwen-Image-2.1-Turbo/30分钟接入新文生图模型.md) | 2026-10 | 改 2 个文件把新模型接进自己的平台 |

<a id="articles-essay"></a>
### 行业观察

| 文章 | 日期 | 内容 |
| --- | --- | --- |
| [人类大脑 1.4 公斤 20 瓦，AI 耗电相当于一个家庭 100 年](articles/2026/7/AI意识与职业/人类大脑1.4公斤20瓦_AI耗电相当于一个家庭100年.md) | 2026-07 | 生物智能与 AI 的能耗差距 |
| [碳基的「够用」与硅基的「无限」](articles/2026/7/AI意识与职业/碳基的够用与硅基的无限.md) | 2026-07 | AI 取代的是“做事”，不是“做人” |
| [AI 替代风险 TOP10 职业](articles/2026/7/AI意识与职业/AI替代风险TOP10职业.md) | 2026-07 | 替代率背后是职业升级还是消亡 |
| [减速还是垄断](articles/2026/7/减速还是垄断/减速还是垄断.md) | 2026-07 | 《Pacing the Frontier》公开信解读 |
| [算力民主化](articles/2026/7/算力民主化/算力民主化.md) | 2026-07 | 27B 模型装进手机，本地自由 |
| [本地 AI 工厂 VS 网络 API](articles/2026/8/本地AI工厂/本地AI工厂VS网络API.md) | 2026-08 | 58 天 24 亿 token 的账本与本地工厂 |
| [AI 时代敢扛风险才值钱](articles/2026/11/AI与风险/AI时代敢扛风险才值钱.md) | 2026-11 | 岗位风险与资产风险，本地 AI 是底牌 |
| [大模型没有护城河](articles/2026/11/大模型护城河/大模型没有护城河.md) | 2026-11 | 能力同质、切换零成本，价格战是宿命 |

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