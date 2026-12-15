# 实测文章索引

[← 返回 README](../README.md) ｜ [图片画廊](../gallery/README.md) ｜ [视频作品](../video/README.md) ｜ [AI 音乐](../audio/README.md)

`articles/` 里共 **48 篇** 实测与思考文章，按 `2026/<月>/<主题>/` 归档。每篇文章的配图、音频、视频放在同目录的 `images/`、`media/` 下，正文用相对路径引用，克隆仓库后可完全离线阅读。

下面按主题归类，同一分类内按时间排序；点分类名可跳转。

| 分类 | 篇数 |
| --- | ---: |
| [图像生成与编辑](#image) | 15 |
| [视频生成与修复](#video) | 4 |
| [3D 生成](#3d) | 2 |
| [音乐生成](#music) | 5 |
| [本地大模型](#llm) | 7 |
| [Agent 与自动化](#agent) | 7 |
| [行业观察](#essay) | 8 |
| **合计** | **48** |

## 时间分布

| 时间 | 篇数 |
| --- | ---: |
| 2026-07 | 16 |
| 2026-08 | 9 |
| 2026-09 | 4 |
| 2026-10 | 11 |
| 2026-11 | 4 |
| 2026-12 | 4 |

<a id="image"></a>
## 图像生成与编辑

| 文章 | 日期 | 内容 |
| --- | --- | --- |
| [Boogu 模型实战](2026/7/Boogu/Boogu模型实战.md) | 2026-07 | 10B 开源 Boogu-Image-0.1，抽卡式出图 |
| [FireRed 修图实战](2026/7/FireRed/FireRed修图实战.md) | 2026-07 | FireRed 修图，与 Qwen Image Edit 对比 |
| [Mage-Flow 绘画模型实测](2026/7/Mage-Flow/Mage-Flow绘画模型实测.md) | 2026-07 | Turbo 版 4 步出图，速度与画质兼顾 |
| [Qwen-Image-2.1 实测](2026/9/Qwen-Image-2.1/Qwen-Image-2.1实测.md) | 2026-09 | 文生图 + 编辑合一：编辑惊艳，绘图偏弱 |
| [Qwen-Image-2.1-Turbo 实测](2026/10/Qwen-Image-2.1-Turbo/Qwen-Image-2.1-Turbo实测.md) | 2026-10 | 8 步蒸馏、原生 2K，12 个用例全部通过 |
| [Qwen-Image-2.1-Turbo 中文渲染实测](2026/10/Qwen-Image-2.1-Turbo/Qwen-Image-2.1-Turbo中文渲染实测.md) | 2026-10 | 书法招牌、信息图、英文海报的文字专项 |
| [Qwen-Image-2.1-Turbo 性能实测](2026/10/Qwen-Image-2.1-Turbo/Qwen-Image-2.1-Turbo性能实测.md) | 2026-10 | 时延随像素线性、显存 16GB 稳定 |
| [本地文生图怎么选](2026/10/Qwen-Image-2.1-Turbo/本地文生图怎么选.md) | 2026-10 | 24G 显存 5 个 Turbo 模型横评与决策表 |
| [FLUX.3 Klein 实测](2026/10/FLUX.3-Klein/FLUX.3-Klein实测.md) | 2026-10 | 5.4GB 模型：4 秒出图、4K 5 分钟、编辑不换脸 |
| [MOSS-Image 本地实测](2026/10/MOSS-Image/MOSS-Image本地实测.md) | 2026-10 | 中英双语文字渲染与自动排版，15 例实测 |
| [Z-Image-i2L 图片转 LoRA](2026/10/Z-Image-i2L/Z-Image-i2L图片转LoRA.md) | 2026-10 | 几张参考图直接变风格 LoRA，免训练 |
| [MiniMax H3 Image 实测](2026/11/MiniMax-H3-Image/MiniMax-H3-Image实测.md) | 2026-11 | H3 转静态图，1600 万像素 14 例实测 |
| [Z-Image 中文重测](2026/11/Z-Image-Turbo/Z-Image中文重测.md) | 2026-11 | 62 例复测官方权重，大字中文真的能用了 |
| [SenseNova U1.6 实测](2026/12/SenseNova-U1.6/SenseNova-U1.6实测.md) | 2026-12 | 理解 + 生成同主干，41 例含 5 参考图改图 |
| [Unlimited-SVG 实测](2026/12/Unlimited-SVG/Unlimited-SVG实测.md) | 2026-12 | 3.34B 图转 SVG，图标/Logo 近 1:1 还原 |

<a id="video"></a>
## 视频生成与修复

| 文章 | 日期 | 内容 |
| --- | --- | --- |
| [MiniMax H3 本地实测](2026/7/MiniMax-H3/MiniMax-H3本地实测.md) | 2026-07 | 24G 显存跑视频模型，效果强过此前开源模型 |
| [Wan-Animate-2 实测](2026/7/Wan-Animate/Wan-Animate-2实测.md) | 2026-07 | 静态照片变角色动画，全身动作与换脸 |
| [LTX-2.5 实测](2026/8/LTX-2.5/LTX-2.5实测.md) | 2026-08 | “快刀手”视频模型，速度快、理解力待练 |
| [SeedVR2 视频修复实测](2026/8/SeedVR2/SeedVR2视频修复实测.md) | 2026-08 | 低清修复有效，视频放大的显存坑 |

<a id="3d"></a>
## 3D 生成

| 文章 | 日期 | 内容 |
| --- | --- | --- |
| [Pixal3D 实测](2026/9/Pixal3D/Pixal3D实测.md) | 2026-09 | 单图生成带 PBR 贴图的 mesh，ComfyUI 原生 |
| [ComfyUI 跑通 Idol](2026/10/Idol/ComfyUI跑通Idol.md) | 2026-10 | 单图生成 3D 高斯泼溅，全管线 40.4 秒 |

<a id="music"></a>
## 音乐生成

| 文章 | 日期 | 内容 |
| --- | --- | --- |
| [ACE-Step 开源音乐实测](2026/7/ACE-Step/ACE-Step开源音乐实测.md) | 2026-07 | 42 秒出一首 60 秒的完整歌曲 |
| [MiniMax Music 3 实测](2026/8/MiniMax-Music-3/MiniMax-Music-3实测.md) | 2026-08 | 长结构更稳，人声与编曲质感提升 |
| [YuE2 音乐生成实测](2026/9/YuE2/YuE2音乐生成实测.md) | 2026-09 | 可编辑 ABC 乐谱，支持 Agentic 迭代 |
| [ACE Music V1 Flash 实测](2026/12/ACE-Music-V1-Flash/ACE-Music-V1-Flash实测.md) | 2026-12 | 24G 卡 2 分钟曲 186 秒出，中文提示词会被改写 |
| [ComfyUI 跑 ACE Music Flash](2026/12/ACE-Music-V1-Flash-ComfyUI/ACE-Music-V1-Flash-ComfyUI实测.md) | 2026-12 | ComfyUI 0.49 原生支持，2 分钟曲 33 秒出 |

<a id="llm"></a>
## 本地大模型

| 文章 | 日期 | 内容 |
| --- | --- | --- |
| [K3 开源模型](2026/7/K3/K3开源模型.md) | 2026-07 | 2.8 万亿参数的开源权重来了 |
| [24G 显存跑 Qwen3.8-27B](2026/8/Qwen3.8-27B/24G显存跑Qwen3.8-27B.md) | 2026-08 | Q4_K_M + MTP，60~70 t/s，148K 上下文 |
| [双卡 RX 7900 XTX 跑 llama.cpp](2026/8/RX7900XTX双卡/双卡RX7900XTX跑llama.cpp.md) | 2026-08 | 48G 显存双卡组 llama.cpp 的踩坑记录 |
| [Muse-Glimmer-30B 实测](2026/8/Muse-Glimmer-30B/Muse-Glimmer-30B实测.md) | 2026-08 | Meta 开源的 30B，llama.cpp 速度还略快 |
| [Laya 快速决策模型实测](2026/9/Laya/Laya快速决策模型实测.md) | 2026-09 | 非自回归“System 1”，30ms 一次判断 |
| [MiMo-V2.6-9B 微调实测](2026/10/MiMo-V2.6-9B/MiMo-V2.6-9B微调实测.md) | 2026-10 | 数据↔微调闭环，loss 3.49 → 0.0006 |
| [Strata 跑千亿模型实测](2026/10/Strata/Strata跑千亿模型实测.md) | 2026-10 | GPU + 内存 + CPU 跑 125B，90+ t/s |

<a id="agent"></a>
## Agent 与自动化

| 文章 | 日期 | 内容 |
| --- | --- | --- |
| [AI 资讯全自动流水线](2026/7/AI资讯自动化/AI资讯全自动流水线.md) | 2026-07 | 脚本化采集、改写、排版、发布一条龙 |
| [从 Prompt 到 Graph 的自动化工作流](2026/7/Graph自动化工作流/从Prompt到Graph的自动化工作流.md) | 2026-07 | Prompt → Agent → Graph 的演进与效率反思 |
| [24G 显存的创作 Agent](2026/7/批量绘图Agent/24G显存的创作Agent.md) | 2026-07 | llama.cpp 与 ComfyUI 共存的显存调度 |
| [Krea2 身份保持生图](2026/7/Krea2身份保持/Krea2身份保持生图.md) | 2026-07 | 24G 同跑 LLM 与身份保持出图的定制 agent |
| [Codex 本地编程实测](2026/8/Codex本地编程/Codex本地编程实测.md) | 2026-08 | Codex + llama.cpp 全离线编程，55 t/s |
| [多机多卡并行编程实战](2026/8/Codex多机多卡/多机多卡并行编程实战.md) | 2026-08 | 2 机 3 卡开 3 个 codex 并行写代码 |
| [30 分钟接入新文生图模型](2026/10/Qwen-Image-2.1-Turbo/30分钟接入新文生图模型.md) | 2026-10 | 改 2 个文件把新模型接进自己的平台 |

<a id="essay"></a>
## 行业观察

| 文章 | 日期 | 内容 |
| --- | --- | --- |
| [人类大脑 1.4 公斤 20 瓦，AI 耗电相当于一个家庭 100 年](2026/7/AI意识与职业/人类大脑1.4公斤20瓦_AI耗电相当于一个家庭100年.md) | 2026-07 | 生物智能与 AI 的能耗差距 |
| [碳基的「够用」与硅基的「无限」](2026/7/AI意识与职业/碳基的够用与硅基的无限.md) | 2026-07 | AI 取代的是“做事”，不是“做人” |
| [AI 替代风险 TOP10 职业](2026/7/AI意识与职业/AI替代风险TOP10职业.md) | 2026-07 | 替代率背后是职业升级还是消亡 |
| [减速还是垄断](2026/7/减速还是垄断/减速还是垄断.md) | 2026-07 | 《Pacing the Frontier》公开信解读 |
| [算力民主化](2026/7/算力民主化/算力民主化.md) | 2026-07 | 27B 模型装进手机，本地自由 |
| [本地 AI 工厂 VS 网络 API](2026/8/本地AI工厂/本地AI工厂VS网络API.md) | 2026-08 | 58 天 24 亿 token 的账本与本地工厂 |
| [AI 时代敢扛风险才值钱](2026/11/AI与风险/AI时代敢扛风险才值钱.md) | 2026-11 | 岗位风险与资产风险，本地 AI 是底牌 |
| [大模型没有护城河](2026/11/大模型护城河/大模型没有护城河.md) | 2026-11 | 能力同质、切换零成本，价格战是宿命 |

---

合计 **48 篇**。图像、视频、音乐作品分别见 [图片画廊](../gallery/README.md)、[视频作品](../video/README.md)、[AI 音乐](../audio/README.md)。