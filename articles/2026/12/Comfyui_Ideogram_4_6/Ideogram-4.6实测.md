# Ideogram 4.6 实测

> Ideogram 4.6 开源权重首发当天，ComfyUI 就给了原生支持（0.48.0）。它的卖点很集中：**一个模型同时管文生图和图像编辑，12 步出 2MP，编辑时只动你指定的那块区域**。我在 24G 的 4090D 上把它跑成了流水线：**640 条真实提示词批量出图、1 组人像编辑、1 组五图融合**，还拿它和 Qwen-Image-2.1 做了同提示词同参考图的 A/B。结论先说：**大标题和版式几乎零错字，正文段落则经常崩字；编辑确实"只改你要改的地方"，15 秒一张；多图融合不输 Qwen，但会丢透明通道，而且画布跟着第一张参考图走**。速度上，2MP 十二步采样只要 7~8 秒，剩下 20 秒都花在提示词重写那一环。

---

## 写在前面：我为什么要试它

我手上这套工具各有分工，谁也不完美：

1. **Z-Image Turbo**：3 秒出草图，试构图最快，但别指望字；
2. **Qwen-Image-2.1**：中文文字性价比最高，多图换装、单品提取都在用；
3. **FLUX.3 Image Klein**：摄影质感和人物编辑最稳；
4. **MOSS-Image / MiniMax H3**：海报版式和 4MP 成品图；
5. **SenseNova U1.6**：统一多模态，带自校正。

缺的是一块拼图：**"排版和字要准、改图不要漂"**。这两件事恰好是 Ideogram 系列的老本行——它的闭源版本在平面设计圈子里就是靠"英文标题不写错"吃饭的。这次 4.6 开源（非商用权重），ComfyUI 首日支持，我关心的问题只有一个：

<div class="intro-box"><p><strong>它到底能不能替代掉"海报文字靠人排、编辑靠蒙版"这两道人工环节？</strong>如果能，那这就是一条能进生产线的链路；如果只是"标题好看、正文靠猜"，那它就还是个出图工具，不是排版工具。</p></div>

---

## Ideogram 4.6 是什么？

一句话：**一个单流 DiT 主干 + 一个 Qwen3-VL-8B 当"大脑"，文生图和图像编辑共用同一套权重**。

| 项目 | 事实 | 口径 |
|------|------|------|
| 模型 | `ideogram-ai/Ideogram-4.6-dev`，ComfyUI 单文件版 `Ideogram-4.6-dev-Comfy` | 官方 |
| 主干 | NextDiT / Lumina2 家族的**单流 DiT**，文生图与参考图编辑同权重 | 官方 |
| 文本侧 | **Qwen3-VL-8B**，取 13 层隐状态拼成 53248 维条件 | 官方 |
| 采样 | 12 步、`euler`、mu 1.25 / std 2.25 / alpha 0.25（4.6 专属 profile） | 官方 |
| 分辨率 | 2MP 起步，最高 4096×4096 | 官方 |
| 文字 | 结构化 JSON caption、Magic Prompt 提示词重写、多语言字形 | 官方 |
| 编辑 | VAE 参考潜变量 + Snapback 像素回填，多轮编辑不漂 | 官方 |
| 许可 | Ideogram 4.6 Non-Commercial：年收（含关联方）低于 100 万美元可商用，**禁止对外提供 API / 托管服务** | 官方 |
| 本地权重 | int8 DiT 8.93GB + int8 文本编码器 8.71GB + Magic Prompt LoRA 0.78GB + VAE 0.32GB ≈ **18.7GB** | 本次实测 |

<div class="warn-box"><p><strong>许可要看清：</strong>这不是 Apache/MIT。商用要看营收线（<100 万美元），而且"把模型包装成 API 卖给别人"不在授权范围里。生成图的用途也受同一份许可约束，动手前先读一遍 <code>LICENSE-IDEOGRAM-4-6-NON-COMMERCIAL</code>。</p></div>

下载到本地是这样：

```text
ComfyUI/models/
├── diffusion_models/
│   └── ideogram_4.6_int8_convrot.safetensors              8.93 GB
├── text_encoders/
│   └── qwen3vl_8b_int8_convrot.safetensors                8.71 GB
├── loras/
│   └── qwen3vl_8b_ideogram_4.6_magic_prompt_lora_bf16.safetensors  0.78 GB
└── vae/
    └── flux2-vae.safetensors                              0.32 GB
```

`int8_convrot` 这一对（DiT + 文本编码器）是 24G 卡的默认组合，官方也明说 bf16 那一对是给 80G 卡准备的。**两对要整套换，不能混搭。**

---

## 在 4090D 上跑起来

### 第一步：把 ComfyUI 升到 0.48.0

我原来的 commit 是 `da8bd08e`（0.46.0），根本没有 `comfy/ldm/ideogram4` 这个模块。远端历史被重写过，`git pull --ff-only` 会报 unrelated histories，直接对齐：

```bash
cd F:\Programs\ComfyUI_windows_portable\ComfyUI
git fetch origin master --depth=50
git reset --hard origin/master
git log -1 --format="%h %ad %s" --date=short
```

```text
c21722a1 2026-12-11 Add CUDA graphs for LTXAV, Qwen Image 2.1 and Krea2 (CORE-650) (#17964)
```

顺带补一句：真正引入 4.6 的是更早的那个 `7f20a415 feat: Support Ideogram 4.6 (#18322)`。升完版本号是 0.48.0，依赖跟着动了一批：

| 包 | 0.46.0 | 0.48.0 |
|---|---|---|
| comfyui-frontend-package | 1.59.11 | **1.61.17** |
| comfyui-workflow-templates | 0.11.118 | **0.11.132** |
| comfy-aimdo | 0.6.0 | **0.6.2** |
| comfy-kitchen | 0.2.42 | **0.2.43** |

`pip install -r requirements.txt` 装完就行，不用手动改 torch。

### 第二步：下载权重

官方仓库在 HF 上是 gated 的，要登录 + 接受协议。国内直接走 ModelScope 的镜像仓库 `ideogram-ai/Ideogram-4.6-dev-Comfy`，`resolve` 链接会 302 到 `cdn-lfs-cn-1.modelscope.cn`，单线程 ~10MB/s，9.6GB 大概十几分钟：

```powershell
curl.exe -L -C - -o models\diffusion_models\ideogram_4.6_int8_convrot.safetensors `
  "https://modelscope.cn/api/v1/models/ideogram-ai/Ideogram-4.6-dev-Comfy/repo?Revision=master&FilePath=diffusion_models/ideogram_4.6_int8_convrot.safetensors"
```

<div class="section-note"><p><strong>两个校验细节：</strong>LoRA 的 sha256 是 <code>6619532a…</code>，VAE 是 <code>868fe7b3…</code>，都能和 ModelScope 上对得上。但我本机原来那份 <code>flux2-vae.safetensors</code> 比官方小了 2264 字节、哈希不同——它不是同一份文件，换掉了，旧的留成 <code>flux2-vae_old_backup.safetensors</code>。文本编码器 <code>qwen3vl_8b_int8_convrot.safetensors</code> 我本地本来就有，字节数完全一致，直接复用。</p></div>

### 第三步：工作流长什么样

官方文生图模板 21 个节点，去掉笔记节点后其实是四段：

| 段落 | 节点 | 作用 |
|------|------|------|
| 模型 | UNETLoader + CLIPLoader(ideogram4) + VAELoader | int8 DiT / Qwen3-VL / Flux2 VAE |
| 提示词 | LoraLoader(strength_model 0, strength_clip 1) + Ideogram46MagicPrompt + 一个 BOOL 开关 | 短句 → 训练用的 JSON caption |
| 采样 | CLIPTextEncode + Ideogram4Scheduler + KSamplerSelect(euler) + RandomNoise + BasicGuider + SamplerCustomAdvanced | 12 步自定义 sigma 采样 |
| 输出 | VAEDecode + SaveImage | |

编辑模板在中间插三样东西：`LoadImage → ResizeImageMaskNode(拉伸到 32 的倍数) → ReferenceMultiLatent`（把参考图编码进条件，并给出空 latent）、`GetImageSize`（把尺寸喂给调度器和 Magic Prompt）、以及末尾的 `Ideogram46Snapback`（把没改动的像素换回原图）。

我用 API 提交，不开界面。手工拼 API 工作流的时候踩了两个**只有自己拼才会遇到**的坑：

```text
[ERROR] ResizeImageMaskNode 56:  - Required input is missing: multiple
```

> 动态下拉框（DynamicCombo）里的子参数，键名要带父级前缀，写成 `"resize_type.multiple": 32`，而不是 `"multiple"`。

```text
[ERROR] * ReferenceMultiLatent 59: - Dependency cycle detected: 59 -> 9 -> 8 -> 7 -> ...
```

> 多参考图时我把 LoadImage 编到了 55/56/57/58/59，正好和 `ReferenceMultiLatent` 的 59 撞号，形成依赖环。**多图节点必须单独开号段**（我改成 100/110 起）。

还有个小噪音，会一直刷屏但不用管：

```text
[ERROR] Error running sage attention: Unsupported head_dim: 256, using pytorch attention instead.
```

> 4.6 的注意力头维度是 256，sage attention 不支持，自动回退到 PyTorch attention。出图正常，只是慢一点。想彻底关掉就启动时去掉 `--use-sage-attention`。

---

## 测试设计：4 组用例

| 组别 | 用例 | 变量 | 看什么 |
|---|---|---|---|
| **文生图批量** | 640 条 Florence 打标提示词 | 画布跟随原图比例 | 速度、稳定性、风格漂移 |
| **中文版式** | 五参考图 + 40 多字排版需求 | 同一提示词跑 4 次（两组 seed） | 字形正确率、版式守不守规矩 |
| **图像编辑** | 棚拍人像换背景 | Snapback 15/8/60 | 主体保不保得住 |
| **多图融合 A/B** | 纯色底单品、五件套、杂志封面 | 同提示词、同参考图，对手 Qwen-Image-2.1 | 文字、透明通道、画布控制 |

---

## 实测一：640 条真实提示词跑文生图

这组不是"我编几句 prompt"，而是把这批图库的 640 张原图，先用 Florence-2 打标成详细英文描述，再原样丢给 Ideogram 4.6 重新生成——**也就是"看图说话 → 按话画图"的完整闭环**。

| 指标 | 数值 |
|---|---|
| 提示词条数 | 640 |
| 单张耗时 | 平均 **29.7 秒**，中位 30 秒，区间 21~56 秒 |
| 画布 | 按原图比例缩放到 ~2MP、对齐 32 像素 |
| 采样 | 12 步 `euler`，每步 1.3~1.6 it/s |
| 输出 | WebP q85，平均 306 KB |
| 失败 | 0 |

画布分布也说明这批数据的主体是什么：**1088×1920 占 373 张**，1440×1440 有 114 张，1184×1760 有 40 张，剩下是各种竖版和横幅。

<div class="img-show"><img src="images/t2i_grid.webp" alt="640 张批量出图抽样"><span class="cap">48 张抽样（每类均匀抽取）：写实人像、服装、风景、动物、插画、建筑、静物都有，风格一致性很高</span></div>

先说速度。日志里 12 步采样只花 **7~8 秒**，但整条链路要 30 秒左右——**中间那 20 多秒全花在 Magic Prompt 上**。它是个两段式过程：先用 Qwen3-VL-8B 把短句扩写成 YAML 结构 brief，再把 brief 转成模型训练时吃的 v4 JSON caption。所以：

- **想要速度**：把 BOOL 开关关掉（`on_false` 直接接你自己的提示词），采样 8 秒 + 编码，一张 10 秒出头；
- **想要它发挥**：留着开关，让它自己把"人像、光线、材质"翻译成结构化 caption，代价是 3 倍时间。

按类别归档之后，这 640 张的分布是这样的（分类是我按提示词内容打的，规则在脚本里）：

| 分类 | 张数 | 分类 | 张数 |
|---|---:|---|---:|
| portrait（其它人像） | 251 | animal | 20 |
| portrait_street（街头/户外） | 102 | scene（纯风景） | 12 |
| portrait_beauty（特写/美妆） | 70 | other（雕塑、机械生物） | 8 |
| art（绘画/3D/插画） | 61 | architecture | 4 |
| portrait_fashion（礼服/时装） | 60 | abstract / food / product | 各 1 |
| portrait_indoor（室内） | 49 | | |

<div class="img-grid">
  <div class="img-show"><img src="images/t2i_portrait_beauty.webp" alt="portrait_beauty"><span class="cap">portrait_beauty：特写/美妆档，皮肤质感和打光最稳</span></div>
  <div class="img-show"><img src="images/t2i_portrait_street.webp" alt="portrait_street"><span class="cap">portrait_street：户外/街头档，环境光跟着提示词走</span></div>
</div>

<div class="img-grid">
  <div class="img-show"><img src="images/t2i_portrait_fashion.webp" alt="portrait_fashion"><span class="cap">portrait_fashion：礼服/时装档，布料和褶皱没崩</span></div>
  <div class="img-show"><img src="images/t2i_art.webp" alt="art"><span class="cap">art：绘画/3D/插画档，笔触和风格词能落地</span></div>
</div>

几张单张放大看。第一张是这批里我最喜欢的一张——雪山日落骑马：

<div class="img-show"><img src="images/t2i_hero_street.webp" alt="雪山骑马"><span class="cap">1088×1920，30 秒。天空渐变、雪面反光层次、马毛的方向都成立；提示词里没写的两只飞鸟是模型自己加的</span></div>

这就是它的一个特点：**会自己加戏**。提示词只写了"骑黑马的女人，雪山日落"，它给你补了两只鸟、一道侧逆光、前景一枝松针。好处是画面完整度高，坏处是**批量出图时你没法精确控制构图**——想严格照 prompt 来，反而要把开关关掉、把提示词写死。

<div class="img-show"><img src="images/t2i_hero_fashion.webp" alt="灰棚时装"><span class="cap">1440×1440，22 秒。纯灰棚 + 墨绿吊带裙，属于"给个白底就能直接进详情页"的水平</span></div>

<div class="img-show"><img src="images/t2i_hero_scene.webp" alt="星空孔雀插画"><span class="cap">1440×1440。提示词是"风格化孔雀 + 星空"，它按插画逻辑重画了：线条、花纹、星芒都是矢量思维</span></div>

这组跑下来，我给它一句评价：**写实人像和风格化插画都能一次成型，不需要抽卡到十几张挑一张。** 我抽看的 48 张网格 + 单独放大的几张里，没有出现多手指、脸歪、四肢错乱这类硬崩——当然 640 张我没逐张放大，只能保证"抽样范围内很稳"。

---

## 实测二：中文版式——大标题稳，正文两行就崩

这是我最在意的一项，也是唯一一项我连续重跑了四次的地方。用例是一个"时尚杂志封面"：五张参考图（人脸、上衣、裤子、包、鞋）+ 一段要求排 40 多个汉字的提示词。

同一个提示词、同一套参考图的第二次运行长这样（两边的 noise seed 和 Magic Prompt seed **都是 42**，但第 1 次跑出来是纯白棚拍、第 2 次是深色背景——官方说"开着 Magic Prompt 同 seed 也不复现"，我这边实测确认了）：

<div class="img-show"><img src="images/mag_cover_a.webp" alt="杂志封面 A"><span class="cap">第 2 次运行：刊名「优创志」、期号「2026年9月 总第128期」、竖排「封面故事」、主标题「破界而行」、副标题「她的多面人生」全部正确，位置也对</span></div>

乍看很完美。放大正文呢？

<div class="img-show"><img src="images/zoom_text_compare.webp" alt="正文放大对比"><span class="cap">上：第 2 次运行；下：第 4 次运行。同一段提示词，一个把「镜头」写成「锋头」、把「未来边界」写成「未来之界」，另一个直接糊成「镜头前欢吡前，蟓昧后」</span></div>

具体错在哪：

- **上（第 2 次）**：`她从不被定义。` 正确；后面 `镜头前` 写成了 **`锋头前`**，`镜头后` 也写成 `锋头后`；小标题 `未来边界` 写成 **`未来之界`**。其它全对，包括标点和换行位置。
- **下（第 4 次）**：前段是 `镜头前，她是冷艳的；镜头；镜头后她是自由的，创每一次自我更新。`——多了一个"镜头；"、把"每"写成"创"；下面那段直接变成 `镜头前欢吡前，蟓昧后，她君辉自的`。

<div class="img-show"><img src="images/mag_cover_b.webp" alt="杂志封面 B"><span class="cap">第 4 次运行：版式、光影、人物都没问题，只有正文段落烂了。这类"整体很好、局部崩字"的失败最难自动发现</span></div>

<div class="warn-box"><p><strong>规律很清楚：</strong>字号越大、字数越少，越准（4~8 个字的标题基本 100% 正确，含"破界而行"这种成语）；字号一小、段落一长，就开始同音替换（镜头→锋头）、近形替换（边→之）、以及短句复读。**这不是随机的，是"按字形渲染"和"按语义续写"两套机制打架。**</p></div>

所以结论不是"它能排版"，而是：

1. **海报主标题、包装上的短句、杂志刊名**——可以直接用，我 4 次里 4 次标题都对；
2. **正文段落、长句、多语言混排**——不要指望。4 次里只有 1 次正文全对，其余 3 次分别在 20~40 字处崩（错 2 字到整段烂）；
3. 想要既能看又不出错的平面稿：**让 4.6 出画面和版式，文字层自己用文本工具重排**。它给的是"设计稿底图"，不是"成品 PDF"。

---

## 实测三：图像编辑——15 秒改背景，人没动

编辑模板测的是最典型的需求：**换背景，保留主体**。输入是一张 1360×768 的棚拍人像，提示词"背景换成温暖的书店，光线跟着调整，保留人物、脸、头发、皮肤质感和构图"。

<div class="img-show"><img src="images/pair_edit_bg.webp" alt="编辑前后"><span class="cap">左：原图（灰背景棚拍）；右：Ideogram 4.6 编辑结果。背景整体换成木书架 + 暖光，头发边缘、毛衣纹理、脸型几乎逐像素保留</span></div>

| 指标 | 数值 |
|---|---|
| 输入尺寸 | 1360×768 |
| 耗时 | **15.3 秒**（含 Magic Prompt 一次改写） |
| 采样 | 12 步，输出沿用源图分辨率 |
| Snapback | `change_threshold 15 / blur 8 / feather 60`，shade match 开 |

关键在于链路里的三处设计，缺一处效果就变味：

1. 源图先 `ResizeImageMaskNode` 拉伸到 32 的倍数（**不裁切**），否则参考潜变量对不齐；
2. `ReferenceMultiLatent` 必须接上 VAE，**不接 VAE 时参考图会被静默忽略**——图还是会出，只是"没参考"；
3. 采样完走一遍 `Ideogram46Snapback`：把"模糊后平均 RGB 差异小于 15 级"的像素直接换回原图。

第三点就是它宣称的"多轮编辑不漂移"的底层机制：**它不保证生成时像素一致，而是事后把没改的地方"糊"回原图**。实测确实有效——人物脸部、发丝、毛衣编织纹理都是原图数据，不是重新画的。副作用是：**如果你想改的正是"皮肤质感""发丝细节"这类细微区域，Snapback 会把你改的东西又贴回去**，得把 `change_threshold` 调低或者给 mask。

---

## 实测四：五图融合，和 Qwen-Image-2.1 打平手？

最后一组是对照实验。我拿同一批参考图、同一段提示词，分别用 **Qwen-Image-2.1**（原来的链路）和 **Ideogram 4.6**（5 路 `ReferenceMultiLatent` + Magic Prompt 读图）跑一遍。

### ① 杂志封面：4.6 赢在排版

<div class="img-show"><img src="images/pair_magazine.webp" alt="杂志封面 A/B"><span class="cap">左：Qwen-Image-2.1；右：Ideogram 4.6。左边主标题「破界而行」被人物压住、右端被裁，正文有「她从不被磎定人」这种乱码；右边版式干净，字号层级清楚</span></div>

Qwen 那版的问题很典型：**文字位置和人物争空间**，标题叠在人物身上、右侧出血；正文出现了"磎定人"这种字库外的字。4.6 的版式像有人在排版——左边竖排栏目、主标题压顶、三组小标题分列、页脚摄影信息对齐。

代价是**构图更"规矩"**：4.6 把机位收成了影棚标准正面、背景换成深色幕布，人物坐得板正；Qwen 那版是更松的斜侧光、人物位置更随意，更像抓拍。这不算错，是审美取向差异。

### ② 五件套街拍：打平

<div class="img-show"><img src="images/pair_street.webp" alt="五件套街拍 A/B"><span class="cap">左：Qwen-Image-2.1（纽约风街道）；右：Ideogram 4.6（现代广场）。外套、亮片内搭、拼色裤、银色包、幻彩高跟五件全部还原</span></div>

这一组两家都能把五件单品准确穿到同一个人身上，光影统一、没有拼接感。**4.6 的服装褶皱和材质更"实"，Qwen 的人物姿态更自然。** 背景是各自自由发挥——提示词只写了"上海街头"，4.6 给了一栋玻璃幕墙写字楼，Qwen 给了老纽约街道。

### ③ 单品提取：Qwen 保住透明通道，4.6 丢了

<div class="img-show"><img src="images/pair_product_24.webp" alt="外套提取 A/B"><span class="cap">左：Qwen-Image-2.1（棋盘格 = 透明底，可直接叠到任何背景）；右：Ideogram 4.6（不透明浅灰摄影棚底）。两者版型、S/H 刺绣、袖标都在，4.6 的袖子更鼓一点、留白更多</span></div>

<div class="img-show"><img src="images/pair_product_23.webp" alt="裤子提取 A/B"><span class="cap">同一条工装裤：4.6 把链条、口袋、水洗纹理都还原了，但同样是"摄影棚底"而不是透明底</span></div>

<div class="warn-box"><p><strong>这条必须记下来：</strong>4.6 的 VAE 输出是 RGB，<strong>没有任何 alpha 通道</strong>。做商品抠图、要叠到底图上的场景，4.6 这条链路得再挂一个抠图节点（RMBG / BiRefNet），否则你拿到的是"带背景的棚拍图"。Qwen-Image-2.1 那边是原生 RGBA 输出。</p></div>

### 三家对比小结

| 维度 | Ideogram 4.6 | Qwen-Image-2.1 |
|---|---|---|
| 单张耗时（1088×1920，五参考） | 36~42 秒（本次实测） | 未在同一口径下计时 |
| 中文标题/版式 | **明显更好**，标题几乎不错字 | 会被人物压住、出现乱码字 |
| 正文长段落 | 20 字以上开始错 | 同样不可靠 |
| 多参考一致性 | 五件单品全对 | 五件单品全对 |
| 透明通道 | **无**（RGB） | **有**（RGBA） |
| 画布 | 跟随**第一张参考图**尺寸 | 可自由指定 |
| 人物自然度 | 略僵、偏"棚拍" | 更松弛 |

---

## 性能数据：2MP 十二步 8 秒，整条链路 30 秒

| 指标 | 数值 |
|---|---|
| 文本编码器常驻 | **8916 MB**（368 个 patch 挂载） |
| DiT 常驻 | **9142 MB** |
| VAE 常驻 | 160 MB |
| 显存总占用 | 24G 卡全程未 OOM，走 `async weight offloading`（2 streams）自动换页 |
| 12 步采样 | **7~8 秒**（2MP，1.3~1.6 it/s） |
| Magic Prompt | 约 20 秒（用整条链路的 30 秒减去采样与编解码倒推） |
| 全链路文生图 | 22~38 秒 |
| 单图编辑 | 15 秒（1360×768） |
| 五图融合 | 36~42 秒 |
| 640 张批量 | ≈5.3 小时净生成（640 × 29.7 秒），平均 29.7 秒/张 |

几点踩过的实际感受：

- **瓶颈不在采样，在提示词重写**。想快就关掉 Magic Prompt 开关，能省掉 2/3 时间；
- **首次请求会加载 8.9GB 文本编码器**，第一张明显慢（我批量里最长的一张 56 秒就是这么来的），之后稳定在 30 秒；
- **sage attention 用不上**（head_dim 256），实际走的是 PyTorch attention，所以别指望它有 turbo 档那种秒出速度；
- **VAE 是 Flux2 那份**（0.32GB），解码很快，不是瓶颈。

---

## 优点与不足

### 优点

| 优点 | 说明 |
|---|---|
| **中文标题几乎不写错** | 4 次运行、4 次标题全对，含成语、竖排、期号数字 |
| **版式有"人排过"的感觉** | 字号层级、留白、页脚信息分栏都对 |
| **编辑只改该改的** | Snapback 把未改区域换回原图，人物像素级保留 |
| **一个模型两件事** | 文生图和编辑同权重，不用切模型，显存不用来回腾 |
| **多参考融合** | 5 张参考图同时进条件，五件单品全还原 |
| **24G 卡能跑** | int8 组合 18.7GB，靠 async offload 稳住 |
| **2MP 十二步** | 采样 8 秒，比同类编辑模型轻 |
| **ComfyUI 原生支持** | 0.48.0 内置节点，不用装第三方插件 |

### 不足

| 不足 | 说明 |
|---|---|
| **正文长段落必错** | 同音替换（镜头→锋头）、近形替换（边界→之界）、短句复读 |
| **无 alpha 通道** | VAE 输出 RGB，商品抠图要额外挂抠图节点 |
| **画布跟参考图走** | 多图融合时输出尺寸由第一张参考图决定，不能自由指定 |
| **同 seed 也不复现** | 开着 Magic Prompt，42/42 两次结果完全不同（官方也这么说） |
| **会自己加戏** | 提示词没写的鸟、光斑、装饰会自动补，严格构图要关开关 |
| **sage attention 不生效** | head_dim 256 不支持，每步刷一行报错日志 |
| **许可限制** | 非商用权重，年收 >100 万美元或对外提供 API 都不行 |
| **重跑方差大** | 同一提示词 4 次：两次正文全对（其中一次错 2 个字）、两次崩字，换 seed 就换一种错法 |

---

## 给你的建议

| 场景 | 建议 |
|---|---|
| **海报主标题 / 包装短句 / 杂志刊名** | **首选**。8 字以内基本不会错，直接出图 |
| **正文段落 / 长文案 / 多语言混排** | **别指望**。让它出版式底图，文字层自己重排 |
| **换背景、换光线、局部改物件** | 好用。记住接 VAE、对齐 32 像素、留着 Snapback |
| **多图换装 / 融合主体** | 好用，但画布尺寸跟第一张参考图走 |
| **商品抠图** | 要透明底就用 Qwen 那条链路；用 4.6 得补一个 RMBG |
| **批量出图（几百张）** | 可以，30 秒/张；但关掉 Magic Prompt 能省 2/3 时间 |
| **要严格按提示词构图** | 关掉 Magic Prompt，用你自己的结构化 JSON caption |
| **商业项目** | 先算营收线和用途，API 转售明确不允许 |

---

## 总结：它把"排版"这一环补上了，但只补了一半

回到开头的问题：**它能不能替代"海报文字靠人排、编辑靠蒙版"？**

> **编辑这一环，能。** 15 秒换背景、Snapback 保住人物像素、五张参考图融合，这套流程已经能进生产线，比"手画蒙版 + img2img"快一个数量级。
> **排版这一环，只补了"标题"那一半。** 4 次运行标题全对，版式像人排的；但正文段落经常崩字，而且错得很有规律——同音、近形、复读。

640 张文生图 + 4 次封面 + 1 次编辑 + 3 组 A/B 打下来，我对它的定位很清楚：

**它不是"排版工具"，是"设计稿生成器"。** 你给它参考图和一段描述，它给你一张有版式、有层级、标题正确的底图；剩下的正文、价格、条码、联系方式，还是得回到文本工具里排。这不丢人——把"构图和光影"和"字形排版"拆开看，它已经把难的那一半做完了。

另外一个被低估的点：**它的编辑是"加法"而不是"重画"。** Snapback 的思路很土——算差异、把没变的贴回去——但效果比一堆"扩散模型自动保持一致性"的玄学可靠得多。代价也明确：你要改的如果是细微质感，它会把你改的贴回去。

至于要不要换掉现有的 Qwen 链路：**排版和文字的场景值得换，商品抠图和需要自由画布的场景别换。** 两条链路并存，反而是现在最舒服的用法——4.6 出画面和版式，Qwen 出透明底和自由尺寸。

---

## 参考资料

- [ComfyUI 官方教程：Ideogram 4.6 文生图与图像编辑](https://docs.comfy.org/zh/tutorials/image/ideogram/ideogram-4-6) — 参数、节点、Snapback 说明
- [ideogram-ai/Ideogram-4.6-dev-Comfy](https://modelscope.cn/models/ideogram-ai/Ideogram-4.6-dev-Comfy) — ModelScope 镜像（HF 为 gated 原仓）
- [Comfy-Org/workflow_templates](https://github.com/Comfy-Org/workflow_templates/blob/main/templates/image_ideogram_4_6_text_to_image.json) — 官方文生图 / 图像编辑模板
- [Ideogram 4.6 Non-Commercial License](https://huggingface.co/ideogram-ai/Ideogram-4.6-dev-Comfy/blob/main/model_licenses/LICENSE-IDEOGRAM-4-6-NON-COMMERCIAL) — 使用范围
- 本地脚本：`t2i_batch.py`（批量文生图）、`run_ideogram_multi.py`（多参考融合）、`classify2.py`（提示词分类）、`migrate_categories.py`（归档重编号）
- 产物目录：`img/ideogram_4.6_dev_t2i/{category}/`、`img/ideogram_4.6_dev_edit/`