---
name: wechat-article-publish
description: 把一份实测素材整理成「示例为主」的公众号文章（Markdown 发布源 + HTML 展示版）并送进草稿箱：文章结构规范、900×383 封面生成、dry-run 与 375px 手机预览校验、草稿查重/删除/回读验证、常见报错处理。底层发布调用 skills/wechat-mp-publish/publish.py。
metadata:
  category: publish
  complexity: multi-step
---

# 实测文章 → 公众号草稿

从「一堆出图结果 + 一堆操作日志」到「草稿箱里一篇能直接群发的文章」的固定流程。
发布本身由 `skills/wechat-mp-publish/publish.py` 完成，这个技能管的是**文章怎么组织、怎么校验、怎么避免返工**。

## 目录

- `references/article-style.md` —— 文章结构模板与精简原则（先读这个再动手改文章）
- `scripts/make_cover.py` —— 生成 900×383 头图（底图 + 渐变 + 标题/副标题/标签）
- `scripts/draft_admin.py` —— 草稿箱 list / get / delete，用于查重与回读验证
- `../wechat-mp-publish/publish.py` —— 真正的发布器（md → 微信 HTML → 图片上传 → draft/add）

## 前置条件

1. `config/wechat_mp.yaml` 已填 AppID / AppSecret（模板见 `config/wechat_mp.example.yaml`）
2. 本机公网 IP 已在公众号后台「设置与开发 → 基本配置 → IP 白名单」里，否则报 `40164`
3. 依赖：`pip install requests pillow markdown pyyaml`

## 流程

### 1. 确认两个源文件一致

一篇文章通常成对出现：

```
articles/<年>/<月>/<主题>/
├── <主题>实测.md     ← 发布源，publish.py 只认这个
├── <主题>实测.html   ← 展示版，给人看的
└── images/*.webp
```

改内容时**两边都要改**（HTML 用同一套 `<style>`，只换 `<body>` 里的正文）。图片一律相对路径 `images/xxx.webp`，两边共用同一批图。

### 2. 按模板精简文章

先读 `references/article-style.md`。默认取向是**示例为主**：规格压成 4 行、每个实验一小节「一张图 + 一句结论」，过程/踩坑/推导全部砍掉，参考只留 GitHub。

关键约束：

- 标题 ≤ 64 字（实测口径；文档写 32 是旧的），摘要 ≤ 120 字
- 图片两张并排用 `<div class="img-grid">` 包两个 `<div class="img-show">`，图注用 `<span class="cap">`
- 提示/警示用 `<div class="warn-box">`、`<div class="section-note">`、`<div class="intro-box">`，这几个 class 会被发布器补内联样式
- 想复现的读者要在**开头**给 clone 命令（GitHub + githubfast），正文出现仓库地址后发布器不再追加文末块

### 3. 生成封面（900×383）

```powershell
python skills/wechat-article-publish/scripts/make_cover.py `
  --bg "articles/2026/12/Comfyui_Ideogram_4_6/images/t2i_grid.webp" `
  --tag "COMFYUI · 本地实测" `
  --title "Ideogram 4.6 实测" `
  --subtitle "4090D 上跑 640 张提示词" `
  --highlight "大标题零错字 · 正文两行就崩" `
  --out "skills/wechat-mp-publish/.cache/covers/ideogram46-wx-cover.jpg"
```

底图选**能一眼看出主题**的那张（抽样网格、主效果图）；人像竖图裁 2.35:1 会切掉脸，别用。封面文件放 `.cache/covers/`（已 gitignore），不要塞进 `articles/*/images/`。

### 4. dry-run 过一遍

```powershell
python skills/wechat-mp-publish/publish.py "articles/.../xxx实测.md" --dry-run `
  --title "..." --digest "..."
```

看四件事：图片张数对不对、可见字数、HTML 字节数、标题字数。**摘要一定显式传 `--digest`**——默认取正文前 120 字，而精简后的正文第一段常常是列表或表格，取出来没法用。

### 5. 手机宽度预览

把预览复制到文章目录（图片用相对路径才能加载），浏览器开 375px 宽看一眼，看完删掉：

```powershell
copy "skills\wechat-mp-publish\.cache\preview\xxx实测.wx-preview.html" `
     "articles\...\xxx实测-preview.html"
```

重点看：表格首列有没有被压成竖排单字（有就把两列表格改成列表）、长命令有没有溢出、图注是否还居中。

### 6. 建草稿（重复发布要先删）

```powershell
# 首次
python skills/wechat-mp-publish/publish.py "articles/.../xxx实测.md" `
  --account 优创造智能 --title "..." --digest "..." --cover "skills/wechat-mp-publish/.cache/covers/xxx.jpg"

# 迭代 / 改版：先查有没有同题草稿，再删了重建
python skills/wechat-article-publish/scripts/draft_admin.py list --match "Ideogram"
python skills/wechat-article-publish/scripts/draft_admin.py delete tFtiFMgM...
```

`draft/add` 每条都会新建一份，**不会覆盖**；不删旧的就是草稿箱里两篇一样的。

### 7. 回读验证

```powershell
python skills/wechat-article-publish/scripts/draft_admin.py get tFtiFMgM... `
  --expect "githubfast.com/UCreateAI/Ycz_ComfyUI.git"
```

确认标题字数、摘要字数、`<img>` 数量、图片是否全是 `mmbiz.qpic.cn`（= 已换成微信 CDN）、要留的关键文字在不在。**微信返回头写的是 `encoding=UTF-8` 而不是 `charset=UTF-8`，requests 会按 latin-1 解码成乱码**——`draft_admin.py` 已按 UTF-8 手动解码，自己写脚本时注意这一点。

## 命令速查

| 目的 | 命令 |
| --- | --- |
| 试运行 | `publish.py <md> --dry-run --title ... --digest ...` |
| 建草稿 | `publish.py <md> --account 优创造智能 --title ... --digest ... --cover ...` |
| 群发（不可撤销） | 同上加 `--publish` |
| 列草稿 | `draft_admin.py list [--count 20] [--match 关键词]` |
| 看/验草稿 | `draft_admin.py get <media_id> [--expect 文本] [--expect 文本]` |
| 删草稿 | `draft_admin.py delete <media_id>` |
| 出封面 | `make_cover.py --bg ... --title ... --out ...` |
| 不带文末仓库块 | `publish.py ... --no-footer` |

## 坑位

| 现象 | 原因 / 处理 |
| --- | --- |
| `40013 invalid appid` | 配置里还是占位符，换成真实 AppID |
| `40164 not in whitelist` | 本机公网 IP 没加白名单；宽带重拨换 IP 后会再来一次 |
| `45003` | 标题超长；实测上限 64 字，脚本按 64 截断 |
| 草稿里中文变乱码 | 请求体必须 `ensure_ascii=False` + UTF-8；回读时按 UTF-8 解码 |
| 图片显示不出来 | 正文图片必须先走 `media/uploadimg` 换成微信地址，外链会被过滤 |
| 正文 `**加粗**` 原样露出 | 原始 HTML 块里 Markdown 不解析；`publish.py` 已自动转 `<strong>` |
| `<100` 被吞掉 | 裸小于号被当标签，`publish.py` 自动转 `&lt;` |
| 表格首列挤成竖排 | 手机宽度下两列表格会被撑窄，改用列表 |
| 群发后草稿消失 | 正常：草稿被群发后会从草稿箱移除 |

## 安全

- 不要把 AppSecret 写进文章、命令历史或提交记录；凭据只放 `config/wechat_mp.yaml`（已 gitignore）
- 默认只建草稿，人工在后台检查后再群发；`--publish` 群发不可撤销