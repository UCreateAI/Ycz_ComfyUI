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

## 约定

- 文章图片使用相对路径 `images/xxx.webp`，不要改成外链
- 作品目录（`img/`、`video/`、`audio/`）里是成品与工作流，除非明确要求不要改动
- 不要提交 `.cache/`、`__pycache__/`、`config/wechat_mp.yaml` 等本机文件