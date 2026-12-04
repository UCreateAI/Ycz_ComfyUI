# Qwen-Image-2.1-Turbo 实测

> ComfyUI 官方支持的最新模型 **Qwen-Image-2.1-Turbo**——8 步蒸馏、CFG=1、原生 2K，6.76GB 的 int8 量化版，一块 24G 显存的 4090D 轻松拿捏。我把它接进自己的 AI 平台，跑了 **12 个测试用例 12/12 全通过**：**1K 出图 4 秒一张、2K 只要 16 秒、「老王川菜馆」五个书法字一字不差、教育信息图 5 组中文全部正确**。这篇把接入过程、踩坑记录、实测数据全部摊开给你看。

---

## 写在前面：为什么我要第一时间折腾这个模型？

先说说我的图片模型使用现状：

1. **文字渲染一直是痛**——公众号封面图、知识海报这类"图里必须带字"的活，FLUX/SDXL 出的字基本靠玄学，中文更是重灾区
2. **之前用 FLUX.3 Klein 补位**——5.4GB 的轻量编辑神器，但中文文字还是不行（实测乱码）
3. **看到 Qwen-Image-2.1-Turbo 发布**——8 步出图、文本编码器升级到 Qwen3-VL，官方直接把"加速版"做进了 checkpoint

**第一反应就是：中文文字渲染 + 4 秒出图，这个组合必须搞进我的平台。**

---

## Qwen-Image-2.1-Turbo 是什么？

一句话：**Qwen-Image-2.1 的官方加速版**。架构不变（7B transformer），但把采样调度"蒸馏"进了模型：

| | 基础版 2.1 | Turbo 版 |
|------|------|------|
| **去噪步数** | 40-50 步 | **8 步** |
| **CFG** | 2.5 | **1（单路推理）** |
| **采样调度** | euler/simple 动态算 | **checkpoint 内置固定 sigmas** |
| **文本编码器** | Qwen2.5-VL 7B | **Qwen3-VL 8B** |
| **1K 实测时延** | ~25s（估算） | **4s** |

模型清单（从官方模板里挖出来的）：

| 角色 | 文件 | 大小 |
|------|------|------|
| **diffusion 模型** | qwen_image_2.1_turbo_int8_convrot.safetensors | 6.76 GB |
| **文本编码器** | qwen3vl_8b_int8_convrot.safetensors | 8.71 GB（我本地已有） |
| **VAE** | qwen_image_2.1_vae_bf16.safetensors | 644 MB（已有） |

模型仓库：
- https://hf-mirror.com/Comfy-Org/Qwen-Image-2.1
- https://hf-mirror.com/Qwen/Qwen-Image-2.1-Turbo

> **注意别踩坑**：本地已有的 `qwen_image_2.1_int8_convrot.safetensors` 是**基础版**（非 Turbo），文件名就多 `turbo` 三个字母，但采样调度完全不同，不可混用。

---

## 实战：更新 ComfyUI + 下载模型

### 第一步：确认 ComfyUI 版本

```
git -C F:\Programs\ComfyUI_windows_portable\ComfyUI pull --ff-only origin master
# → Already up to date. 5a665890（0.41.0）
```

> **说人话就是**：master 源码已经内置了 `TextEncodeQwenImage21` 和 `QwenImage21Cache` 两个新节点——**不需要装任何插件**，ComfyUI 够新就行。

### 第二步：下载 Turbo 模型

6.76GB，用 hf-mirror 断点续传：

```bash
curl.exe -L -C - -o qwen_image_2.1_turbo_int8_convrot.safetensors ^
  "https://hf-mirror.com/Comfy-Org/Qwen-Image-2.1/resolve/main/diffusion_models/qwen_image_2.1_turbo_int8_convrot.safetensors"
```

`-C -` 是断点续传，中途断了接着跑。

### 第三步：搞清官方 workflow 的三个坑

从官方模板 `image_qwen_image_2_1_turbo_t2i.json` 提取参数时，我踩了三个坑，全都记在这了：

**坑 1：不能用 KSampler**

Turbo 的采样调度是 checkpoint 自带的一串固定 sigmas，必须用 `ManualSigmas + SamplerCustomAdvanced` 组合：

```
ManualSigmas: "1.0, 0.978453, 0.95418, 0.926626, 0.89508, 0.845148, 0.704534, 0.414568, 0"
```

官方 README 原话："Setting num_inference_steps alone does not override it"——**你传 steps=8 没用，步数由这串数字的个数决定**（9 个数 = 8 步）。

**坑 2：字段名全变了**

老模板提示词字段叫 `text`、种子字段叫 `seed`；新模板 `TextEncodeQwenImage21` 用 `prompt`、`RandomNoise` 用 `noise_seed`。字段覆盖错了，轻则提示词不生效，重则**种子固定、每张图都一样**。

**坑 3：cfg 必须是 1**

蒸馏模型只认 CFG=1。这时候负面提示词**数学上就不参与计算**——写了也白写。这是唯一的功能取舍，但对我们的场景影响极小（提示词扩写本来就是正向增强路线）。

---

## 接入我的 AI 平台：菜谱 + 一行字

我的平台把 ComfyUI 能力封装成了"点菜系统"：LLM 工具调用是菜单，AWE 调度器管厨房（哪个灶台空着、显存够不够），工作流模板就是菜谱。

**接新模型 = 一本新菜谱 + 菜单上的一行字。**

### 新菜谱：`qwen_image_21_turbo_api.json`

把官方 UI 模板"压平"成 ComfyUI `/prompt` API 格式，节点图长这样：

```
UNETLoader → QwenImage21Cache(auto) → CFGGuider(cfg=1) → SamplerCustomAdvanced → VAEDecode → SaveImage
CLIPLoader(qwen3vl_8b) → TextEncodeQwenImage21（正/负提示词一节点双出）
ManualSigmas(官方 8 步调度) ↗
```

顺手砍掉了官方模板里的 Qwen3.5 prompt enhancer 子图——平台自身有提示词扩写，职责重复。

### 菜单上的一行字

`smart-chat-service.ts` 的模型配置表加一项：

```ts
qwen21turbo: {
  template: 'qwen_image_21_turbo_api.json',
  promptNode: '4', promptField: 'prompt',   // 新字段名！
  latentNode: '5',
  seedNode: '6', seedField: 'noise_seed',   // 种子在 RandomNoise 上
  fixedSteps: true,                          // 步数由 ManualSigmas 固定
}
```

**心智模型**：这个对象回答的是"你的模板和标准模板（text/seed/steps 三件套）哪里不一样"。字段一样就不写，不一样才写。旧模型全走默认值，一行没动、天然兼容。

---

## 实测一：英文海报——官方同款考题

环境搭好，先用prompt 测文字渲染：

> "A poster with the text QWEN 2.1 TURBO in bold white letters on black background..."
![QWEN 2.1 TURBO 海报](images/img_00015_.webp)

**两行大字精准，字距/行距/大小写全对**，连 "2.1" 里那个"."都渲染成了清晰的方点。底部的 halftone 半调拼贴、risograph 印刷质感也完全按 prompt 执行。

**第一感受：这就是官方拿来当封面的水平，不是摆拍。**

## 实测二：中文招牌——「老王川菜馆」五个字全对

重头戏来了。中文招牌是文生图的老大难，我直接上书法字：

> "一家中式餐馆的木质招牌，上面写着"老王川菜馆"五个红色大字，金色边框，红灯笼挂在两侧，写实摄影风格"

![老王川菜馆招牌](images/case_q21t_text_zh_menu.webp)

**五个字一字不差**。红漆描边的书法质感自然，「老」「王」「川」「菜」「馆」笔画完整无变形，金框、双红灯笼、瓦檐结构全部到位。

用 Florence2 视觉模型反推 caption 验证：*"black and gold signboard with Chinese characters written in red. Hanging from the roof are two red lanterns"*——与事实完全一致。

**对比一下：同场景 FLUX.3 Klein 出的是乱码，SDXL 更是"鬼画符"。这就是 Qwen3-VL 文本编码器带来的代差。**

## 实测三：教育信息图——文字 + 排版双全对

更狠的测试：结构化排版 + 多段中文。

> "一张竖版教育信息图海报，主题"光合作用"，中间三个步骤框分别写着"吸收阳光""吸收水分""释放氧气"，底部一个总结框写着"植物的能量工厂"，手绘课堂笔记风格"

![光合作用信息图](images/case_q21t_infographic_zh.webp)

**全部 5 组文字零错误**，而且**版式结构被完整理解**：三个步骤框 + 箭头流程 + 底部总结框，位置全对。

此前用 SDXL 生成同类图，文字必乱码、版式靠运气。**这张图可以直接拿去当公众号配图，不用改一个字。**

## 实测四：水墨江南——中文语义的"留白"

测试中文意境类词汇的表达力：

> "中国风淡水墨画，一座山下的小村庄，薄雾缭绕，一位老人牵着牛走在石板路上，留白构图"

![水墨江南](images/case_q21t_zh_ink_village.webp)

**全要素正确**：上 1/3 大面积留白（"留白构图"被精准理解）、薄雾的层次感、老人牵牛的细节、徽派民居——水墨质感地道。

"留白构图"这种抽象概念，其他模型基本理解为"画面空一点"，qwen21turbo 是真的懂**中国画式留白**。中文 prompt 不需要"翻译成英文再想"，语义损耗最小。

---

## 实测五：性能三连——2K、显存、批量

### 2K 原生输出：16 秒

![2K 老渔民人像](images/case_q21t_portrait_2k.webp)

2048×2048 原生 2K，**16.1 秒**。老渔民的皮肤纹理、皱纹、胡茬细节全在——这是 4M 像素直出，不是放大。

### 时延与像素的完美线性（本文最值钱的数据）

```
像素数      时延      每百万像素耗时
1.05M  →   4.0s      3.8 s/MP
2.25M  →   8.1s      3.6 s/MP
4.20M  →  16.1s      3.8 s/MP
```

**时延 ∝ 像素数，每百万像素约 3.7 秒**。你可以直接估算任意分辨率：

```
预计时延 ≈ 宽 × 高 ÷ 1,000,000 × 3.7 秒
```

比如 1920×1080 ≈ 7.7 秒。这个线性关系的工程意义：**调度器可以按分辨率精确预估任务时长**。

### 显存：全程稳定 16.08GB

整个测试过程（含 2K、1.5K、批量）显存纹丝不动停在 **16.08GB**（24G 卡），无一次 OOM。int8 量化版 6.76GB + 文本编码器 8.71GB + KV cache auto 模式，ComfyUI 的 offload 机制完全兜得住。

### 速度总表

| 场景 | 分辨率 | 时延 |
|------|------|------|
| 冷启动（首次加载模型） | 1024×1024 | 12.0s |
| 热态 | 1024×1024 | **4.0s** |
| 热态 | 1536×1536 | 8.1s |
| 热态 | 2048×2048 | 16.1s |
| 批量 ×4 | 768×768 | 8.1s |

---

## 实测六：RGBA 透明背景——能用但别指望替代抠图

官方模板提到一个玩法：prompt 前后加上固定话术就能出透明背景：

> "This is an RGBA format image with transparency. A single red ceramic coffee mug..."

![RGBA 红杯子](images/case_q21t_rgba_transparent.webp)

我用二进制读了 PNG 的 IHDR 头验证：**color_type=6，真 alpha 通道存在**（1024×1024）。预览图上的紫色是查看器对透明区的默认渲染。

**但是**：杯子轮廓有一圈浅色 halo，阴影区的透明度处理不干净。**结论：RGBA 模式"能用"，适合快速出预览素材；正式产品图还是走"生成 + remove_background"两步流程。**

## 实测七：回归测试——旧模型没被破坏

接新模型最怕什么？**把原来能跑的搞坏了。**

最后跑了一个回归对照：用 z_image_turbo 出一张图（走的是被我重构过的同一条代码链路）：

![回归对照：红苹果](images/case_q21t_regression_klein_smoke.webp)

✅ 通过。配置类型从"所有模板长一样"重构为"支持差异字段"，旧模型全走默认值——**向后兼容的最小改动**，这次用测试验证了。

---

## 12 个测试用例总表

测试项目落在 `F:\ProjectsAI\ai_projects_test\ai_test_qwen21turbo\`，**12/12 全通过**：

| 用例 | 内容 | 时延 | 结果 |
|------|------|------|------|
| 冒烟：雪夜小屋 | 基础连通 | 12.0s（冷启动） | ✅ |
| 英文海报 | QWEN 2.1 TURBO | 4.0s | ✅ 全对 |
| 中文招牌 | 老王川菜馆 | 4.0s | ✅ 五字全对 |
| 水墨江南 | 中文语义 | 4.0s | ✅ 留白正确 |
| 速度基准 | 赛博城市 | 4.0s | ✅ |
| 教育信息图 | 光合作用 | 4.1s | ✅ 5 组文字全对 |
| 2K 人像 | 老渔民 | 16.1s | ✅ 原生 2K |
| RGBA 透明 | 红杯子 | 4.1s | ✅ 真 alpha |
| 显存压力 | 1.5K 热气球 | 8.1s | ✅ 16GB 稳定 |
| 种子稳定性 | 电跑山道 | 4.1s | ✅ |
| 批量 ×4 | 火箭图标 | 8.1s | ✅ |
| 回归对照 | z_image 红苹果 | 16.1s | ✅ 兼容无破坏 |

---

## Qwen-Image-2.1-Turbo 全景评价

### 优点

| 优点 | 说明 |
|------|------|
| **中文文字渲染代差级** | 招牌五字全对、信息图排版全对，本地模型里没有对手 |
| **4 秒一张（1K 热态）** | 达到"对话内等待"体验阈值 |
| **原生 2K** | 16 秒直出 4M 像素，不靠放大 |
| **时延可预估** | 时延∝像素数，调度器可精确排期 |
| **无插件** | ComfyUI 0.41.0 master 原生支持 |
| **显存友好** | 全程 16GB，int8 量化画质无肉眼损失 |

### 不足

| 不足 | 说明 |
|------|------|
| **负面提示词失效** | CFG=1 的物理代价，negative 写了也白写 |
| **RGBA 边缘有 halo** | 透明背景能用，但替代不了专业抠图 |
| **16GB 显存门槛** | 比 Klein（10GB）高，12G 卡需要 offload 兜底 |
| **steps 不可调** | 调度焊死在 checkpoint 里，想改步数只能换 sigmas |
| **florence2 断言读不出中文** | 英文可自动校验，中文逐字校验还得靠 OCR |

---

## 给你的建议

如果你也想把它接进自己的工具链：

| 建议 | 说明 |
|------|------|
| **ComfyUI 先升到 master 最新** | 2.1 的节点是源码内置的，旧版本没有 |
| **下 int8 量化版就够** | 6.76GB vs bf16 13.25GB，画质差异肉眼不可辨 |
| **文字内容必须加引号** | `写着"老王川菜馆"`——引号内是待渲染文本，这是中文出字的关键 |
| **别用负面提示词** | CFG=1 下无效，文字错了换 seed 重跑 |
| **固定调度别乱动** | ManualSigmas 那串数字是官方调好的，改了就翻车 |
| **字段名对准** | prompt（不是 text）、noise_seed（不是 seed）、步数不可传 |

---

## 总结：中文文字渲染这块拼图，补上了

回到最开始的问题：**花一晚上接一个新模型，值不值？**

> 如果你的需求是**公众号封面图、知识海报、带字的营销图**——**值，而且是非接不可**。中文一字不差 + 4 秒一张 + 16GB 显存，这个组合目前本地模型里没有对手。
>
> 如果你的需求是**极致摄影质感的无字图**——**Klein 依然是首选**，两者是互补不是替代。

这次实测让我验证了一个判断：**文生图模型的竞争力，正在从"画得像不像"转向"听不听得懂 + 写不对字"**。Qwen-Image-2.1-Turbo 用 Qwen3-VL 文本编码器证明了：原生中文理解 + 精准文字渲染 + 蒸馏加速，三件事可以同时成立。

以前我觉得"本地模型出带字的图"还得再等两年，但现在我觉得，**对于内容创作这个场景，本地闭环的最后一块拼图已经到位了**。

**画得快不是目的，写对字、听得懂才是。**

---

## 参考资料

- 测试工程：`F:\ProjectsAI\ai_projects_test\ai_test_qwen21turbo\`（12 用例 + 数据 + 报告）
- ComfyUI 官方模板：`image_qwen_image_2_1_turbo_t2i.json`（workflow_templates 仓库）
- 模型下载：https://hf-mirror.com/Comfy-Org/Qwen-Image-2.1
- 平台接入：`config/comfy_templates/qwen_image_21_turbo_api.json` + `smart-chat-service.ts`
- ComfyUI 0.41.0 master @ 127.0.0.1:8188，RTX 4090D 24GB
