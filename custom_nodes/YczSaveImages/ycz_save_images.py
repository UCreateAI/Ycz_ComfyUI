"""YczSaveImages - ComfyUI multi-format image saver.

ComfyUI 的 SaveImageAdvanced 只支持 png / exr / avif，本节点补齐 jpeg / webp /
bmp / tiff 等常用格式，并把 prompt / workflow 等文本元数据写成与图片同名的
JSON 文件（例如 ``foo_00001_.webp`` -> ``foo_00001_.json``）。

伴生 JSON 可以直接拖回 ComfyUI 还原工作流：

* 从 ComfyUI 界面运行时，``extra_pnginfo["workflow"]`` 存在，JSON 就是标准
  工作流文件（nodes / links / extra ...），额外附带 ``prompt`` / ``text`` /
  ``ycz`` 字段；
* 仅通过 API 运行时没有 UI 工作流，JSON 写成 API 提示词格式（顶层节点 id ->
  ``{class_type, inputs}``），拖入后由前端自动转换成工作流。

支持的格式：

* png  : 无损，带 alpha，文本块内嵌 prompt / workflow
* jpeg : 有损，quality / subsampling / progressive，自动把 alpha 合成为背景色
* webp : 有损或无损，支持 alpha，EXIF ASCII 标签内嵌 prompt / workflow
* bmp  : 无损 24bit，无内嵌元数据（只有 JSON 伴生文件）
* tiff : 无损 LZW，alpha 与 ImageDescription 元数据
"""

from __future__ import annotations

import copy
import io
import json
import logging
import os
from datetime import datetime

import numpy as np
import torch
from PIL import Image, PngImagePlugin

import folder_paths
from comfy.cli_args import args

LOGGER = logging.getLogger("YczSaveImages")

# 选项 -> (扩展名, Pillow 编码器)
_FORMAT_SPECS = {
    "png": ("png", "PNG"),
    "jpeg": ("jpg", "JPEG"),
    "webp": ("webp", "WEBP"),
    "bmp": ("bmp", "BMP"),
    "tiff": ("tif", "TIFF"),
}

FORMAT_CHOICES = list(_FORMAT_SPECS.keys())

# 支持 alpha 通道的格式
_ALPHA_FORMATS = {"png", "webp", "tiff"}

# JPEG 色度抽样 -> Pillow subsampling 值
_JPEG_SUBSAMPLING = {"4:4:4": 0, "4:2:2": 1, "4:2:0": 2}

# WebP EXIF ASCII 标签：ComfyUI 前端会读取 EXIF 里的 ASCII 标签，
# 按 "key:value" 拆分，从而拿到 prompt / workflow。
_EXIF_WORKFLOW = 0x010E  # ImageDescription
_EXIF_PROMPT = 0x013B  # Artist
_EXIF_INFO = 0x0131  # Software

_NAMED_COLORS = {
    "white": (255, 255, 255),
    "black": (0, 0, 0),
    "red": (255, 0, 0),
    "green": (0, 128, 0),
    "blue": (0, 0, 255),
    "gray": (128, 128, 128),
    "grey": (128, 128, 128),
}


def _parse_color(value: str) -> tuple[int, int, int]:
    """解析 ``#RRGGBB`` / ``#RGB`` / ``r,g,b`` / 常见颜色名，默认白色。"""
    text = (value or "").strip()
    if not text:
        return (255, 255, 255)
    if text.lower() in _NAMED_COLORS:
        return _NAMED_COLORS[text.lower()]
    if "," in text:
        parts = [p.strip() for p in text.split(",")]
        if len(parts) == 3:
            try:
                return tuple(max(0, min(255, int(float(p)))) for p in parts)  # type: ignore[return-value]
            except ValueError:
                pass
    hex_text = text.lstrip("#")
    if len(hex_text) == 3:
        hex_text = "".join(ch * 2 for ch in hex_text)
    if len(hex_text) == 6:
        try:
            return tuple(int(hex_text[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]
        except ValueError:
            pass
    LOGGER.warning("YczSaveImages: 无法解析背景色 %r，使用白色。", value)
    return (255, 255, 255)


def _tensor_to_array(image: torch.Tensor) -> np.ndarray:
    """[H, W, C] float(0..1) -> clipped numpy 数组，至少 3 维。"""
    arr = image.detach().to("cpu", torch.float32).numpy()
    if arr.ndim == 2:
        arr = arr[..., None]
    return np.clip(arr, 0.0, 1.0)


def _to_pil(
    image: torch.Tensor,
    file_format: str,
    alpha_mode: str,
    background: tuple[int, int, int],
) -> Image.Image:
    """把 ComfyUI 的 IMAGE 张量转成 PIL 图像，按格式决定是否保留 alpha。"""
    arr = _tensor_to_array(image)
    channels = arr.shape[-1]

    # 单通道 -> 灰度
    if channels == 1:
        gray = np.round(arr[..., 0] * 255.0).astype(np.uint8)
        return Image.fromarray(gray, "L")

    if channels == 2:  # 灰度 + alpha，极少见，退化为灰度
        gray = np.round(arr[..., 0] * 255.0).astype(np.uint8)
        return Image.fromarray(gray, "L")

    rgb = arr[..., :3]
    has_alpha = channels >= 4
    keep_alpha = has_alpha and file_format in _ALPHA_FORMATS and alpha_mode != "flatten"

    # auto: 全不透明的 alpha 直接丢弃，避免 webp/png 白白变大一倍
    if keep_alpha and alpha_mode == "auto" and bool(np.all(arr[..., 3] >= 1.0 - 1e-4)):
        keep_alpha = False

    if keep_alpha:
        rgba = np.concatenate((rgb, arr[..., 3:4]), axis=-1)
        return Image.fromarray(np.round(rgba * 255.0).astype(np.uint8), "RGBA")

    # 需要合成到背景色（jpeg / bmp，或显式 flatten）
    if has_alpha:
        bg = np.asarray(background, dtype=np.float32) / 255.0
        alpha = arr[..., 3:4]
        rgb = rgb * alpha + bg * (1.0 - alpha)

    return Image.fromarray(np.round(rgb * 255.0).astype(np.uint8), "RGB")


def _json_dumps(value) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), default=str)


def _json_dumps_ascii(value) -> str:
    """EXIF ASCII 标签只能用 ASCII，中文用 \\uXXXX 转义。"""
    return json.dumps(value, ensure_ascii=True, separators=(",", ":"), default=str)


def _workflow_from_extra(extra_pnginfo):
    """从 EXTRA_PNGINFO 里取出 UI 工作流（nodes/links 结构）。"""
    if not isinstance(extra_pnginfo, dict):
        return None
    workflow = extra_pnginfo.get("workflow")
    if isinstance(workflow, str):
        try:
            workflow = json.loads(workflow)
        except (TypeError, ValueError):
            return None
    if isinstance(workflow, dict) and isinstance(workflow.get("nodes"), list):
        return workflow
    return None


def _is_api_prompt(prompt) -> bool:
    """是否是可被前端当作 API 提示词导入的扁平结构。"""
    if not isinstance(prompt, dict) or not prompt:
        return False
    return all(
        isinstance(node, dict)
        and isinstance(node.get("class_type"), str)
        and isinstance(node.get("inputs"), dict)
        for node in prompt.values()
    )


def _save_info(file_format: str, filename: str, width: int, height: int) -> dict:
    return {
        "node": "YczSaveImages",
        "format": file_format,
        "image": filename,
        "width": width,
        "height": height,
        "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    }


def _build_sidecar(prompt, extra_pnginfo, text: str, file_format: str, width: int, height: int):
    """构造可直接拖入 ComfyUI 的 JSON 内容。

    返回 ``(payload, kind)``，kind 为 ``workflow`` / ``api`` / ``meta``。
    """
    text = text if isinstance(text, str) else ""
    workflow = _workflow_from_extra(extra_pnginfo)
    info = _save_info(file_format, "", width, height)

    if workflow is not None:
        payload = copy.deepcopy(workflow)
        if prompt is not None:
            payload["prompt"] = prompt
        if text.strip():
            payload["text"] = text
        payload["ycz"] = info
        return payload, "workflow"

    if _is_api_prompt(prompt):
        payload = copy.deepcopy(prompt)
        for node in payload.values():
            if node.get("class_type") == "YczSaveImages":
                meta = node.get("_meta")
                if not isinstance(meta, dict):
                    meta = {}
                    node["_meta"] = meta
                meta["ycz"] = dict(info)
                if text.strip():
                    meta["ycz_text"] = text
        return payload, "api"

    payload: dict = {}
    if prompt is not None:
        payload["prompt"] = prompt
    if text.strip():
        payload["text"] = text
    payload["ycz"] = info
    return payload, "meta"


def _set_sidecar_image(payload: dict, kind: str, filename: str) -> None:
    if kind == "api":
        for node in payload.values():
            meta = node.get("_meta") if isinstance(node, dict) else None
            if isinstance(meta, dict) and isinstance(meta.get("ycz"), dict):
                meta["ycz"]["image"] = filename
        return
    info = payload.get("ycz")
    if isinstance(info, dict):
        info["image"] = filename


def _embedded_meta(prompt, extra_pnginfo, text: str, info: dict) -> dict:
    """写进图片文件内部的元数据（PNG 文本块 / WebP EXIF / JPEG 注释 / TIFF 描述）。"""
    embedded: dict = {}
    if prompt is not None:
        embedded["prompt"] = prompt
    workflow = _workflow_from_extra(extra_pnginfo)
    if workflow is not None:
        embedded["workflow"] = workflow
    if isinstance(text, str) and text.strip():
        embedded["text"] = text
    embedded["ycz"] = info
    return embedded


def _pnginfo(embedded: dict) -> PngImagePlugin.PngInfo:
    info = PngImagePlugin.PngInfo()
    for key, value in embedded.items():
        if isinstance(value, str):
            info.add_text(str(key), value)
        else:
            info.add_text(str(key), _json_dumps(value))
    return info


def _webp_exif(embedded: dict) -> Image.Exif:
    """ComfyUI 前端从 WebP 的 EXIF ASCII 标签按 "key:value" 读取 prompt/workflow。"""
    exif = Image.Exif()
    if "workflow" in embedded:
        exif[_EXIF_WORKFLOW] = b"workflow:" + _json_dumps_ascii(embedded["workflow"]).encode("ascii")
    if "prompt" in embedded:
        exif[_EXIF_PROMPT] = b"prompt:" + _json_dumps_ascii(embedded["prompt"]).encode("ascii")
    exif[_EXIF_INFO] = b"ycz:" + _json_dumps_ascii(embedded["ycz"]).encode("ascii")
    return exif


def _encode_image(
    pil_image: Image.Image,
    file_format: str,
    options: dict,
    embedded: dict,
    embed: bool,
) -> bytes:
    """把 PIL 图像编码成目标格式的字节流。"""
    buffer = io.BytesIO()
    payload = _json_dumps(embedded).encode("utf-8")

    if file_format == "png":
        kwargs = {"compress_level": int(options["png_compress_level"])}
        if embed:
            kwargs["pnginfo"] = _pnginfo(embedded)
        pil_image.save(buffer, "PNG", **kwargs)

    elif file_format == "jpeg":
        kwargs = {
            "quality": int(options["quality"]),
            "optimize": True,
            "progressive": bool(options["jpeg_progressive"]),
            "subsampling": _JPEG_SUBSAMPLING.get(options["jpeg_subsampling"], 2),
        }
        if embed:
            try:
                pil_image.save(buffer, "JPEG", comment=payload, **kwargs)
            except (ValueError, OSError) as exc:
                # JPEG COM 段最大 64KB，工作流过大时退回纯图片 + JSON 伴生文件
                LOGGER.warning("YczSaveImages: JPEG 注释过大，跳过内嵌元数据（%s）。", exc)
                buffer = io.BytesIO()
                pil_image.save(buffer, "JPEG", **kwargs)
        else:
            pil_image.save(buffer, "JPEG", **kwargs)

    elif file_format == "webp":
        kwargs = {
            "quality": int(options["quality"]),
            "method": int(options["webp_method"]),
            "lossless": bool(options["webp_lossless"]),
        }
        if embed:
            try:
                pil_image.save(buffer, "WEBP", exif=_webp_exif(embedded), **kwargs)
            except (ValueError, OSError) as exc:
                LOGGER.warning("YczSaveImages: WebP EXIF 写入失败，跳过内嵌元数据（%s）。", exc)
                buffer = io.BytesIO()
                pil_image.save(buffer, "WEBP", **kwargs)
        else:
            pil_image.save(buffer, "WEBP", **kwargs)

    elif file_format == "bmp":
        pil_image.save(buffer, "BMP")

    elif file_format == "tiff":
        kwargs = {"compression": "tiff_lzw"}
        if embed:
            kwargs["tiffinfo"] = {270: _json_dumps(embedded)}  # ImageDescription
        pil_image.save(buffer, "TIFF", **kwargs)

    else:  # pragma: no cover - 由下拉选项保证不会走到这里
        raise ValueError(f"YczSaveImages: 不支持的格式 {file_format!r}，可选：{FORMAT_CHOICES}")

    return buffer.getvalue()


def _write_json(path: str, payload: dict) -> None:
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2, default=str)


class YczSaveImages:
    """多格式保存图片，并写出可直接拖回 ComfyUI 的同名 JSON。"""

    def __init__(self):
        self.output_dir = folder_paths.get_output_directory()
        self.type = "output"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "images": ("IMAGE", {"tooltip": "要保存的图像批次。"}),
                "filename_prefix": (
                    "STRING",
                    {
                        "default": "Ycz/ComfyUI",
                        "tooltip": (
                            "文件名前缀，可包含子目录与格式化标记，例如 "
                            "%date:yyyy-MM-dd% 或 %Empty Latent Image.width%。"
                        ),
                    },
                ),
                "format": (
                    FORMAT_CHOICES,
                    {
                        "default": "png",
                        "tooltip": "保存格式：png / jpeg / webp / bmp / tiff。",
                    },
                ),
            },
            "optional": {
                "quality": (
                    "INT",
                    {
                        "default": 95,
                        "min": 1,
                        "max": 100,
                        "step": 1,
                        "tooltip": "jpeg / webp 的有损质量，越大越清晰、文件越大。",
                    },
                ),
                "png_compress_level": (
                    "INT",
                    {
                        "default": 6,
                        "min": 0,
                        "max": 9,
                        "step": 1,
                        "tooltip": "PNG 压缩级别，0 最快、9 最小（均为无损）。",
                    },
                ),
                "webp_lossless": (
                    "BOOLEAN",
                    {
                        "default": False,
                        "label_on": "lossless",
                        "label_off": "lossy",
                        "tooltip": "WebP 是否无损；开启后 quality 只影响压缩努力程度。",
                    },
                ),
                "webp_method": (
                    "INT",
                    {
                        "default": 4,
                        "min": 0,
                        "max": 6,
                        "step": 1,
                        "tooltip": "WebP 编码速度/质量权衡，0 最快、6 最慢最小。",
                    },
                ),
                "jpeg_subsampling": (
                    ["4:2:0", "4:2:2", "4:4:4"],
                    {
                        "default": "4:2:0",
                        "tooltip": "JPEG 色度抽样；4:4:4 保留最多色彩细节。",
                    },
                ),
                "jpeg_progressive": (
                    "BOOLEAN",
                    {"default": False, "tooltip": "是否保存为渐进式 JPEG。"},
                ),
                "alpha_mode": (
                    ["auto", "keep", "flatten"],
                    {
                        "default": "auto",
                        "tooltip": (
                            "alpha 处理：auto 保留不透明以外的 alpha；keep 强制保留；"
                            "flatten 合成到背景色上。jpeg / bmp 始终合成。"
                        ),
                    },
                ),
                "background_color": (
                    "STRING",
                    {
                        "default": "#FFFFFF",
                        "tooltip": "合成 alpha 时使用的背景色，支持 #RRGGBB / #RGB / r,g,b / white, black 等。",
                    },
                ),
                "save_metadata_json": (
                    "BOOLEAN",
                    {
                        "default": True,
                        "tooltip": "是否在图片旁写入同名 .json（可直接拖入 ComfyUI 还原工作流）。",
                    },
                ),
                "metadata_text": (
                    "STRING",
                    {
                        "default": "",
                        "multiline": True,
                        "tooltip": "额外文本（提示词、备注等），会写入同 JSON 的 text / _meta.ycz_text 字段。",
                    },
                ),
                "embed_metadata": (
                    "BOOLEAN",
                    {
                        "default": True,
                        "tooltip": "是否把元数据内嵌进图片文件（png/webp 可拖回工作流，jpeg/tiff 仅作记录，bmp 忽略）。",
                    },
                ),
            },
            "hidden": {"prompt": "PROMPT", "extra_pnginfo": "EXTRA_PNGINFO"},
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("images",)
    FUNCTION = "save_images"
    OUTPUT_NODE = True

    CATEGORY = "ycz/image"
    DESCRIPTION = "按 png/jpeg/webp/bmp/tiff 保存图像，并把 prompt/workflow 写成可拖回 ComfyUI 的同名 JSON 文件。"
    SEARCH_ALIASES = [
        "save image",
        "save images",
        "export",
        "webp",
        "jpeg",
        "jpg",
        "tiff",
        "bmp",
        "保存图片",
    ]

    def save_images(
        self,
        images,
        filename_prefix="Ycz/ComfyUI",
        format="png",
        quality=95,
        png_compress_level=6,
        webp_lossless=False,
        webp_method=4,
        jpeg_subsampling="4:2:0",
        jpeg_progressive=False,
        alpha_mode="auto",
        background_color="#FFFFFF",
        save_metadata_json=True,
        metadata_text="",
        embed_metadata=True,
        prompt=None,
        extra_pnginfo=None,
    ):
        if format not in _FORMAT_SPECS:
            raise ValueError(
                f"YczSaveImages: 不支持的格式 {format!r}，可选：{FORMAT_CHOICES}"
            )

        if not isinstance(filename_prefix, str) or not filename_prefix.strip():
            filename_prefix = "Ycz/ComfyUI"

        output_dir = folder_paths.get_output_directory()
        full_output_folder, filename, counter, subfolder, _ = folder_paths.get_save_image_path(
            filename_prefix,
            output_dir,
            images[0].shape[1],
            images[0].shape[0],
        )

        extension, _encoder = _FORMAT_SPECS[format]
        options = {
            "quality": max(1, min(100, int(quality))),
            "png_compress_level": max(0, min(9, int(png_compress_level))),
            "webp_lossless": bool(webp_lossless),
            "webp_method": max(0, min(6, int(webp_method))),
            "jpeg_subsampling": jpeg_subsampling,
            "jpeg_progressive": bool(jpeg_progressive),
        }
        background = _parse_color(background_color)

        metadata_disabled = bool(getattr(args, "disable_metadata", False))
        write_json = bool(save_metadata_json) and not metadata_disabled
        embed = bool(embed_metadata) and not metadata_disabled

        height = int(images[0].shape[0])
        width = int(images[0].shape[1])
        sidecar, sidecar_kind = _build_sidecar(
            prompt,
            extra_pnginfo,
            metadata_text,
            format,
            width,
            height,
        )

        results = []
        for batch_number, image in enumerate(images):
            name = filename.replace("%batch_num%", str(batch_number))
            file_name = f"{name}_{counter:05}.{extension}"
            file_path = os.path.join(full_output_folder, file_name)

            info = _save_info(format, file_name, int(image.shape[1]), int(image.shape[0]))
            embedded = _embedded_meta(prompt, extra_pnginfo, metadata_text, info)

            pil_image = _to_pil(image, format, alpha_mode, background)
            encoded = _encode_image(pil_image, format, options, embedded, embed)

            with open(file_path, "wb") as handle:
                handle.write(encoded)

            if write_json:
                _set_sidecar_image(sidecar, sidecar_kind, file_name)
                _write_json(os.path.splitext(file_path)[0] + ".json", sidecar)

            results.append(
                {
                    "filename": file_name,
                    "subfolder": subfolder,
                    "type": self.type,
                }
            )
            counter += 1

        return {"ui": {"images": results}, "result": (images,)}


NODE_CLASS_MAPPINGS = {"YczSaveImages": YczSaveImages}
NODE_DISPLAY_NAME_MAPPINGS = {"YczSaveImages": "Save Images (Ycz 多格式)"}