#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""公众号草稿箱小工具：列草稿、看草稿、删草稿。

发布仍由 skills/wechat-mp-publish/publish.py 负责，这里只做「查重 / 回读验证 / 清理」。

用法（仓库根目录执行）：

    python skills/wechat-article-publish/scripts/draft_admin.py list [--count 20] [--match 关键词]
    python skills/wechat-article-publish/scripts/draft_admin.py get <media_id> [--expect 文本 ...]
    python skills/wechat-article-publish/scripts/draft_admin.py delete <media_id>

注意：微信返回头是 `encoding=UTF-8`（不是标准的 charset=），requests 会按 latin-1 解码成乱码，
所以这里统一用 resp.content 手动按 UTF-8 解。
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from types import SimpleNamespace

SKILL_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = SKILL_DIR.parents[1]
PUBLISH_DIR = REPO_ROOT / "skills" / "wechat-mp-publish"
sys.path.insert(0, str(PUBLISH_DIR))

from publish import (  # noqa: E402
    WxClient,
    account_secret,
    load_config,
    pick_account,
    resolve_config_path,
    setup_console,
    visible_text,
)

API = "https://api.weixin.qq.com/cgi-bin"


def make_client(account: str) -> WxClient:
    fake_args = SimpleNamespace(config="", appid="", secret="", account=account)
    cfg_path = resolve_config_path(fake_args)
    if not cfg_path or not cfg_path.is_file():
        raise SystemExit("没找到 config/wechat_mp.yaml，先按 config/wechat_mp.example.yaml 填一份")
    cfg = load_config(cfg_path)
    picked = pick_account(cfg, account)
    if not picked:
        raise SystemExit(f"配置里没有账号「{account or cfg.get('default')}」")
    name, entry = picked
    print(f"账号：{name}（配置：{cfg_path.name}）")
    return WxClient(entry["appid"], account_secret(entry))


def post(client: WxClient, path: str, payload: dict) -> dict:
    resp = client._session.post(
        f"{API}/{path}?access_token={client.token()}",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json;charset=utf-8"},
        timeout=40,
    )
    data = json.loads(resp.content.decode("utf-8"))
    if data.get("errcode"):
        raise SystemExit(f"微信接口错误 {data['errcode']}: {data.get('errmsg')}（{path}）")
    return data


def gather(client: WxClient, match: str, count: int) -> list[tuple[str, str, str]]:
    """返回 [(标题, media_id, 时间戳)]，按更新时间新→旧。

    微信 batchget 的返回顺序并不按时间（看起来像按标题），所以这里翻完整个草稿箱再排序。
    """
    head = post(client, "draft/batchget", {"offset": 0, "count": 1, "no_content": 1})
    total = int(head.get("total_count") or 0)
    rows: list[tuple[str, str, str]] = []
    offset = 0
    while offset < total:
        data = post(client, "draft/batchget", {"offset": offset, "count": 20, "no_content": 1})
        items = data.get("item", [])
        if not items:
            break
        for item in items:
            stamp = str(item.get("update_time") or "")
            for art in item.get("content", {}).get("news_item", []):
                title = art.get("title", "")
                if match and match not in title:
                    continue
                rows.append((title, item.get("media_id", ""), stamp))
        offset += len(items)

    def ts(row: tuple[str, str, str]) -> int:
        try:
            return int(row[2])
        except (TypeError, ValueError):
            return 0

    rows.sort(key=ts, reverse=True)
    return rows[:count] if count else rows


def cmd_list(client: WxClient, args: argparse.Namespace) -> None:
    rows = gather(client, args.match, args.count)
    print(f"本次列出 {len(rows)} 条" + (f"（标题含「{args.match}」）" if args.match else ""))
    for title, media_id, stamp in rows:
        ts = time.strftime("%Y-%m-%d %H:%M", time.localtime(int(stamp))) if stamp else "-"
        print(f"- [{ts}] {title}  media_id={media_id}")


def cmd_get(client: WxClient, args: argparse.Namespace) -> None:
    data = post(client, "draft/get", {"media_id": args.media_id})
    art = data["news_item"][0]
    content = art["content"]
    print(f"标题：{art['title']}（{len(art['title'])} 字）")
    print(f"作者：{art.get('author', '')}　摘要：{art['digest']}（{len(art['digest'])} 字）")
    print(f"正文：可见 {len(visible_text(content))} 字 / HTML {len(content.encode('utf-8'))} 字节")
    print(f"图片：{content.count('<img')} 张，其中微信 CDN {content.count('mmbiz.qpic.cn')} 张")
    print(f"表格：{content.count('<table')} 个　封面 media_id：{art.get('thumb_media_id', '')[:12]}…")
    if args.expect:
        for text in args.expect:
            print(("[OK]   " if text in content else "[缺失] ") + text)


def cmd_delete(client: WxClient, args: argparse.Namespace) -> None:
    if not args.yes:
        answer = input(f"确认删除草稿 {args.media_id}？(y/N) ").strip().lower()
        if answer not in ("y", "yes"):
            raise SystemExit("已取消")
    post(client, "draft/delete", {"media_id": args.media_id})
    print(f"已删除：{args.media_id}")


def main() -> int:
    setup_console()
    parser = argparse.ArgumentParser(description="公众号草稿箱：list / get / delete")
    parser.add_argument("--account", default="", help="账号名，默认用配置里的 default")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="列出草稿")
    p_list.add_argument("--count", type=int, default=20)
    p_list.add_argument("--match", default="", help="只看标题包含该关键词的")

    p_get = sub.add_parser("get", help="回读一篇草稿")
    p_get.add_argument("media_id")
    p_get.add_argument("--expect", action="append", default=[], help="断言正文里包含该文本，可多次传")

    p_del = sub.add_parser("delete", help="删除草稿")
    p_del.add_argument("media_id")
    p_del.add_argument("--yes", action="store_true", help="不再确认")

    args = parser.parse_args()
    client = make_client(args.account)
    {"list": cmd_list, "get": cmd_get, "delete": cmd_delete}[args.cmd](client, args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())