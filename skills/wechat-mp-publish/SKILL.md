---
name: wechat-mp-publish
description: 把 articles/ 里的 Markdown 实测文章通过微信公众号官方 API 发布到草稿箱（自动转内联样式 HTML、webp 转 JPG 上传、封面裁 900x383）。账号配置在 config/wechat_mp.yaml，凭据不写死在代码里。
metadata:
  category: publish
  complexity: multi-step
---

# 微信公众号发布（官方 API）

把 `articles/` 下的 Markdown 文章发布到公众号草稿箱：

```
Markdown → 微信兼容 HTML（全内联样式）→ webp/图片转 JPG 上传微信 CDN
         → 文末附 GitHub 地址 / githubfast 克隆命令
         → 封面裁 900×383 上传永久素材 → draft/add 建草稿 → 可选 freepublish 群发
```

脚本：`skills/wechat-mp-publish/publish.py`
配置：`config/wechat_mp.yaml`（模板 `config/wechat_mp.example.yaml`）

## 前置条件

1. 公众号后台 → 设置与开发 → 基本配置，拿 **AppID** 与 **AppSecret**（接口 Access Key）。
2. 同一页面把**本机公网 IP 加入 IP 白名单**，否则报 `40164`。
3. 账号要有草稿/发布接口权限（个人未认证订阅号通常没有，会报 `48001`）。
4. 本机 Python 3.9+，依赖：`pip install requests pillow markdown pyyaml`。

## 配置（推荐）

```bash
cp config/wechat_mp.example.yaml config/wechat_mp.yaml   # 然后填 appid / appsecret
```

`config/wechat_mp.yaml` 支持多账号，`default` 指定默认账号；每账号可配 `author`、`cover`、`source_url`、`auto_publish`。该文件已被 `.gitignore` 排除。

凭据优先级（高 → 低）：`--appid/--secret` > 环境变量 `WX_MP_APPID`/`WX_MP_SECRET` > `config/wechat_mp.yaml` > `.cache` 本地缓存（`--save-credentials`）> 交互输入（AppSecret 用 getpass 不回显）。

**安全约定**：任何情况下都不要把 AppSecret 写进文章、README、命令历史或提交记录。

## 用法

在仓库根目录执行：

```powershell
# 查看已配置的账号（secret 会打码）
python skills/wechat-mp-publish/publish.py --list-accounts

# 1) 试运行：只做转换和图片检查，生成预览，不调微信接口
python skills/wechat-mp-publish/publish.py `
  "articles/2026/12/Unlimited-SVG/Unlimited-SVG实测.md" --dry-run

# 2) 用配置里的账号建草稿
python skills/wechat-mp-publish/publish.py `
  "articles/2026/12/Unlimited-SVG/Unlimited-SVG实测.md" --account 优创造智能

# 3) 临时指定凭据 + 封面 + 作者，并直接群发（不可撤销）
python skills/wechat-mp-publish/publish.py `
  "articles/2026/12/Unlimited-SVG/Unlimited-SVG实测.md" `
  --appid wx... --secret ... `
  --cover "articles/2026/12/Unlimited-SVG/images/grid_all.webp" `
  --author "优创造智能" --publish
```

## 参数

| 参数 | 说明 |
| --- | --- |
| `article` | Markdown 路径（必填，`--list-accounts` 除外） |
| `--title` | 标题，默认取第一个 `# 标题`，超 32 字截断 |
| `--author` | 作者，默认取配置，≤16 字 |
| `--digest` | 摘要，默认取正文前 120 字 |
| `--cover` | 封面，默认取配置或正文第一张图，统一裁 900×383 |
| `--source-url` | 「阅读原文」链接（≤1KB） |
| `--github` | 文末仓库地址，默认用 `git remote origin` 推断 |
| `--no-footer` | 不附加「GitHub 地址 + githubfast 克隆命令」 |
| `--account` | 选择 config / 缓存里的账号 |
| `--config` | 指定配置文件（默认 `config/wechat_mp.yaml`，也可用 `WX_MP_CONFIG`） |
| `--appid` / `--secret` | 临时凭据覆盖 |
| `--save-credentials` | 把本次凭据存入 `.cache/credentials.json`（gitignored） |
| `--list-accounts` | 列出账号后退出 |
| `--dry-run` | 不调接口，只生成 `.cache/preview/<文章名>.wx-preview.html` |
| `--publish` | 建草稿后立即群发 |

## 脚本做了什么

- **Markdown → HTML**：`tables` / `fenced_code` / `sane_lists`，删掉 `h1`（标题单独传）与 `<style>/<script>/<form>` 等微信不支持标签。
- **内联样式**：所有标签写入内联 `style`（绿色标题条、表格边框、代码块底色），因为微信编辑器会丢弃 `<style>`，这是 `45166` 的根因。
- **装饰 class**：正文里用 `<div class="intro-box|warn-box|section-note|img-show|img-grid">`、`<span class="cap">` 的写法会按 `CLASS_STYLES` 映射补内联样式（提示框底色、图注小字），换文章时在这里加一行即可。
- **代码块**：`pre` 用 `white-space:pre-wrap` + `word-break:break-word`，手机上长命令/目录树自动折行，不会被裁掉。
- **raw HTML 兜底**：Markdown 里的原始 HTML 块不会被解析，脚本会把遗留的 `**强调**` 转成 `<strong>`，并把 `<100`、`< 5` 这类裸小于号转成 `&lt;`（代码块内不动）。
- **图片**：正文相对路径图片转 JPG（微信不支持 WebP；`uploadimg` 限 1MB、宽度压到 1440），上传后替换 `src` 为微信 CDN 地址；缺图会移除并告警。
- **封面**：指定图或正文首图，中心裁切 900×383、质量 92，上传为永久素材作为必填 `thumb_media_id`。
- **草稿**：`draft/add`，标题 32 字、作者 16 字、摘要 120 字截断；正文按「可见文字 < 2 万字、HTML < 1MB」校验。
- **文末仓库**：每篇自动追加一段「GitHub 地址 + githubfast.com 国内加速 + `git clone` 命令」，地址取 `--github` > 账号配置 `github` > `git remote origin`；`--no-footer` 或配置 `article_footer: false` 可关掉。
- **群发**：`freepublish/submit` + `freepublish/get` 轮询状态。
- **token 缓存**：按 AppID 存 `.cache/token.json`，过期自动刷新。

## Markdown 约定

- 第一个 `# 标题` 作为公众号标题（正文里删掉，避免重复），可用 `--title` 覆盖。
- 图片用相对路径 `![](images/xxx.webp)`，按 md 所在目录解析；`<img src="images/xxx.webp">` 同样支持。
- 支持表格、代码块、引用；外链图片原样保留但微信可能过滤。
- 手机端预览：把生成的 `.cache/preview/<文章名>.wx-preview.html` 复制到 md 同目录（图片用相对路径才能加载），用浏览器开 375px 宽度看一遍，看完删掉。

## 常见错误码

| 码 | 含义 / 处理 |
| --- | --- |
| `40001` | AppSecret 错误或 token 失效 |
| `40125` / `40013` | AppSecret / AppID 不合法 |
| `40164` | 本机 IP 不在公众号 IP 白名单 |
| `48001` | 账号无草稿/发布接口权限（未认证订阅号常见） |
| `40007` | 封面 `thumb_media_id` 无效或不属于该账号 |
| `45166` | 正文含微信不支持的 HTML/CSS（脚本会自动清理） |
| `45003` / `45004` | 标题 / 摘要超长 |
| `45009` | 接口配额用尽 |

## 注意

- 默认**只建草稿**，人工到后台检查排版后群发；`--publish` 或配置 `auto_publish: true` 才会群发，不可撤销。
- 先 `--dry-run` 看预览，满意再正式发布，避免浪费接口配额。
- 官方文档写正文「2 万字符 / 1MB」，实测按 HTML 源码全量校验并不成立；脚本按**可见正文**校验，HTML 源码 10 万字级也能通过。
- 正文图片每张 < 1MB，单篇建议 ≤ 20 张；封面必须是本账号上传的永久素材。
- 群发前检查封面比例、第一段导语、表格在手机端的宽度。