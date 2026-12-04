# AI 歌曲：我写词，AI 唱

这个目录里的歌，**主题、框架、情绪都是我自己定的**：写给谁、说什么、从哪一句开始、到哪一句收尾，全部由我决定。歌词也是我先写初稿，再交给 **DeepSeek 免费服务**打磨字句，最后由 **ACE-Step 1.5 / MiniMax Music 3 / YuE2** 编曲、演唱、混音。

一句话概括：我不会编曲，也唱不了，但我知道我想说什么；AI 补上了乐器和人声。

- 共 **23 首**（ACE-Step 1.5 二十首、YuE2 两首、MiniMax Music 3 一首），约 **83 MB**
- 格式：MP3（VBR V0），每首都内嵌了生成它的完整提示词，可还原，见 [内嵌工作流](#内嵌工作流)
- 语言：中文为主（ACE-Step 曲目全部 `language=zh`）
- 上级目录：[`../README.md`](../README.md)

## 分工

| 环节 | 谁来做 | 说明 |
| --- | --- | --- |
| 主题、立意 | 我 | 一首歌只讲一件事，先有情绪，再有名 |
| 段落框架、情绪曲线 | 我 | `[Intro] / [Verse] / [Chorus] / [Bridge] / [Outro]` 怎么排、在哪里转折 |
| 歌词初稿 | 我 | 地名、人名、具体发生过的事，都来自真实经历 |
| 字句润色 | DeepSeek（免费服务） | 只改表达，不改故事 |
| 风格描述（`tags`） | 我写，必要时让 DeepSeek 补术语 | 乐器 → 人声 → 节奏/BPM → 调式 → 情绪走向 |
| 编曲、演唱、混音 | ACE-Step 1.5 / MiniMax Music 3 / YuE2 | 本地 ComfyUI 跑，不调用在线音乐服务 |
| 挑版本、定稿 | 我 | 同一首词生成多个版本，留最像心里那个的 |

## 我是怎么写的

1. **先有情绪，再找歌名。** 歌名往往就是那句最想说、但一直没说出口的话。
2. **搭骨架。** 先定段落和时长（多数是 120 秒）：第一段交代场景，副歌把情绪顶上去，桥段转折，尾奏收干净。骨架定了，歌词就不会写成流水账。
3. **自己写第一稿，只写自己知道的事。** 这一稿不追求文采，追求个人感觉真实感。
4. **让 DeepSeek 做编辑，不做作者。** 免费版就够用。关键在于把约束说死：主题、顺序、段落、事实细节、情感走向一律不许动，只允许改词句。给它一个“编辑”而不是“创作”的身份，它才不会把私人记忆改写成通用抒情。
5. **写 `tags`。** ACE-Step 的 `tags` 不是标签堆砌，而是一段描述：用什么乐器开场、人声是什么质感、几拍、什么调、情绪怎么走。按这个顺序写，模型最容易听懂。
6. **生成。** ACE-Step 1.5 Turbo 8 步就能出一版，比写词快得多；不满意就换 `tags` 或 `seed` 重来，不改词。
7. **留版本。** 同一首词可以有不同的唱法：《圣水寺的钟声》有一版狂野电子摇滚、一版静谧国风山水；《西域的美声》有 120 秒完整版、60 秒版和 25 秒的《金色的沙》片段。

润色用的提示词模板（直接复制就能用）：

```text
你是一位中文歌词编辑。下面是我写的歌词初稿，请你只做“编辑”，不要做“作者”。

必须保留：主题、叙事顺序、段落标记、每一句里的事实与细节、整体的情感走向和语气。
可以修改：用词、意象、比喻、韵脚、句长，把生硬的句子改顺，删掉口水词。
不要做：加入我没写过的新故事、新人物、新观点；不要改成文绉绉的腔调；不要解释你的立场。

输出：
1) 修改后的完整歌词，保留 [Verse] / [Chorus] 等段落标记；
2) 十行以内说明每处改动的原因。

歌词：
【把初稿贴在这里】
```

## 曲目

```
audio/
├─ ace_step_1.5_turbo/     # 20 首，主力：ACE-Step 1.5 本地生成
├─ YuE2/                   # 2 首：旋律改编（cover）与 text-to-music 试验
└─ minimax_music3/         # 1 首：MiniMax Music 3 生成的叙事民谣
```

| 曲目 | 风格 | 时长 | BPM · 调 | 主题 |
| --- | --- | --- | --- | --- |
| 阿坝情怀 | 民族流行（马头琴、都塔尔） | 3:00 | 73 · G | 若尔盖与四姑娘山，年轻时的旧地重游 |
| 春天来了 | 钢琴独奏 | 2:00 | 80 · C | 春日、樱花、留白 |
| 大番茄大番茄 | 轻快民谣 | 2:00 | 110 · G | 儿子搬着小板凳摘番茄的田园日常 |
| 丹心连九州 | 中国民族流行 | 2:00 | 110 · D | 长城、日月潭，两岸同根 |
| 共守这江山 | 武侠古典交响 | 2:00 | 84 · D | 山川壮阔，守土之心 |
| 金色的沙 | 西域融合 | 0:25 | 140 · Am | 《西域的美声》的 25 秒片段 |
| 老无所依 | 流行摇滚 | 3:00 | 95 · Em | 中年离职、AI 时代的自我怀疑与不服 |
| 绵阳啊绵阳 | 流行摇滚 | 2:00 | 128 · E | 涪江、圣水寺、科技城，写家乡 |
| 山河一统 | 武侠抒情交响 | 2:00 | 92 · C | 海峡、血脉、团圆 |
| 射雕英雄塞外 | 武侠流行交响 | 2:00 | 88 · Em | 长城雄关，侠气与苍凉 |
| 圣水寺的钟声 | 电子摇滚 | 2:00 | 190 · Em | 三江口月光、涪江夜渡，狂野版 |
| 圣水寺的钟声2 | 国风山水 | 2:00 | 190 · Em | 同一首词的静谧版，层层人声铺底 |
| 台海团圆梦 | 武侠史诗交响 | 2:00 | 88 · G | 家国叙事，鼓号与二胡琵琶 |
| 天墟 | 史诗仙侠 | 2:00 | 190 · Em | 混沌初开的幻想世界 |
| 团圆一家亲 | 西北民族 | 2:00 | 100 · G | 大漠孤烟，苍凉豪迈 |
| 西域的美声 | 西域融合 | 2:00 | 140 · Am | 都塔尔、热瓦普、达甫鼓 |
| 西域的美声2 | 西域融合 | 1:00 | 140 · Am | 同一风格的短版，女声高音 |
| 侠骨柔情天地间 | 武侠豪放 | 2:00 | 96 · Am | 塞外大漠，马蹄与排笛 |
| 乡村日子 | 叙事民谣 | 2:00 | 95 · D | 父子骑车、摔倒再爬起来 |
| 中无所依 | 电子摇滚 → 流行摇滚 | 2:00 | 240 · Em | 《老无所依》的早期版本（XL SFT 模型，50 步） |
| YuE2/cover_00001 | 爵士流行（英文原曲改编） | 3:41 | 88 · — | 午夜城市与陪伴，中文填词翻唱 |
| YuE2/t2m_00003 | 独立流行 | 1:34 | — | 晨光、街道，“与我一起奔向阳光” |
| minimax_music3/m_00004 | 民谣 / 传统叙事 | 2:17 | 74 · Ab | 屋檐、炊烟、旧相册，岁月如歌 |

## 内嵌工作流

每首 MP3 都带一个 ID3 `TXXX` 帧（描述字段 `prompt`），里面是 ComfyUI 的 **API 格式** 工作流：节点 id → `class_type` / `inputs`。歌词、`tags`、`bpm`、`keyscale`、`seed`、采样步数都在里面，所以每首歌都能还原。


## 模型依赖

| --- | 模型文件 | 放到 |
| --- | --- | --- |
| ACE-Step 1.5 Turbo（多数曲目） | `ace_step_1.5_turbo_aio.safetensors` | `models/checkpoints/`（all-in-one，含 UNet + CLIP + VAE） |
| YuE2 | `yue2_3b_int8_convrot.safetensors` | `models/checkpoints/` |
| YuE2 cover | `sheetsage2_bf16.safetensors` | `models/audio_encoders/` |
| MiniMax Music 3 | `minimax_music3_dit_int8_convrot.safetensors` | `models/diffusion_models/` |
| MiniMax Music 3 | `minimax_music3_text_encoder_pruned_int8_convrot.safetensors` | `models/text_encoders/`（`CLIPLoader`，type `minimax`） |
| MiniMax Music 3 | `minimax_music3_dav.safetensors` | `models/vae/` |

模型请从各自官方发布页获取；

## 生成参数

| 系列 | 关键设置 |
| --- | --- |
| ACE-Step 1.5 Turbo | `KSampler` 8 步 / cfg 1.0 / `euler` + `simple`；`ModelSamplingAuraFlow` shift 3.0；`EmptyAceStep1.5LatentAudio` 时长 120 s（《老无所依》《阿坝情怀》180 s，《西域的美声2》60 s，《金色的沙》25 s）；`VAEDecodeAudioTiled` 512/64；`SaveAudioMP3` 质量 V0 |
| ACE-Step 1.5 XL SFT | 同上，但 50 步 / cfg 2.8，UNet + DualCLIP 分开加载 |
| YuE2 | `KSampler` 32 步 / cfg 1.0 / `dpm_2` + `sgm_uniform`；`YuE2GenerateMusic` 的 `max_duration` 360 s（cover）或 120 s；cover 用 `mode=melody` + `SheetSage2AudioToABC` 提取旋律 |
| MiniMax Music 3 | `KSampler` 30 步 / cfg 1.7 / `euler` + `simple`；`max_duration` 300 s；`VAEDecodeAudioTiled` 1536/64；质量 V0 |

ACE-Step 的 `TextEncodeAceStepAudio1.5` 是关键节点，字段含义：

| 字段 | 说明 |
| --- | --- |
| `tags` | 风格描述：乐器、人声、节奏、情绪走向 |
| `lyrics` | 歌词，用 `[Verse]` / `[Chorus]` 分段，`(...)` 表示器乐或念白 |
| `bpm` / `duration` | 速度与时长（秒） |
| `keyscale` / `timesignature` / `language` | 调式、拍号、语言（本目录的 ACE-Step 曲目均为 `zh`、4/4） |
| `generate_audio_codes` | 让 LLM 先生成音频码，质量更好但更慢；给音频参考时可关 |
| `seed` / `temperature` / `top_p` | 每次重生成时只动这几个，歌词不要动 |

## 关于原创

- 歌词为本人原创，DeepSeek 只参与字句润色；商用请先联系我。
- 歌里只代表个人感受。
- 生成模型与其产出的许可，遵循各模型自己的协议，详见对应官方仓库。
- 本目录只放成品 MP3；拖拽入comfyui画布看看。

---

返回主目录说明：[`../README.md`](../README.md)