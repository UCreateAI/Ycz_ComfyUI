#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""微信公众号（订阅号 / 服务号）文章发布工具 —— 官方 API 版。

把本仓库 articles/ 下的 Markdown 实测文章发布到公众号草稿箱：

    Markdown → 微信兼容 HTML（全内联样式）→ 本地图片转 JPG 并上传微信 CDN
    → 上传封面（900×383）→ 创建草稿（draft/add）→ 可选群发（freepublish/submit）

账号配置放在 config/wechat_mp.yaml（模板：config/wechat_mp.example.yaml），
凭据也可通过命令行参数、环境变量或交互输入提供，脚本本身不内置任何账号。

依赖：requests、Pillow、markdown、PyYAML
    pip install requests pillow markdown pyyaml

示例：
    python skills/wechat-mp-publish/publish.py --list-accounts
    python skills/wechat-mp-publish/publish.py \\
        "articles/2026/12/Unlimited-SVG/Unlimited-SVG实测.md" --dry-run
    python skills/wechat-mp-publish/publish.py \\
        "articles/2026/12/Unlimited-SVG/Unlimited-SVG实测.md" --account 优创造智能
"""

from __future__ import annotations

import argparse
import getpass
import io
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any
from urllib.parse import unquote

API_BASE = "https://api.weixin.qq.com/cgi-bin"
TOKEN_URL = f"{API_BASE}/token"
UPLOADIMG_URL = f"{API_BASE}/media/uploadimg"
MATERIAL_URL = f"{API_BASE}/material/add_material"
DRAFT_ADD_URL = f"{API_BASE}/draft/add"
FREEPUBLISH_SUBMIT_URL = f"{API_BASE}/freepublish/submit"
FREEPUBLISH_GET_URL = f"{API_BASE}/freepublish/get"

SKILL_DIR = Path(__file__).resolve().parent


def _find_repo_root(start: Path) -> Path:
    for p in (start, *start.parents):
        if (p / ".git").exists():
            return p
    for p in (start, *start.parents):
        if (p / "articles").is_dir() and (p / "config").is_dir():
            return p
    return start.parents[2]


REPO_ROOT = _find_repo_root(SKILL_DIR)
CACHE_DIR = SKILL_DIR / ".cache"
CREDENTIALS_FILE = CACHE_DIR / "credentials.json"
TOKEN_FILE = CACHE_DIR / "token.json"
PREVIEW_DIR = CACHE_DIR / "preview"
DEFAULT_CONFIG_NAMES = ("wechat_mp.yaml", "wechat_mp.yml")

# 微信接口常见错误码的排查提示
ERROR_HINTS = {
    40001: "AppSecret 错误或 access_token 已失效；请核对「开发者ID」里的 AppSecret",
    40002: "grant_type 不正确",
    40007: "media_id 无效或不属于当前公众号（封面素材必须由本账号上传）",
    40013: "AppID 不合法，请核对公众号 AppID",
    40125: "AppSecret 不合法，请重新生成或复制完整的 AppSecret",
    40164: "调用来源 IP 不在公众号后台「IP 白名单」中，请在 设置与开发 → 基本配置 添加本机公网 IP",
    45003: "标题超过长度限制（draft/add 为 32 个字）",
    45004: "摘要超过长度限制（120 个字）",
    45009: "接口调用超过当日/当分钟配额",
    45028: "素材或正文图片过多、过大",
    45166: "正文含微信不支持的 HTML 标签或 CSS（本脚本会自动清理，若仍出现请检查文中内嵌 HTML）",
    48001: "当前公众号未获得该接口权限（未认证订阅号通常无草稿/发布接口权限）",
}

INLINE_STYLES = {
    "p": "margin:0 0 1.2em;font-size:16px;line-height:1.8;color:#3f3f3f;",
    "h1": "margin:1.6em 0 .8em;font-size:22px;font-weight:700;line-height:1.4;color:#1a1a1a;",
    "h2": "margin:1.8em 0 .8em;padding-left:10px;border-left:4px solid #07c160;"
          "font-size:20px;font-weight:700;line-height:1.4;color:#1a1a1a;",
    "h3": "margin:1.4em 0 .6em;font-size:17px;font-weight:700;line-height:1.4;color:#1a1a1a;",
    "h4": "margin:1.2em 0 .5em;font-size:16px;font-weight:700;line-height:1.4;color:#1a1a1a;",
    "h5": "margin:1.2em 0 .5em;font-size:15px;font-weight:700;line-height:1.4;color:#1a1a1a;",
    "h6": "margin:1.2em 0 .5em;font-size:15px;font-weight:700;line-height:1.4;color:#1a1a1a;",
    "blockquote": "margin:1.2em 0;padding:12px 14px;background:#f7f8fa;border-left:4px solid #07c160;"
                  "border-radius:2px;color:#55606b;font-size:15px;line-height:1.8;",
    "ul": "margin:.8em 0;padding-left:1.4em;",
    "ol": "margin:.8em 0;padding-left:1.4em;",
    "li": "margin:.35em 0;line-height:1.8;font-size:16px;color:#3f3f3f;",
    "table": "border-collapse:collapse;width:100%;font-size:14px;margin:1.2em 0;",
    "th": "border:1px solid #e3e6ea;padding:8px 10px;background:#f7f8fa;font-weight:700;"
          "text-align:left;word-break:break-word;",
    "td": "border:1px solid #e3e6ea;padding:8px 10px;text-align:left;word-break:break-word;",
    "pre": "margin:1.2em 0;padding:12px 14px;background:#f6f8fa;border-radius:6px;"
           "white-space:pre-wrap;word-break:break-word;font-size:13px;line-height:1.6;",
    "a": "color:#576b95;text-decoration:none;",
    "hr": "border:none;border-top:1px solid #ececec;margin:2em 0;",
    "strong": "font-weight:700;",
    "em": "font-style:italic;",
    "img": "max-width:100%;height:auto;display:block;margin:1.2em auto;border-radius:4px;",
}
INLINE_CODE_STYLE = ("background:#f2f3f5;padding:2px 5px;border-radius:3px;"
                     "color:#d14a4a;font-size:90%;font-family:Menlo,Consolas,monospace;")
PRE_CODE_STYLE = "color:inherit;background:none;padding:0;font-size:inherit;font-family:Menlo,Consolas,monospace;"

# 文章里常用的「装饰性 class」：微信会丢掉 <style>，这里按 class 补内联样式
CLASS_STYLES = {
    "intro-box": "margin:1.4em 0;padding:14px 16px;background:#eef7ff;border-left:4px solid #1a73e8;"
                 "border-radius:4px;font-size:15px;line-height:1.8;color:#2b3a4a;",
    "warn-box": "margin:1.4em 0;padding:14px 16px;background:#fff6e8;border-left:4px solid #f5a623;"
                "border-radius:4px;font-size:15px;line-height:1.8;color:#5b4a2f;",
    "section-note": "margin:1.4em 0;padding:12px 14px;background:#f7f8fa;border-left:4px solid #b9c0ca;"
                    "border-radius:4px;font-size:14px;line-height:1.8;color:#55606b;",
    "img-show": "margin:1.6em 0;",
    "img-grid": "margin:1.2em 0;",
    "cap": "display:block;margin:.5em 0 0;font-size:13px;line-height:1.6;color:#8a94a3;text-align:center;",
}
BOX_CLASSES = ("intro-box", "warn-box", "section-note")

MAX_CONTENT_CHARS = 20000      # 官方正文上限（判的是去掉标签后的可见正文，不是 HTML 源码）
MAX_CONTENT_BYTES = 1_000_000  # 正文 HTML 不能超过 1MB
MAX_TITLE_CHARS = 64           # 文档写「≤32 字」，2026-12 实测平台按 64 字校验（35 字可通过）
MAX_AUTHOR_CHARS = 16          # draft/add：作者不超过 16 个字（平台实测 8 字以上可能 45110）
MAX_DIGEST_CHARS = 120         # draft/add：摘要不超过 120 个字
MAX_UPLOAD_BYTES = 1_000_000   # uploadimg 单图 < 1MB
MAX_BODY_WIDTH = 1440          # 正文图片最大宽度
COVER_SIZE = (900, 383)        # 公众号头图推荐 2.35:1

# 文章结尾固定的「仓库地址 + 国内加速克隆」信息
GITHUB_FAST_HOST = "https://githubfast.com"


class WxError(RuntimeError):
    """微信接口返回的错误。"""

    def __init__(self, code: Any, msg: str, action: str = ""):
        self.code = code
        self.msg = msg
        hint = ERROR_HINTS.get(code) if isinstance(code, int) else None
        text = f"微信接口错误 {code}: {msg}"
        if hint:
            text += f"\n提示：{hint}"
        if action:
            text += f"\n位置：{action}"
        super().__init__(text)


# --------------------------------------------------------------------------- 基础工具

def log(msg: str) -> None:
    print(msg, flush=True)


def warn(msg: str) -> None:
    print(f"[警告] {msg}", flush=True)


def setup_console() -> None:
    """Windows 控制台默认 GBK，统一改 UTF-8，避免中文/表情打印崩溃。"""
    for stream in (sys.stdout, sys.stderr):
        enc = (getattr(stream, "encoding", "") or "").lower()
        if enc not in ("utf-8", "utf8"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
            except Exception:
                pass


def require(pkg: str, pip_name: str | None = None):
    import importlib

    try:
        return importlib.import_module(pkg)
    except ImportError:
        raise SystemExit(f"缺少依赖 {pkg}，请先安装：pip install {pip_name or pkg.split('.')[0]}")


def truncate_text(text: str, max_chars: int) -> str:
    return text if len(text) <= max_chars else text[:max_chars]


def visible_text(html: str) -> str:
    """去掉标签后的可见正文（微信的 2 万字符限制按这个算）。"""
    t = re.sub(r"<(script|style)\b[\s\S]*?</\1>", " ", html, flags=re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"&nbsp;", " ", t)
    t = re.sub(r"&[a-z#0-9]+;", " ", t, flags=re.I)
    return re.sub(r"\s+", " ", t).strip()


def strip_front_matter(md: str) -> str:
    m = re.match(r"^---\r?\n.*?\r?\n---\r?\n", md, flags=re.S)
    return md[m.end():] if m else md


def plain_text(md: str) -> str:
    t = re.sub(r"```.*?```", " ", md, flags=re.S)
    t = re.sub(r"`[^`]*`", " ", t)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", t)
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"^\s{0,3}#{1,6}\s*", "", t, flags=re.M)
    t = re.sub(r"^\s{0,3}>\s?", "", t, flags=re.M)
    t = re.sub(r"[*_~|>`-]+", " ", t)
    t = re.sub(r"\s+", " ", t)
    return t.strip()


def extract_h1(md: str) -> str:
    m = re.search(r"^\s{0,3}#\s+(.+?)\s*#*\s*$", md, flags=re.M)
    return m.group(1).strip() if m else ""


def mask(value: str) -> str:
    if not value:
        return "(空)"
    if len(value) <= 8:
        return value[:2] + "*" * max(0, len(value) - 2)
    return f"{value[:4]}…{value[-4:]}"


def as_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value).strip()


def as_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    return as_text(value).lower() in ("1", "true", "yes", "y", "on")


# --------------------------------------------------------------------------- 配置

def resolve_config_path(args: argparse.Namespace) -> Path | None:
    if args.config:
        return Path(args.config).expanduser().resolve()
    env = os.environ.get("WX_MP_CONFIG", "").strip()
    if env:
        return Path(env).expanduser().resolve()
    for name in DEFAULT_CONFIG_NAMES:
        p = REPO_ROOT / "config" / name
        if p.is_file():
            return p
    return None


def load_config(path: Path) -> dict[str, Any]:
    yaml = require("yaml", "pyyaml")
    try:
        data = yaml.safe_load(path.read_text("utf-8-sig")) or {}
    except Exception as e:
        raise SystemExit(f"配置文件解析失败：{path}\n{e}")
    if not isinstance(data, dict):
        raise SystemExit(f"配置文件格式不对（应为 mapping）：{path}")
    data.setdefault("accounts", {})
    if not isinstance(data["accounts"], dict):
        raise SystemExit(f"accounts 应为 mapping：{path}")
    return data


def pick_account(cfg: dict[str, Any], name: str) -> tuple[str, dict[str, Any]] | None:
    accounts: dict[str, Any] = cfg.get("accounts") or {}
    if not accounts:
        return None
    wanted = name or str(cfg.get("default") or "")
    if wanted and wanted in accounts and isinstance(accounts[wanted], dict):
        return wanted, accounts[wanted]
    if not wanted and len(accounts) == 1:
        key = next(iter(accounts))
        return key, accounts[key]
    return None


def account_secret(entry: dict[str, Any]) -> str:
    for key in ("appsecret", "secret"):
        if entry.get(key) is not None:
            return as_text(entry[key])
    return ""


def load_saved_credentials() -> dict[str, Any]:
    if not CREDENTIALS_FILE.exists():
        return {"accounts": {}, "default": ""}
    try:
        data = json.loads(CREDENTIALS_FILE.read_text("utf-8"))
        data.setdefault("accounts", {})
        data.setdefault("default", "")
        return data
    except Exception:
        warn(f"凭据缓存无法解析，已忽略：{CREDENTIALS_FILE}")
        return {"accounts": {}, "default": ""}


def save_account(name: str, appid: str, secret: str) -> None:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    data = load_saved_credentials()
    data["accounts"][name] = {"appid": appid, "secret": secret}
    data["default"] = name
    CREDENTIALS_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), "utf-8")
    try:
        os.chmod(CREDENTIALS_FILE, 0o600)
    except Exception:
        pass
    log(f"凭据已保存到 {CREDENTIALS_FILE}（请勿提交到公开仓库）")


def print_accounts(cfg_path: Path | None, cfg: dict[str, Any] | None, saved: dict[str, Any]) -> None:
    if cfg_path and cfg is not None:
        accounts = cfg.get("accounts") or {}
        log(f"配置文件：{cfg_path}（默认账号：{cfg.get('default') or '(未设置)'}）")
        if accounts:
            for name, entry in accounts.items():
                entry = entry if isinstance(entry, dict) else {}
                log(f"  - {name}: appid={mask(as_text(entry.get('appid')))} "
                    f"secret={mask(account_secret(entry))}")
        else:
            log("  （配置里还没有账号）")
    else:
        log(f"配置文件：未找到（可复制 config/wechat_mp.example.yaml 为 config/wechat_mp.yaml）")

    accounts = saved.get("accounts") or {}
    if accounts:
        log(f"本地缓存：{CREDENTIALS_FILE}（默认账号：{saved.get('default') or '(未设置)'}）")
        for name, entry in accounts.items():
            log(f"  - {name}: appid={mask(as_text(entry.get('appid')))} "
                f"secret={mask(as_text(entry.get('secret')))}")
    else:
        log("本地缓存：无")


def resolve_credentials(args: argparse.Namespace, cfg: dict[str, Any] | None = None
                        ) -> tuple[str, str, str, dict[str, Any]]:
    """返回 (appid, secret, 账号名, 账号配置)。

    优先级：命令行参数 > 环境变量 > config/wechat_mp.yaml > 本地缓存 > 交互输入。
    """
    def maybe_save(appid: str, secret: str, account: str, entry: dict[str, Any]):
        if args.save_credentials:
            save_account(account, appid, secret)
        return appid, secret, account, entry

    if args.appid and args.secret:
        return maybe_save(args.appid, args.secret, args.account or "cli", {})
    if bool(args.appid) != bool(args.secret):
        raise SystemExit("--appid 和 --secret 必须同时提供")

    env_appid = os.environ.get("WX_MP_APPID", "").strip()
    env_secret = os.environ.get("WX_MP_SECRET", "").strip()
    if env_appid and env_secret:
        return maybe_save(env_appid, env_secret, args.account or "env", {})

    if cfg:
        picked = pick_account(cfg, args.account)
        if picked:
            name, entry = picked
            appid = as_text(entry.get("appid"))
            secret = account_secret(entry)
            if appid and secret:
                return appid, secret, name, entry
            raise SystemExit(f"配置里账号「{name}」缺少 appid 或 appsecret，请补全 config 文件")
        if args.account:
            available = ", ".join(cfg.get("accounts") or {}) or "(空)"
            raise SystemExit(f"配置里没有账号「{args.account}」，可选：{available}")

    saved = load_saved_credentials()
    accounts = saved["accounts"]
    name = args.account or saved["default"]
    if name and name in accounts:
        entry = accounts[name]
        return entry.get("appid", ""), entry.get("secret", ""), name, {}
    if not name and len(accounts) == 1:
        name, entry = next(iter(accounts.items()))
        return entry.get("appid", ""), entry.get("secret", ""), name, {}

    interactive = sys.stdin.isatty()
    if not interactive:
        raise SystemExit(
            "未找到公众号凭据。请任选一种：\n"
            "  1) 复制 config/wechat_mp.example.yaml 为 config/wechat_mp.yaml 并填写\n"
            "  2) 传 --appid/--secret\n"
            "  3) 设置环境变量 WX_MP_APPID / WX_MP_SECRET\n"
            "  4) 在终端里交互输入"
        )

    log("需要微信公众号接口凭据（公众号后台 → 设置与开发 → 基本配置 → 开发者ID）。")
    appid = input("AppID: ").strip()
    secret = getpass.getpass("AppSecret（输入不回显，即接口 Access Key）: ").strip()
    if not appid or not secret:
        raise SystemExit("AppID / AppSecret 不能为空")
    account = args.account or "interactive"
    return maybe_save(appid, secret, account, {})


# --------------------------------------------------------------------------- HTTP

class WxClient:
    def __init__(self, appid: str, secret: str):
        import requests  # noqa: F401  (延迟导入，便于给出友好报错)

        self.requests = requests
        self.appid = appid
        self.secret = secret
        self._token: str = ""
        self._session = requests.Session()
        self._uploaded: dict[str, str] = {}  # 本地图片 -> 微信 CDN URL

    # ---- token ---------------------------------------------------------
    def _load_token_cache(self) -> dict[str, Any]:
        if not TOKEN_FILE.exists():
            return {}
        try:
            return json.loads(TOKEN_FILE.read_text("utf-8"))
        except Exception:
            return {}

    def token(self, force: bool = False) -> str:
        if self._token and not force:
            return self._token

        cache = self._load_token_cache()
        entry = cache.get(self.appid) or {}
        if entry.get("access_token") and entry.get("expires_at", 0) - 300 > time.time():
            self._token = entry["access_token"]
            return self._token

        try:
            resp = self._session.get(
                TOKEN_URL,
                params={
                    "grant_type": "client_credential",
                    "appid": self.appid,
                    "secret": self.secret,
                },
                timeout=20,
            )
        except self.requests.RequestException as e:
            raise SystemExit(f"网络异常，无法访问微信接口（检查代理/DNS）：{e}")

        data = self._safe_json(resp, "获取 access_token")
        if "access_token" not in data:
            raise WxError(data.get("errcode", "unknown"), data.get("errmsg", "获取 access_token 失败"),
                          "GET /cgi-bin/token")

        self._token = data["access_token"]
        cache[self.appid] = {
            "access_token": self._token,
            "expires_at": time.time() + int(data.get("expires_in", 7200)),
        }
        try:
            CACHE_DIR.mkdir(parents=True, exist_ok=True)
            TOKEN_FILE.write_text(json.dumps(cache, ensure_ascii=False, indent=2), "utf-8")
        except Exception:
            pass
        return self._token

    # ---- helpers -------------------------------------------------------
    @staticmethod
    def _safe_json(resp, action: str) -> dict[str, Any]:
        try:
            return resp.json()
        except Exception:
            text = (resp.text or "")[:300]
            raise SystemExit(f"{action} 返回内容不是 JSON（HTTP {resp.status_code}）：{text}")

    def _post_json(self, url: str, payload: dict[str, Any], action: str) -> dict[str, Any]:
        try:
            resp = self._session.post(url, data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                                      headers={"Content-Type": "application/json;charset=utf-8"}, timeout=40)
        except self.requests.RequestException as e:
            raise SystemExit(f"{action} 网络异常：{e}")
        data = self._safe_json(resp, action)
        if data.get("errcode"):
            raise WxError(data["errcode"], data.get("errmsg", ""), action)
        return data

    def _post_image(self, url: str, jpg: bytes, filename: str, action: str) -> dict[str, Any]:
        try:
            resp = self._session.post(url, files={"media": (filename, jpg, "image/jpeg")}, timeout=90)
        except self.requests.RequestException as e:
            raise SystemExit(f"{action} 网络异常：{e}")
        return self._safe_json(resp, action)

    # ---- 微信 API ------------------------------------------------------
    def upload_body_image(self, path: Path) -> str:
        key = str(path).lower()
        if key in self._uploaded:
            return self._uploaded[key]
        jpg = image_to_jpg(path, max_width=MAX_BODY_WIDTH, max_bytes=MAX_UPLOAD_BYTES)
        token = self.token()
        data = self._post_image(f"{UPLOADIMG_URL}?access_token={token}", jpg, "image.jpg", f"上传正文图片 {path.name}")
        if data.get("errcode") or not data.get("url"):
            raise WxError(data.get("errcode", "unknown"), data.get("errmsg", "上传图片失败"), f"uploadimg {path.name}")
        self._uploaded[key] = data["url"]
        return data["url"]

    def upload_cover(self, path: Path) -> str:
        jpg = image_to_cover_jpg(path)
        token = self.token()
        data = self._post_image(
            f"{MATERIAL_URL}?access_token={token}&type=image", jpg, "cover.jpg", f"上传封面 {path.name}"
        )
        if data.get("errcode") or not data.get("media_id"):
            raise WxError(data.get("errcode", "unknown"), data.get("errmsg", "上传封面失败"), "material/add_material")
        return data["media_id"]

    def add_draft(self, article: dict[str, Any]) -> str:
        token = self.token()
        data = self._post_json(f"{DRAFT_ADD_URL}?access_token={token}", {"articles": [article]}, "创建草稿 draft/add")
        media_id = data.get("media_id")
        if not media_id:
            raise SystemExit(f"创建草稿未返回 media_id：{data}")
        return media_id

    def publish_draft(self, media_id: str) -> dict[str, Any]:
        token = self.token()
        data = self._post_json(f"{FREEPUBLISH_SUBMIT_URL}?access_token={token}", {"media_id": media_id},
                               "发布 freepublish/submit")
        publish_id = data.get("publish_id")
        if not publish_id:
            return data
        for _ in range(10):
            time.sleep(3)
            status = self._post_json(f"{FREEPUBLISH_GET_URL}?access_token={token}", {"publish_id": publish_id},
                                     "查询发布状态 freepublish/get")
            if status.get("publish_status") in (0, 1, 2):  # 0 成功，1 发布中，2 原创校验失败
                status["publish_id"] = publish_id
                return status
        return {"publish_id": publish_id, "publish_status": "timeout"}


# --------------------------------------------------------------------------- 图片处理

def _open_image(path: Path):
    Image = require("PIL.Image")
    ImageOps = require("PIL.ImageOps")
    try:
        im = Image.open(path)
        im.load()
    except Exception as e:
        raise SystemExit(f"无法读取图片 {path}：{e}")
    return im, Image, ImageOps


def _to_rgb(im, Image):
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        rgba = im.convert("RGBA")
        bg = Image.new("RGB", rgba.size, "white")
        bg.paste(rgba, mask=rgba.split()[-1])
        return bg
    return im.convert("RGB")


def image_to_jpg(path: Path, max_width: int = MAX_BODY_WIDTH, max_bytes: int = MAX_UPLOAD_BYTES) -> bytes:
    im, Image, ImageOps = _open_image(path)
    im = _to_rgb(im, Image)
    if max_width and im.width > max_width:
        im = im.resize((max_width, round(im.height * max_width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    for quality in range(88, 45, -6):
        buf.seek(0)
        buf.truncate()
        im.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
        if buf.tell() <= max_bytes:
            break
    return buf.getvalue()


def image_to_cover_jpg(path: Path) -> bytes:
    im, Image, ImageOps = _open_image(path)
    im = _to_rgb(im, Image)
    im = ImageOps.fit(im, COVER_SIZE, method=Image.LANCZOS, centering=(0.5, 0.5))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=92, optimize=True, progressive=True)
    return buf.getvalue()


# --------------------------------------------------------------------------- HTML 渲染

def _add_style(html: str, tag: str, style: str) -> str:
    pattern = re.compile(rf"<{tag}(\s[^>]*)?>", re.I)

    def repl(m: re.Match) -> str:
        attrs = m.group(1) or ""
        if re.search(r"\bstyle\s*=", attrs, re.I):
            return m.group(0)
        return f"<{tag}{attrs} style=\"{style}\">"

    return pattern.sub(repl, html)


def apply_inline_styles(html: str) -> str:
    # <pre><code> 里的 code 不要套内联代码底色
    html = re.sub(
        r"<pre(\s[^>]*)?>\s*<code(\s[^>]*)?>",
        lambda m: (f"<pre{m.group(1) or ''} style=\"{INLINE_STYLES['pre']}\">"
                   f"<code{m.group(2) or ''} style=\"{PRE_CODE_STYLE}\">"),
        html,
        flags=re.I,
    )
    for tag, style in INLINE_STYLES.items():
        if tag == "pre":
            continue
        html = _add_style(html, tag, style)
    # 剩余的 <code> 是行内代码
    html = _add_style(html, "code", INLINE_CODE_STYLE)
    return html


TAG_WITH_CLASS_RE = re.compile(r"""<[a-zA-Z][^>]*\bclass\s*=\s*(["'])([^"']*)\1[^>]*>""")


def apply_class_styles(html: str) -> str:
    """给文章里自定义的装饰 class（intro-box、warn-box、cap 等）补内联样式。"""

    def repl(m: re.Match) -> str:
        tag = m.group(0)
        styles = "".join(CLASS_STYLES[c] for c in m.group(2).split() if c in CLASS_STYLES)
        if not styles:
            return tag
        if re.search(r"""\bstyle\s*=\s*(["'])[^"']*\1""", tag, re.I):
            return re.sub(r"""(\bstyle\s*=\s*["'])([^"']*)(["'])""",
                          lambda mm: mm.group(1) + mm.group(2) + styles + mm.group(3),
                          tag, count=1, flags=re.I)
        return tag[:-1].rstrip() + f' style="{styles}">'

    return TAG_WITH_CLASS_RE.sub(repl, html)


BOX_RE = re.compile(r"""<(div)\b[^>]*\bclass\s*=\s*["'][^"']*\b(?:%s)\b[^"']*["'][^>]*>(%s)</div>"""
                    % ("|".join(BOX_CLASSES), r"<p\b[^>]*>[\s\S]*?</p>"), re.I)


def _tighten_box_paragraphs(html: str) -> str:
    """提示框/说明框里只有一个段落，去掉 p 的下外边距，避免框底留白。"""
    return BOX_RE.sub(lambda m: m.group(0).replace("margin:0 0 1.2em;", "margin:0;", 1), html)


PRE_OR_CODE_RE = re.compile(r"(<pre\b[\s\S]*?</pre>|<code\b[\s\S]*?</code>)", re.I)


def _fix_loose_markup(text: str) -> str:
    # 原始 HTML 块里的 Markdown 不会被解析，这里兜底
    text = re.sub(r"\*\*(?=\S)([^*\n]+?)\*\*", r"<strong>\1</strong>", text)
    # `<100`、`< 5` 这类裸小于号会被当成标签开头，转成实体
    text = re.sub(r"<(?=[\d\s])", "&lt;", text)
    return text


def fix_loose_markup(html: str) -> str:
    """修正 raw HTML 块里遗留的 **强调** 与裸 `<`（代码块内不动）。"""
    parts = PRE_OR_CODE_RE.split(html)
    return "".join(p if PRE_OR_CODE_RE.fullmatch(p) else _fix_loose_markup(p) for p in parts)


def md_to_html(md_text: str) -> str:
    markdown = require("markdown")
    converter = markdown.Markdown(
        extensions=["tables", "fenced_code", "sane_lists"],
        output_format="html5",
    )
    html = converter.convert(md_text)
    # 微信不支持的标签直接去掉
    html = re.sub(r"<style[\s\S]*?</style>", "", html, flags=re.I)
    html = re.sub(r"<script[\s\S]*?</script>", "", html, flags=re.I)
    html = re.sub(r"<input[\s\S]*?>", "", html, flags=re.I)
    html = re.sub(r"</?(html|head|body|meta|link|iframe|form|button)\b[^>]*>", "", html, flags=re.I)
    return html.strip()


IMG_TAG_RE = re.compile(r"<img\b[^>]*>", re.I)
IMG_SRC_RE = re.compile(r"""\bsrc\s*=\s*["']([^"']+)["']""", re.I)


def replace_images(html: str, base_dir: Path, client: WxClient | None) -> tuple[str, list[Path]]:
    """把正文里的本地图片上传到微信 CDN；dry-run 时只统计。"""
    local_images: list[Path] = []

    def repl(m: re.Match) -> str:
        tag = m.group(0)
        src_m = IMG_SRC_RE.search(tag)
        if not src_m:
            return ""
        src = src_m.group(1).strip()
        if src.lower().startswith(("http://", "https://", "data:")):
            return tag

        rel = unquote(src)
        candidate = (base_dir / rel).resolve()
        if not candidate.is_file():
            warn(f"图片不存在，已从正文移除：{src}")
            return ""

        local_images.append(candidate)
        if client is None:
            return tag
        try:
            url = client.upload_body_image(candidate)
        except WxError as e:
            warn(f"图片上传失败，已移除：{candidate.name}（{e.code} {e.msg}）")
            return ""
        return IMG_SRC_RE.sub(f'src="{url}"', tag, count=1)

    return IMG_TAG_RE.sub(repl, html), local_images


def detect_repo_url() -> str:
    """从 git remote origin 推断仓库主页地址；推断不出返回空串。"""
    try:
        out = subprocess.run(
            ["git", "-C", str(REPO_ROOT), "remote", "get-url", "origin"],
            capture_output=True, text=True, timeout=15,
        ).stdout.strip()
    except Exception:
        return ""
    m = re.search(r"github\.com[:/]([^/\s]+)/([^/\s]+?)(?:\.git)?$", out)
    if not m:
        return ""
    return f"https://github.com/{m.group(1)}/{m.group(2)}"


def normalize_repo_url(value: str) -> str:
    repo = value.strip().rstrip("/")
    if repo.endswith(".git"):
        repo = repo[:-4]
    if not repo:
        return ""
    if not repo.startswith(("http://", "https://")):
        repo = "https://github.com/" + repo.lstrip("/")
    return repo


def build_footer(repo_url: str) -> str:
    """文末固定的仓库信息：GitHub 地址 + githubfast.com 国内加速克隆。"""
    repo = normalize_repo_url(repo_url)
    if not repo:
        return ""
    path = re.sub(r"^https?://github\.com/", "", repo)
    fast = f"{GITHUB_FAST_HOST}/{path}"
    p_style = "margin:0 0 .8em;font-size:15px;line-height:1.8;color:#3f3f3f;"
    note_style = "margin:1em 0 0;font-size:13px;line-height:1.7;color:#8a94a3;"
    return (
        f'<hr style="{INLINE_STYLES["hr"]}"/>'
        f'<p style="{p_style}"><strong style="font-weight:700;">'
        f"本文用到的模型清单、工作流和实测原图都在这个仓库：</strong></p>"
        f'<p style="{p_style}">GitHub：<code style="{INLINE_CODE_STYLE}">{repo}</code></p>'
        f'<p style="{p_style}">国内加速：<code style="{INLINE_CODE_STYLE}">{fast}</code></p>'
        f'<pre style="{INLINE_STYLES["pre"]}"><code style="{PRE_CODE_STYLE}">'
        f"git clone {fast}.git</code></pre>"
        f'<p style="{note_style}">'
        f"githubfast.com 只提供 clone 加速，不能在浏览器里查看仓库页面；"
        f"想看代码和 README 请走 github.com，clone 完要推自己的改动时把 remote 换回 github.com。</p>"
    )


def build_article(args: argparse.Namespace) -> dict[str, Any]:
    md_path = Path(args.article).expanduser().resolve()
    if not md_path.is_file():
        raise SystemExit(f"找不到文章文件：{md_path}")

    raw = md_path.read_text("utf-8-sig")
    raw = strip_front_matter(raw)

    title = re.sub(r"\s+", " ", (args.title or extract_h1(raw) or md_path.stem)).strip()
    if len(title) > MAX_TITLE_CHARS:
        warn(f"标题 {len(title)} 字，超过微信 {MAX_TITLE_CHARS} 字上限，已截断")
        title = truncate_text(title, MAX_TITLE_CHARS)

    digest = re.sub(r"\s+", " ", (args.digest or plain_text(raw))).strip()
    digest = truncate_text(digest, MAX_DIGEST_CHARS)

    html = md_to_html(raw)
    # 去掉第一个 h1（标题单独传）
    html = re.sub(r"<h1\b[^>]*>[\s\S]*?</h1>", "", html, count=1, flags=re.I)
    html = fix_loose_markup(html)
    html = apply_inline_styles(html)
    html = apply_class_styles(html)
    html = _tighten_box_paragraphs(html)

    return {
        "md_path": md_path,
        "base_dir": md_path.parent,
        "title": title,
        "digest": digest,
        "html": html,
    }


# --------------------------------------------------------------------------- 主流程

def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="把 Markdown 文章发布到微信公众号草稿箱（官方 API，凭据来自 config 或用户输入）。",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "凭据优先级：--appid/--secret > 环境变量 WX_MP_APPID/WX_MP_SECRET\n"
            "           > config/wechat_mp.yaml > 本地缓存 > 交互输入\n"
            "配置模板：config/wechat_mp.example.yaml\n"
        ),
    )
    parser.add_argument("article", nargs="?", default="", help="Markdown 文章路径")
    parser.add_argument("--title", default="", help="标题（默认取第一个 # 标题）")
    parser.add_argument("--author", default="", help="作者（默认取配置，或留空）")
    parser.add_argument("--digest", default="", help="摘要（默认取正文前 120 字）")
    parser.add_argument("--cover", default="", help="封面图路径（默认取配置/正文第一张图，自动裁成 900x383）")
    parser.add_argument("--source-url", default="", help="「阅读原文」链接（≤1KB）")
    parser.add_argument("--github", default="", help="文末仓库地址（默认取配置或用 git remote origin 推断）")
    parser.add_argument("--no-footer", action="store_true", help="不在文末附加仓库地址 / githubfast 克隆信息")
    parser.add_argument("--appid", default="", help="公众号 AppID（与 --secret 一起用）")
    parser.add_argument("--secret", default="", help="公众号 AppSecret（与 --appid 一起用）")
    parser.add_argument("--account", default="", help="使用哪个账号（config 或本地缓存里的名称）")
    parser.add_argument("--config", default="", help="配置文件路径（默认 config/wechat_mp.yaml）")
    parser.add_argument("--list-accounts", action="store_true", help="列出配置里/缓存里的账号后退出")
    parser.add_argument("--save-credentials", action="store_true", help="把本次输入/传入的凭据保存到 .cache（gitignored）")
    parser.add_argument("--dry-run", action="store_true", help="只做 Markdown→HTML 和图片检查，不调用微信接口")
    parser.add_argument("--publish", action="store_true", help="创建草稿后立即群发（freepublish，不可撤销）")
    return parser.parse_args(argv)


def resolve_media_path(value: str) -> Path | None:
    if not value:
        return None
    p = Path(value).expanduser()
    if p.is_absolute():
        return p.resolve()
    for base in (Path.cwd(), REPO_ROOT):
        cand = (base / p).resolve()
        if cand.is_file():
            return cand
    return (Path.cwd() / p).resolve()


def main(argv: list[str] | None = None) -> int:
    setup_console()
    args = parse_args(argv)

    cfg_path = resolve_config_path(args)
    cfg = load_config(cfg_path) if cfg_path and cfg_path.is_file() else None

    if args.list_accounts:
        print_accounts(cfg_path, cfg, load_saved_credentials())
        return 0

    if not args.article:
        raise SystemExit("用法：publish.py <Markdown 文章路径> [选项]（--list-accounts 可查看账号）")

    article = build_article(args)
    log(f"文章：{article['md_path']}")
    log(f"标题：{article['title']}（{len(article['title'])} 字）")
    log(f"摘要：{article['digest']}")

    client: WxClient | None = None
    account_cfg: dict[str, Any] = {}
    header_cfg: dict[str, Any] = cfg or {}
    if not args.dry_run:
        appid, secret, account, account_cfg = resolve_credentials(args, cfg)
        source = f"（{cfg_path}）" if account_cfg and cfg_path else ""
        log(f"公众号：{appid}（账号：{account}）{source}")
        client = WxClient(appid, secret)
        client.token()
        log("access_token 获取成功")
    elif cfg_path:
        log(f"配置文件：{cfg_path}")

    html, local_images = replace_images(article["html"], article["base_dir"], client)
    if client is None:
        log(f"正文图片：{len(local_images)} 张（dry-run 未上传）")
    else:
        log(f"正文图片：{len(local_images)} 张已上传/复用")

    content = f'<section style="font-size:16px;line-height:1.8;color:#3f3f3f;">{html}'

    footer_enabled = not args.no_footer
    if footer_enabled and account_cfg.get("article_footer") is not None:
        footer_enabled = as_bool(account_cfg.get("article_footer"))
    repo_url = (as_text(args.github) or as_text(account_cfg.get("github"))
                or as_text(header_cfg.get("github")) or detect_repo_url())
    if footer_enabled and repo_url:
        if normalize_repo_url(repo_url) in html:
            log("正文里已经有仓库地址，文末不再重复附加")
        else:
            content += build_footer(repo_url)
            log(f"文末仓库：{normalize_repo_url(repo_url)}（含 githubfast 克隆命令）")
    elif footer_enabled:
        warn("没有可用的仓库地址（可用 --github 指定），文末未附加克隆信息")
    content += "</section>"

    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    preview = PREVIEW_DIR / f"{article['md_path'].stem}.wx-preview.html"
    preview.write_text(content, "utf-8")

    text_len = len(visible_text(content))
    byte_len = len(content.encode("utf-8"))
    log(f"预览：{preview}")
    log(f"正文：可见文字 {text_len} 字 / HTML {byte_len} 字节（上限 2 万字、1MB）")

    if text_len > MAX_CONTENT_CHARS:
        warn(f"可见正文 {text_len} 字，超过微信 {MAX_CONTENT_CHARS} 字限制，创建草稿可能失败")
    if byte_len > MAX_CONTENT_BYTES:
        warn(f"HTML {byte_len} 字节，超过微信 1MB 限制，创建草稿可能失败")

    if args.dry_run:
        log("dry-run 完成：未创建草稿。")
        return 0

    assert client is not None

    cover_value = as_text(args.cover) or as_text(account_cfg.get("cover"))
    cover_path = resolve_media_path(cover_value) if cover_value else (
        local_images[0] if local_images else None
    )
    if cover_path is None or not cover_path.is_file():
        raise SystemExit("没有可用封面：请在 config 里配 cover、用 --cover 指定，或在正文里放至少一张图片")

    log(f"封面：{cover_path}")
    thumb_media_id = client.upload_cover(cover_path)
    log(f"封面上传成功：media_id={thumb_media_id}")

    article_payload: dict[str, Any] = {
        "article_type": "news",
        "title": article["title"],
        "content": content,
        "digest": article["digest"],
        "thumb_media_id": thumb_media_id,
        "need_open_comment": 0,
        "only_fans_can_comment": 0,
    }

    author = re.sub(r"\s+", " ", as_text(args.author) or as_text(account_cfg.get("author"))).strip()
    if author:
        if len(author) > MAX_AUTHOR_CHARS:
            warn(f"作者 {len(author)} 字，超过 {MAX_AUTHOR_CHARS} 字上限，已截断")
            author = truncate_text(author, MAX_AUTHOR_CHARS)
        article_payload["author"] = author

    source_url = as_text(args.source_url) or as_text(account_cfg.get("source_url"))
    if source_url:
        article_payload["content_source_url"] = truncate_text(source_url, 1000)

    try:
        media_id = client.add_draft(article_payload)
    except WxError as e:
        if e.code in (40007, 48001):
            raise SystemExit(
                f"{e}\n\n该公众号可能不支持草稿箱/发布接口（未认证订阅号常见）。\n"
                "可选方案：① 公众号后台申请认证；② 改用浏览器自动化半自动发布。"
            )
        raise

    log(f"草稿创建成功：media_id={media_id}")
    log("下一步：登录 https://mp.weixin.qq.com/ → 内容管理 → 草稿箱，检查排版后群发。")

    auto_publish = bool(args.publish) or as_bool(account_cfg.get("auto_publish"))
    if auto_publish:
        log("正在提交群发（freepublish/submit）...")
        status = client.publish_draft(media_id)
        code = status.get("publish_status")
        log(f"群发结果：publish_id={status.get('publish_id')} status={code}")
        if code not in (0, "0"):
            warn("群发未确认成功，请到公众号后台「发表记录」核对状态")

    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except WxError as e:
        print(f"\n{e}", file=sys.stderr)
        raise SystemExit(1)
    except KeyboardInterrupt:
        print("\n已取消", file=sys.stderr)
        raise SystemExit(130)