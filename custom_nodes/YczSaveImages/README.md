# YczSaveImages

ComfyUI 自定义节点：把 `IMAGE` 保存为 **png / jpeg / webp / bmp / tiff**，
并在图片旁写一份 **与图片同名的 `.json`**，内容包含 `prompt`、`workflow`、
自定义文本和本次保存的信息。

ComfyUI 自带的 `Save Image (Advanced)` 只支持 png / exr / avif，本节点补齐
jpeg、webp、bmp、tiff，且保存后直接可以在浏览器里看到 webp 预览。

## 安装

源码在 `F:\ProjectsAI\projects\ycz_ai_platform\ai_tools\comfyui\YczSaveImages`。

```powershell
# 默认：在 ComfyUI/custom_nodes 下创建 junction，改代码即时生效
powershell -ExecutionPolicy Bypass -File .\install.ps1

# 复制安装（发布环境）
powershell -ExecutionPolicy Bypass -File .\install.ps1 -Copy

# 指定其它 ComfyUI 目录
powershell -ExecutionPolicy Bypass -File .\install.ps1 -ComfyUIDir "D:\ComfyUI"
```

安装后重启 ComfyUI，在 **Add Node → ycz/image** 里找到
`Save Images (Ycz 多格式)`（节点 id：`YczSaveImages`）。

## 输入

| 输入 | 说明 |
| --- | --- |
| `images` | 要保存的图像批次 |
| `filename_prefix` | 文件名前缀，支持子目录和 `%date:yyyy-MM-dd%`、`%width%`、`%batch_num%` 等标记，默认 `Ycz/ComfyUI` |
| `format` | `png` / `jpeg` / `webp` / `bmp` / `tiff` |
| `quality` | jpeg / webp 质量，1-100，默认 95 |
| `png_compress_level` | PNG 压缩级别 0-9（无损），默认 6 |
| `webp_lossless` | WebP 无损开关 |
| `webp_method` | WebP 编码速度/压缩权衡 0-6，默认 4 |
| `jpeg_subsampling` | `4:2:0` / `4:2:2` / `4:4:4` |
| `jpeg_progressive` | 渐进式 JPEG |
| `alpha_mode` | `auto`（默认，丢掉全不透明的 alpha）/ `keep` / `flatten` |
| `background_color` | alpha 合成背景色，`#RRGGBB`、`#RGB`、`r,g,b` 或 `white` / `black` 等 |
| `save_metadata_json` | 是否写同名 `.json`，默认开 |
| `metadata_text` | 额外文本（提示词/备注），写进 JSON 的 `text` 字段（API 模式为 `_meta.ycz_text`） |
| `embed_metadata` | 是否把元数据内嵌进图片（png 文本块 / webp EXIF / tiff ImageDescription / jpeg COM，bmp 不支持） |

## 输出文件

假设前缀为 `Ycz/ComfyUI`、格式 `webp`，会得到：

```
ComfyUI/output/Ycz/ComfyUI_00001_.webp
ComfyUI/output/Ycz/ComfyUI_00001_.json
```

`.json` 的格式会自适应，**可以直接拖回 ComfyUI 还原工作流**（拖入 `.webp`/`.png`
图片本身也可还原）：

- 从 ComfyUI 界面运行时，JSON 就是标准工作流文件（顶层含 `nodes` / `links` /
  `extra` ...），并额外附带 `prompt`、`text`、`ycz` 字段：

```json
{
  "last_node_id": 12,
  "last_link_id": 8,
  "nodes": [ "..." ],
  "links": [ "..." ],
  "groups": [],
  "config": {},
  "extra": { "ds": { "scale": 1, "offset": [0, 0] } },
  "version": 0.4,
  "prompt": { "1": { "class_type": "EmptyImage", "inputs": { "..." : "..." } } },
  "text": "自定义文本（metadata_text 非空时才有）",
  "ycz": {
    "node": "YczSaveImages",
    "format": "webp",
    "image": "ComfyUI_00001_.webp",
    "width": 1024,
    "height": 1024,
    "created_at": "2026-12-03T14:00:00+08:00"
  }
}
```

- 仅通过 API 调用（没有 UI 工作流）时，JSON 写成 API 提示词格式：顶层就是
  节点 id → `{class_type, inputs}`，拖入后前端会自动转成工作流；自定义文本放在
  保存节点的 `_meta.ycz_text` 里：

```json
{
  "1": { "class_type": "EmptyImage", "inputs": { "..." : "..." } },
  "2": {
    "class_type": "YczSaveImages",
    "inputs": { "..." : "..." },
    "_meta": {
      "ycz": { "format": "jpeg", "image": "ComfyUI_00001.jpg", "..." : "..." },
      "ycz_text": "自定义文本"
    }
  }
}
```

批次里的每张图都会各自生成一份 JSON，命名与图片一一对应
（`x_00001_.webp` ↔ `x_00001_.json`）。

## 行为说明

- `jpeg` / `bmp` 不支持 alpha，会按 `background_color` 合成到背景色。
- `auto` 模式下，alpha 全部为 1 时自动丢弃 alpha，节省体积；`keep` 强制保留。
- 内嵌元数据：PNG 用文本块 `prompt` / `workflow`；WebP 用 EXIF ASCII 标签
  （`ImageDescription` = `workflow:<json>`、`Artist` = `prompt:<json>`），
  与 ComfyUI 前端的读取逻辑一致，所以 **webp / png 图片本身也能拖回工作流**。
- JPEG / TIFF / BMP 的元数据仅作记录：ComfyUI 前端不支持从这些格式读取工作流，
  拖入时请用同名的 `.json`。
- 服务端使用 `--disable-metadata` 启动时，不写 JSON、也不内嵌元数据。
- JPEG 的 COM 段最大 64KB，超大工作流会跳过内嵌，只保留 JSON 伴生文件。

## API 调用示例

```bash
curl -X POST http://127.0.0.1:8188/prompt -H "Content-Type: application/json" -d "{
  \"prompt\": {
    \"1\": {\"class_type\": \"EmptyImage\", \"inputs\": {\"width\": 512, \"height\": 512, \"batch_size\": 1, \"color\": 65280}},
    \"2\": {\"class_type\": \"YczSaveImages\", \"inputs\": {
      \"images\": [\"1\", 0],
      \"filename_prefix\": \"Ycz/api_test\",
      \"format\": \"webp\",
      \"quality\": 90,
      \"metadata_text\": \"hello\"
    }}
  }
}"
```

`quality`、`alpha_mode` 等可选输入不传时使用默认值。