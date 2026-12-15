# ComfyUI 原生跑 ACE Music Flash：6.9G 单文件，2 分钟歌 33 秒出

> 24G 的 4090D，ComfyUI 升到 0.49.1，一个 checkpoint 放进 `models/checkpoints` 就能出歌：**120 秒曲 32.5 秒跑完，比独立程序快 5.7 倍，显存峰值 10.9 GB**；乐谱和 plan 都是节点里的文本，随手能改。两个前提：**0.48 没有这些节点**，**输出不做响度归一，峰值会过 0 dBFS**。

**想复现的，先 clone 仓库：**

- GitHub：`git clone https://github.com/UCreateAI/Ycz_ComfyUI`
- 国内加速：`git clone https://githubfast.com/UCreateAI/Ycz_ComfyUI.git`（githubfast 只能 clone，不能网页查看）

- **权重**：单文件 `ace_music_v1_flash_int8_convrot.safetensors` **6.92G**（ComfyUI 打包版，int8 convrot）
- **版本**：ComfyUI **0.49.0+** 才有 `AceMusicFlash*` 节点（0.48.2 实测没有；本文跑 0.49.1）
- **采样**：`KSampler` 15 步 / cfg 1 / `ab3` + `simple`；DiT 一窗 768 帧，VAE 一次解完 48 kHz 立体声
- **输出**：`SaveAudioAdvanced` 存 flac / mp3 / opus，最长 600 秒，30 种语言

---

## 亮点一：一个 checkpoint，六个节点

整套东西就是「加载权重 → 文本变 CONDITIONING → 空 latent → 采样 → 解码 → 存盘」，加一个可选的乐谱节点。

<div class="img-show"><img src="images/workflow.webp" alt="ACE Music Flash 工作流"><span class="cap">六个节点出歌；左下角 Generate ABC 是可选的，接上它能拿到 abc 乐谱和 plan（BPM/调/拍号），不接就让模型自己写</span></div>

节点清单：`CheckpointLoaderSimple` → `TextEncodeAceMusicFlash` → `EmptyAceMusicFlashLatentAudio` → `KSampler` → `VAEDecodeAudio` → `SaveAudioAdvanced`。**不用装任何自定义节点**，模型的 CLIP/VAE 都在这一个文件里。

<div class="warn-box"><p><strong>版本是硬门槛：</strong>0.48.2 里没有 <code>AceMusicFlashGenerateABC</code> / <code>TextEncodeAceMusicFlash</code> / <code>EmptyAceMusicFlashLatentAudio</code> 这三个节点，硬塞工作流只会红灯。升到 0.49.0 以上，权重放 <code>ComfyUI/models/checkpoints/</code>，重启即见。</p></div>

---

## 亮点二：120 秒曲 32.5 秒

6 次生成（含 3 次重跑对照），全部成功，成曲长度和 `--duration`（节点里的 duration）精确对上：

| 曲目 | 成曲 | 采样 15 步 | VAE 解码 | 全流程 |
| --- | ---: | ---: | ---: | ---: |
| 晨雾（器乐，首次跑，含加载） | 89.9 s | 6~7 s | 2 s | 28.6 s |
| 涪江晚唱 | 90.0 s | 6 s | 2 s | 26.3 s |
| 圣水寺的钟声（中文提示） | 120.0 s | 8 s | 3 s | 32.5 s |
| 圣水寺的钟声（英文提示） | 120.0 s | 6 s | 3 s | 31.7 s |

<div class="img-show"><img src="images/speed.webp" alt="两条链路速度对比"><span class="cap">同一份词、同一段提示：ComfyUI 32.5 秒，独立程序 186 秒。差距不在 DiT，在文本模型——独立程序在 Windows 上只能用 BF16 的 transformers 后端，ComfyUI 用的是 int8 convrot 权重</span></div>

时间基本花在文本模型上：DiT 15 步只要 6~8 秒，解码 2~3 秒，剩下二十来秒都在生成 music token。

还有个顺手的好处：**同一张图、同一组参数再点一次，0.01 秒返回**（命中缓存）；想换歌只改 seed 或歌词即可。

---

## 亮点三：乐谱和 plan 是节点里的文本

接上 `AceMusicFlashGenerateABC`，它吐出两段纯文本：ABC 乐谱 + YAML plan。

```text
bpm: 94
duration: 120
keyscale: E minor
language: zh
timesignature: 4
caption: The track opens with ethereal female vocalizations layered over atmospheric
  synth pads, establishing an ancient, mystical mood. A clean acoustic guitar enters
  alongside a clear male lead vocal for the verse...
```

```text
X:1
M:4/4
L:1/16
Q:1/4=96
V: Vocal clef=treble name="Vocal Melody" snm="Vocal"
V: Ins clef=treble name="Ins Melody" snm="Inst."
K:G
% intro
V: Vocal
Z|"Em"z8"D"z8|"Cmaj7"z8"D"z8|"Em"z8"D"z8|
V: Ins
z4B4e2e2g2g2|e6b2a2bag2d2|e8z2B2e2g2|e6b2a2bag2d'2|
```

留意一个细节：**plan 写的是 94 BPM / E 小调，谱面却是 `Q:1/4=96` / `K:G`**（和弦走 Em–D–Cmaj7，G 大调记谱的 E 小调）。两个输出不是严格互相对齐的，改谱的时候以谱面为准。

这两段是**可以改的**：改完 abc 接回 Generate Music 的 `abc` 输入、plan 接回 `plan_mode = use supplied plan`，它就照你的谱子唱——这是独立程序里要用 `--score 谱.abc` 才做到的 cover 流程，在 ComfyUI 里变成了两根连线。

<div class="warn-box"><p><strong>实测发现：BPM 和调主要由 seed 决定，不是提示词。</strong>同一 seed（42）下，中文提示和英文提示拿到的 plan 完全一样（94 BPM、E 小调、4/4）；换 seed 才会变（317090226 → 100 BPM G 大调；3259284699 → 97 BPM E 小调）。但 <strong>plan 里的编曲描述还是看得出提示语言的影响</strong>：英文提示保住了「distorted guitars / symphonic metal」，中文提示被写成「acoustic guitar 抒情」。</p></div>

---

## 亮点四：显存 10.9 GB

120 秒曲目跑的时候采样 nvidia-smi，显存峰值 **10870 MiB**（独立程序同样曲目是 13.3 GB）。ComfyUI 的动态权重卸载起作用了：日志里能看到 `Model AceMusicFlashDecoder prepared for dynamic VRAM loading. 345MB Staged.`，解码器只在需要时上卡。

24G 卡很宽松，16G 卡按这个占用也有余量。

---

## 两个必须知道的坑

**一、输出不做响度归一。** 独立程序出的每首歌都被压到 -16 LUFS、峰值不超 -1 dBFS；ComfyUI 版是原始电平，实测两首在 -11.7 / -14.0 LUFS，峰值 **+1.0 / -1.6 dBFS**——第一首已经过 0 dBFS 了。

<div class="img-show"><img src="images/loudness.webp" alt="响度与峰值对比"><span class="cap">左边三根是 ComfyUI 出的，右边三根是独立程序出的：ComfyUI 全在 -11~-16 LUFS 浮动，峰值有的过 0 dBFS；右边整齐停在 -16 LUFS</span></div>

要拿去发视频、发平台，后面自己接一个限幅/归一节点，或者干脆在 `SaveAudioAdvanced` 之前加音量处理。

**二、0.48 直接不可用**（见上）。另外这套节点没有流式出音频，也不能做参考音频/音色 cover。

---

## 和独立程序 acemusic 比

| 维度 | ComfyUI 0.49.1 | 独立程序 acemusic |
| --- | --- | --- |
| 安装 | 一个 checkpoint 丢进 checkpoints | 装程序 + 9.8G 权重 + Python 环境 |
| 速度（120 s 曲） | **32.5 s** | 186 s（Windows 无 vLLM，BF16 基线） |
| 显存峰值 | **10.9 GB** | 13.3 GB |
| 响度 | 原始电平，峰值可能过 0 dBFS | **统一 -16 LUFS** |
| 边写边出 | 无 | **有**（首段约 40 s） |
| 乐谱 / plan | 节点里的文本，可改可回填 | 命令行的 `--abc` / `--score` |
| 参考音频 / 音色 cover | 无 | 有（`--score` 谱子 cover） |
| 接别的节点 | **能**（音频进 VAE / 视频 / 批处理） | 单独程序 |

一句话：**要速度和「进工作流」，用 ComfyUI 版；要流式预览和响度归一，用独立程序。**

---

## 试听（本机 4090D 实出）

<audio controls src="media/shengshuisi_comfyui.mp3" title="圣水寺的钟声 ComfyUI"></audio>

<audio controls src="media/shengshuisi_standalone.mp3" title="圣水寺的钟声 独立版"></audio>

<div class="img-grid">
  <div class="img-show"><img src="images/wave_comfy_shengshuisi.webp" alt="ComfyUI 波形"><span class="cap">ComfyUI：峰值顶到 0 dBFS，整体更冲</span></div>
  <div class="img-show"><img src="images/wave_standalone_shengshuisi.webp" alt="独立版波形"><span class="cap">独立版：压到 -16 LUFS，起伏收着</span></div>
</div>

<audio controls src="media/fujiang_comfyui.mp3" title="涪江晚唱 ComfyUI"></audio>

<audio controls src="media/chenwu_comfyui.mp3" title="晨雾 ComfyUI"></audio>

<div class="img-grid">
  <div class="img-show"><img src="images/wave_comfy_fujiang.webp" alt="涪江晚唱波形"><span class="cap">涪江晚唱：97 BPM、D 小调，动态范围 6.1 LU</span></div>
  <div class="img-show"><img src="images/wave_comfy_chenwu.webp" alt="晨雾波形"><span class="cap">晨雾：纯器乐，频谱重心 1080 Hz，六首里最暗的一首</span></div>
</div>

---

## 优点

| 优点 | 说明 |
| --- | --- |
| 装起来最省事 | 一个 6.92G 文件 + 6 个节点，不用另装程序 |
| 速度最快 | 120 秒曲 32.5 秒，比独立程序快 5.7 倍；参数不变重跑 0.01 秒 |
| 显存友好 | 峰值 10.9 GB，动态权重卸载 |
| 乐谱可控 | abc / plan 是节点文本，改完回填就是 cover |
| 能进工作流 | 音频可继续接 VAE、视频、批处理节点 |

## 不足

| 不足 | 说明 |
| --- | --- |
| 卡版本 | 0.49.0 以下没有节点，0.48.2 实测无 |
| 不做响度归一 | 峰值实测到 +1.0 dBFS，要自己限幅 |
| 无流式、无参考音频 | 整首算完才出声；也没有音色 cover，只有谱子回填 |
| BPM/调由 seed 主导 | 同一 seed 下中英文提示拿到同一份 plan |
| 中文提示仍会被改写 | 编曲描述容易被写成通用流行 |

---

## 参考

- [Comfy-Org/ACE-Music-V1-Flash](https://github.com/Comfy-Org/ACE-Music-V1-Flash) — ComfyUI 打包权重与下载说明
- [Comfy-Org/workflow_templates](https://github.com/Comfy-Org/workflow_templates) — 官方 UI 模板 `audio_ace_music_flash.json`
- [ACE-Music/ACE-Music-V1-Flash](https://github.com/ACE-Music/ACE-Music-V1-Flash) — 原始代码与文档
- [UCreateAI/Ycz_ComfyUI](https://github.com/UCreateAI/Ycz_ComfyUI) — 本文的 API 工作流、音频与脚本

API 格式的工作流见 [`workflow/ace_music_flash_api.json`](../../../../workflow/ace_music_flash_api.json)；音频与内嵌参数见 [`audio/ace_music_v1_flash/comfyui/`](../../../../audio/README.md)。