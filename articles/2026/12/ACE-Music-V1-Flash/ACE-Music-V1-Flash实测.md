# 本地实测 ACE Music V1 Flash：2 分钟的歌 186 秒出，中文提示词会被改写

> 24G 的 4090D + Windows，10 次生成、全部 48 kHz 立体声。一句话：**速度稳在 20 tok/s，成曲长度精确到 0.1 秒，响度统一 -16 LUFS；但它会先把你写的提示词改写成一段英文计划，中文里写的人声性别、民族乐器，经常被改掉。**

**想复现的，先 clone 仓库：**

- GitHub：`git clone https://github.com/UCreateAI/Ycz_ComfyUI`
- 国内加速：`git clone https://githubfast.com/UCreateAI/Ycz_ComfyUI.git`（githubfast 只能 clone，不能网页查看）

- **权重**：语言模型 3.9G（BF16）+ DiT 5.6G + 音频解码器 0.7G ≈ **9.8G**（另有 int8 / int4 版本可换）
- **采样**：文本模型每秒音频 25 个 token，15 步 `ab3`；DiT 一窗 768 帧，解码器直接出 48 kHz
- **输出**：48 kHz 立体声，最长 10 分钟，30 种语言，内置 200 个示例
- **许可**：权重为 ACE Music v1 Flash Community License（可商用，但对外产品要放「ACE Music」链接）；代码 Apache 2.0

注意它**不是 ComfyUI 插件**：是一套独立程序 `acemusic`（Rust 命令行 + Python 推理环境），和 ComfyUI 不共用模型目录。Windows 上没有 vLLM，语言模型走 `--lm-backend transformers` 的 BF16 基线。

---

## 速度：一首 2 分钟的歌，186 秒

6 首正式曲目（外加 4 次参数对照）全部成功，没有一次失败或中途崩。文本模型采样速度 **18.3~20.6 tok/s**，成曲时长和 `--duration` 精确对上（要 120 秒就出 119.6~119.9 秒）。

<div class="img-show"><img src="images/speed.webp" alt="生成耗时"><span class="cap">灰：成曲时长；青：全流程耗时（含 11 秒模型加载）；紫线：其中文本模型采样占的时间——它几乎决定了总耗时，DiT 和解码器只占几秒</span></div>

| 曲目 | 成曲 | music tokens | 文本模型采样 | tok/s | 首段音频 | 全流程 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 圣水寺的钟声3 | 119.7 s | 2993 | 152.4 s | 19.6 | 41.5 s | 186 s |
| 圣水寺的钟声4 | 119.9 s | 2998 | 145.8 s | 20.6 | 38.1 s | 181 s |
| 绵阳啊绵阳2 | 119.6 s | 2992 | 163.9 s | 18.3 | 41.3 s | 199 s |
| 涪江晚唱 | 89.9 s | 2248 | 113.5 s | 19.8 | 41.7 s | 151 s |
| Paper Boats | 90.0 s | 2250 | 110.3 s | 20.4 | 38.6 s | 142 s |
| 晨雾（器乐） | 89.5 s | 2238 | 109.9 s | 20.4 | 38.3 s | 171 s |

「首段音频」是从开始采样到第一个 768 帧窗口渲染完的时间：**约 40 秒就能听到开头**，之后边写边渲染。显存峰值 **13.3 GB**（60 秒曲目实测），24G 卡很宽松。

装上 `triton-windows` 后文本模型快约 14%，但首次运行要先编译：DiT 单窗从 2.2 秒降到 1.2 秒，解码器单窗反而从 3.3 秒涨到 29.8 秒，30 秒曲目整首多花约 75 秒；第二次起才回到 3.2 秒。

---

## 它先改你的提示词，再作曲

Flash 的链路是「计划 → 乐谱/音乐 token → DiT → 解码器」。**第一步的计划阶段会把你的描述改写成一段英文 caption，并自己定 BPM 和调式**——提示词里写的数字只是建议。

| 曲目 | 提示词里写的 | 计划阶段实际决定的 | 结果 |
| --- | --- | --- | --- |
| 圣水寺的钟声3（中文提示） | 电子摇滚 190 BPM E 小调，男声嘶吼 | 100 BPM G 大调，「sentimental C-pop ballad … female lead vocal」 | **风格和人声性别都变了** |
| 圣水寺的钟声4（同一段提示的英文版） | 同上 | 97 BPM E 小调，「anthemic C-rock … Mandarin male lead」 | 调性对上，男声保住 |
| 绵阳啊绵阳2 | 流行摇滚 128 BPM E 大调，男声 | 130 BPM E 大调，male lead | 基本对上 |
| 涪江晚唱 | 国风 96 BPM D 羽调，古筝 + 箫，女声 | 120 BPM C 大调，「C-pop ballad … male lead, acoustic guitar」 | **民族乐器、女声都没了** |
| Paper Boats | indie folk 92 BPM G 大调，男声 | 188 BPM G 大调 | 调对上，BPM 翻倍 |

<div class="warn-box"><p><strong>规律：</strong>同样的内容写成英文提示词，保留度明显更高。《圣水寺的钟声》两版用的是同一份歌词、同一段风格描述，中文版被改写成抒情女声流行，英文版保住了「C-rock + 男声」，BPM 也从 190 折到 97。想让风格落地，<strong>提示词建议直接写英文</strong>；BPM 别指望精确复现，实测 6 次只有 128→130 一次接近。补充：后面的 <a href="../ACE-Music-V1-Flash-ComfyUI/ACE-Music-V1-Flash-ComfyUI实测.md">ComfyUI 版实测</a>发现 BPM/调主要随 seed 变——同一 seed 下中英文提示会拿到同一份 plan。</p></div>

<div class="img-grid">
  <div class="img-show"><img src="images/wave_shengshuisi3.webp" alt="中文提示波形"><span class="cap">中文提示 → 抒情女声，能量平缓</span></div>
  <div class="img-show"><img src="images/wave_shengshuisi4.webp" alt="英文提示波形"><span class="cap">英文提示 → 摇滚版，前 40 秒只有人声铺底，之后鼓和吉他一起进</span></div>
</div>

---

## 同词 A/B：和 ACE-Step 1.5 比

下面两首用的是同一份歌词（仓库里《圣水寺的钟声》原词），上 Flash、下 ACE-Step 1.5 Turbo。

<div class="img-show"><img src="images/spec_flash_vs_acestep.webp" alt="频谱对比"><span class="cap">上：Flash（100 BPM，G 大调）；下：ACE-Step（190 BPM，E 小调）。Flash 的高频能量铺得更满，ACE-Step 的鼓点更规整、段落切得更硬</span></div>

<div class="img-grid">
  <div class="img-show"><img src="images/wave_shengshuisi3.webp" alt="Flash 波形"><span class="cap">Flash：整首能量平缓，没有大起大落</span></div>
  <div class="img-show"><img src="images/wave_acestep_shengshuisi.webp" alt="ACE-Step 波形"><span class="cap">ACE-Step：副歌明显顶起来，动态更大</span></div>
</div>

以下为音频本身算出来的客观指标：

| 指标 | 圣水寺3（Flash·中文提示） | 圣水寺4（Flash·英文提示） | 圣水寺（ACE-Step 1.5） |
| --- | ---: | ---: | ---: |
| 综合响度 | -16.0 LUFS | -16.0 LUFS | **-11.2 LUFS** |
| 动态范围 LRA | 5.2 LU | 11.1 LU | 7.6 LU |
| 真峰值 | -2.1 dBFS | -1.7 dBFS | **+0.9 dBFS** |
| 频谱重心 / 立体声宽度 | 5442 Hz / 0.24 | 3832 Hz / 0.37 | 4022 Hz / 0.39 |

<div class="img-show"><img src="images/loudness.webp" alt="响度与峰值"><span class="cap">6 首 Flash 全部落在 -16.0 LUFS、峰值不超 -1 dBFS；两首 ACE-Step 是 -11.2 / -11.6 LUFS，峰值 +0.9 / +0.3 dBFS，已经过 0 dBFS</span></div>

Flash 一出手就是**统一 -16 LUFS、不削顶**，直接丢进视频里不用再压限；ACE-Step 更响、更冲，但要自己留 1~2 dB 余量。

试听（本机 4090D 实出，48 kHz）：

<audio controls src="media/shengshuisi4.mp3" title="圣水寺的钟声4"></audio>

<audio controls src="media/acestep_shengshuisi.mp3" title="圣水寺的钟声 ACE-Step"></audio>

---

## 歌词到底唱了没有：Whisper 反向验收

没有耳朵也能验一部分：拿 Whisper large-v3-turbo 把成曲转写回来，和原词比对「歌词被唱出来的比例」。

| 曲目 | 原词字数 | 转写命中 | 说明 |
| --- | ---: | ---: | --- |
| Paper Boats（英文） | 523 | **97.9%** | 几乎逐句对上，无幻听，英文咬字很干净 |
| 涪江晚唱 | 160 | 75.6% | 主歌副歌都能对上 |
| 圣水寺3 | 211 | 74.9% | 开头一大段是「嗚嗚」铺底 |
| 圣水寺（ACE-Step） | 211 | 37.9% | 前奏 4 段 Ooooh 占了词的时间 |

<div class="warn-box"><p><strong>这个指标只能当粗筛：</strong>Whisper 在间奏和人声铺底处会自己编词（转写里插入「欢迎订阅」「優優獨播劇場」这种整块），所以中文那一列同时被「模型没唱那么多词」和「ASR 幻听」两种原因拉低。真正靠得住的是英文那行：97.9%，说明只要唱英文，词是照给的唱。</p></div>

---

## 乐谱与时长：`--abc` 和 `--duration`

加 `--abc`，它会先把旋律和和弦写成 ABC 乐谱，再照着谱子采样。器乐曲《晨雾》的第一段谱（`Q:1/4=65`，C 大调，两个声部）：

```text
X:1
M:4/4
L:1/16
Q:1/4=65
V: Vocal clef=treble name="Vocal Melody"
V: Ins clef=treble name="Ins Melody"
K:C
% intro
V: Ins
e2G2e2G2e2G2f4|d2G2d2G2d4e4|c2E2c2E2c2E2B4|A16|
```

谱子是你的：改完用 `--score 谱.abc` 让它照着改过的版本重唱（相当于 cover）。

时长控制很干脆，`--duration` 写多少就出多少：30 → 30.0 s、60 → 59.4 s、90 → 89.5~90.0 s、120 → 119.6~119.9 s。

<div class="img-grid">
  <div class="img-show"><img src="images/wave_chenwu.webp" alt="晨雾波形"><span class="cap">晨雾：钢琴 + 弦乐，立体声宽度 0.58，六首里最宽</span></div>
  <div class="img-show"><img src="images/wave_paperboats.webp" alt="Paper Boats 波形"><span class="cap">Paper Boats：独立民谣，低频占比 0.34，最厚的一首</span></div>
</div>

<div class="img-grid">
  <div class="img-show"><img src="images/wave_fujiang.webp" alt="涪江晚唱波形"><span class="cap">涪江晚唱：动态 6.1 LU，立体声宽度只有 0.16，偏单声道</span></div>
  <div class="img-show"><img src="images/wave_mianyang2.webp" alt="绵阳啊绵阳2 波形"><span class="cap">绵阳啊绵阳2：前奏很轻，中段层层加厚，尾奏淡出——动态范围 9.3 LU</span></div>
</div>

<audio controls src="media/chenwu.mp3" title="晨雾"></audio>

<audio controls src="media/fujiang.mp3" title="涪江晚唱"></audio>

<audio controls src="media/paper_boats.mp3" title="Paper Boats"></audio>

---

## 优点

| 优点 | 说明 |
| --- | --- |
| 快到能改 | 2 分钟曲 186 秒出，40 秒听到开头，改一版不心疼 |
| 时长精确 | `--duration` 误差 0.1 秒级，踩点做视频不用二次裁 |
| 响度统一 | 全部 -16 LUFS、不削顶，拿到就能用 |
| 乐谱可改 | `--abc` 出 ABC 谱，`--score` 照着改过的谱重唱 |
| 9.8G 权重 | 24G 卡峰值 13.3G，8G 卡也有 int4 方案 |

## 不足

| 不足 | 说明 |
| --- | --- |
| 中文提示词会被改写 | 人声性别、民族乐器最容易丢，建议提示词写英文 |
| BPM / 调不听指挥 | 6 次只有 1 次接近；190 会被折成 97~100，92 会翻成 188 |
| 不是 ComfyUI 插件 | 独立程序，模型目录、环境都要另备一套 |
| Windows 没有 vLLM | 只能 `--lm-backend transformers` 的 BF16 基线，比 vLLM 慢 |
| 人声可懂度看语言 | 英文 ASR 97.9%，中文参差，长段铺底容易糊 |

---

## 参考

- [ACE-Music/ACE-Music-V1-Flash](https://github.com/ACE-Music/ACE-Music-V1-Flash) — 代码、安装脚本、示例与文档
- [UCreateAI/Ycz_ComfyUI](https://github.com/UCreateAI/Ycz_ComfyUI) — 本次实测的全部音频、频谱与脚本

音频文件与内嵌参数见 [`audio/ace_music_v1_flash/`](../../../../audio/README.md)。