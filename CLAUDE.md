# CLAUDE.md

本仓库的通用 Agent 约定见 [`AGENTS.md`](AGENTS.md)。

可用技能：
- **wechat-mp-publish**（把 `articles/` 的 Markdown 发到微信公众号草稿箱）：
  完整说明 [`skills/wechat-mp-publish/SKILL.md`](skills/wechat-mp-publish/SKILL.md)，
  脚本 `skills/wechat-mp-publish/publish.py`，账号配置 `config/wechat_mp.yaml`
  （模板 `config/wechat_mp.example.yaml`）。

凭据只从 config / 环境变量 / 交互输入获取，不要写入仓库或提交记录。