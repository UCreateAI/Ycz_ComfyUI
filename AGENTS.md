# AGENTS.md

本仓库是「优创造」ComfyUI 作品与实测文章库：图片 / 视频 / 音频作品，以及 `articles/` 下的 Markdown 实测文章。

## 目录

- `articles/<年>/<月>/<主题>/`：实测文章（Markdown + `images/`），第一个 `# 标题` 即文章标题
- `img/`、`video/`、`audio/`、`gallery/`：AI 生成作品与分页画廊
- `skills/`：可移植的 Agent 技能（SKILL.md 规范）
- `config/`：本机配置；真实凭据文件已被 gitignore

## 可用技能

### wechat-mp-publish —— 发布到微信公众号草稿箱（官方 API）

完整说明：`skills/wechat-mp-publish/SKILL.md`

```bash
python skills/wechat-mp-publish/publish.py --list-accounts
python skills/wechat-mp-publish/publish.py "articles/2026/12/Unlimited-SVG/Unlimited-SVG实测.md" --dry-run
python skills/wechat-mp-publish/publish.py "articles/2026/12/Unlimited-SVG/Unlimited-SVG实测.md" --account 优创造智能
```

- 账号配置：复制 `config/wechat_mp.example.yaml` 为 `config/wechat_mp.yaml`，填写 AppID / AppSecret
- 凭据也可用 `WX_MP_APPID` / `WX_MP_SECRET` 环境变量或交互输入
- 默认只建草稿；`--publish` 或配置 `auto_publish: true` 才会群发（不可撤销）
- 发布前先 `--dry-run` 看预览

**安全**：不要提交真实凭据，不要打印 AppSecret，不要把它写进文章或命令历史。

### wechat-article-publish —— 实测文章整理 + 发布全流程

完整说明：`skills/wechat-article-publish/SKILL.md`（结构模板见 `references/article-style.md`）

```powershell
# 1) 出 900×383 封面
python skills/wechat-article-publish/scripts/make_cover.py --bg "articles/.../images/grid.webp" `
  --title "xxx 实测" --subtitle "..." --highlight "..." --out "skills/wechat-mp-publish/.cache/covers/xxx.jpg"
# 2) 查/删/验草稿
python skills/wechat-article-publish/scripts/draft_admin.py list --count 10
python skills/wechat-article-publish/scripts/draft_admin.py get <media_id> --expect "githubfast.com/..."
python skills/wechat-article-publish/scripts/draft_admin.py delete <media_id>
```

- 文章默认按「示例为主」：规格 4 行、每个实验一张图 + 一句结论、过程/踩坑全部删掉、参考只留 GitHub
- md 与同名 html 必须同步改；md 是发布源，html 是展示版
- 文末仓库地址（GitHub + githubfast 克隆）由 `publish.py` 自动加；正文里已写过就不再重复
- 图标 / 封面等本机产物放 `skills/*/.cache/`（已 gitignore）

## 约定

- 文章图片使用相对路径 `images/xxx.webp`，不要改成外链
- 作品目录（`img/`、`video/`、`audio/`）里是成品与工作流，除非明确要求不要改动
- 不要提交 `.cache/`、`__pycache__/`、`config/wechat_mp.yaml` 等本机文件