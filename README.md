# 优创造ComfyUI 工作流共享库

这里收集我用 [ComfyUI](https://github.com/comfyanonymous/ComfyUI) 生成的作品，并为每张图片保留**完整可还原的工作流**。

每张图片旁边都有一份同名 `.json`，那就是工作流本体；把 `.json` 或图片直接**拖进 ComfyUI 画布**即可打开并复现。图片本身也内嵌了 `prompt` / `workflow` 元数据（WebP 走 EXIF，PNG 走文本块），所以拖图片同样有效。

- ComfyUI：`0.46.0`（Python 3.11）
- 主要模型：Z-Image Turbo、Krea 2、Qwen-Image 2.1
- 附带自研保存节点：[`YczSaveImages`](custom_nodes/YczSaveImages/README.md)

## 目录结构

```
Ycz/
├─ img/                           # 图像作品（图片 + 同名工作流 JSON）
│  ├─ zimg/                       # Z-Image Turbo 系列，1481 张
│  ├─ krea2/                      # Krea 2 Turbo，256 张
│  └─ qwen_image_2.1/             # Qwen-Image 2.1，22 张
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

图片命名规则为 `img_00001_.webp` ↔ `img_00001_.json`，一一对应。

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