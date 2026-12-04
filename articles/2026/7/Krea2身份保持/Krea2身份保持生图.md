# Krea2 身份保持生图

> 24G 显存要同时跑 LLM 推理和 Krea2 身份保持生图？听起来不可能，但我的创作定制 agentic 工具做到了。本文将全流程讲解如何构建该定制agent

---

## 写在前面：我的创作定制 agentic 工具是什么？

先说结论：**创作定制 agentic 工具，就是把一些可变的流程按照自己的偏好自由组织起来，通过简单的一句话启动，自动按工具调用流程完成特定任务。**

不是通用 Agent，不是 ChatGPT 插件，而是完全贴合我个人工作方式的定制化创作工具。

我的配置：

```
本地 agentic 创作工具
├── LLM 推理: llama.cpp + Qwen3.6-27B-MTP-Q4_K_M (Vulkan 后端)
├── AI 绘画: ComfyUI + krea2_turbo / krea2_identity_edit
├── 显卡: RTX 4090D (24G 显存)
└── 内存: 64G
```

核心挑战：**把 Krea2 生图选项和上传图片身份保持生图模式和谐融入已有的agent流程中 **

---

## 为什么是定制 agentic 工具，而不是通用 Agent？

这个问题我也纠结过。

我用过 Hermes Agent 和它自带的 ComfyUI Skill，灵活，也能工作。甚至在 ComfyUI 没安装时，它还会尝试自动安装——很聪明，但有时聪明过头了。

比如我的 ComfyUI 安装目录不是常规的，而且我忘了启动服务，它就会尝试安装，白白浪费时间。对于通用 Agent 来说，这种处理方式没问题（一切按 Hermes 的偏好来就好），但**效率肯定不如特定的 agentic 工具高**——通用 Agent 附带了太多 context、系统提示词和工具信息，每次调用都带着沉重的包袱。

| 方式 | 优势 | 劣势 |
|------|------|------|
| **通用 Agent (Hermes)** | 灵活，能探索未知流程 | 附带太多 context，效率低，有时"聪明过头" |
| **特定 agentic 工具** | 流程固定，效率高，贴合个人偏好 | 不够灵活，需要自己维护 |
| **脚本/编程** | 效率最高 | 开发成本高，不够智能 |

我的选择是**混合模式**：

- **探索性问题** → 用通用 Agent（Hermes），让它帮我摸索流程
- **代码生成** → 用 OpenCode，AI 辅助编程
- **创作类任务** → 用自己的 agentic 工具：交互式生成文章、润色、排版、生成图片、修改图片、生成视频等
- **复杂流程** → 脚本或编程实现（AI 辅助）
- **测试验证** → ComfyUI 节点工作流，用来测试生成图片和视频

> **思维目标比工具更重要。** 工具只是手段，关键是明确你想要什么。

---

## 我的 agentic 工具界面

文生图模式，调用 `krea2_turbo.json` 工作流：

![文生图界面](images/image-1.webp)

身份保持生图模式，调用 `krea2_identity_edit.json` 工作流：

![身份保持生图界面](images/image-3.webp)

---

## 集成之路：从 ComfyUI 导出到 agentic 工具

### 第一步：在 ComfyUI 中导出 API 工作流

我在 ComfyUI 中配置好 Krea2 Turbo 的工作流，然后导出为 API 格式的 JSON 文件，命名为 `krea2_turbo.json`。

![ComfyUI 导出 API](images/image.webp)

同样地，身份保持生图的工作流导出为 `krea2_identity_edit.json`。

### 第二步：用 OpenCode 迭代集成

把 JSON 模板放到 `ai_platform/config/comfy_templates/` 目录下，然后在 OpenCode 里输入指令：

```
ai_platform\config\comfy_templates\krea2_turbo.json 现在生成图片主要用的是 zimage，
添加 krea2_turbo，生成无用户上传图片时固定让用户选择生成的方式：zimage / krea2_turbo 等。
```

这其实是一种**偏好固化**——我希望把这些选择固定到我的工具流程逻辑里，而不是每次都让 LLM 重新决定。

同理，把 `krea2_identity_edit.json` 也集成进去。

经过反复用 OpenCode 提问和迭代（需要和我之前的流程融合，体验保持一致），最终形成了完整的实现。

---

## 架构拆解：三层实现

### 第一层：工具注册

`config/smart_chat/<scope>/tools_image.json` 定义了所有 ComfyUI 工具的 JSON Schema，注入 LLM 的 function calling 系统：

```
comfyui_draw:
  参数: prompt(必填), enriched_prompt, width(1024), height(1024),
        steps(8), batch_size(1), model(zimage/krea2_turbo/qwen)

comfyui_edit_image_krea2_identity:
  参数: prompt(必填), image(可选), steps(12), width(1088), height(1920),
        ref_boost(4), ref_boost_a(1), fit_mode(fit/crop)
```

### 第二层：后端执行

有两套并行的执行通道，核心逻辑一致，只是通信方式和 VRAM 管理策略略有差异：

| 通道 | 入口 | 函数 | 场景 |
|------|------|------|------|
| **Web 端** | `server.ts` | `executeWebComfyUI()` | 浏览器访问 |
| **桌面端** | `smart-chat-service.ts` | `runComfyUIWorkflow()` | Electron 桌面应用 |

执行流程：`switch-case 分发 → 模板选择 → 参数覆写 → 上传图片 → POST /prompt → 轮询 /history → 下载结果`

### 第三层：前端渲染

`SmartChatPage.vue / SubagentChatPage.vue` 检测到 `meta.type === 'comfyui_image'` 时，渲染图片预览组件。

---

## comfyui_draw：文生图是怎么工作的

### 设计思想

用户用文字描述想要的画面，AI 调用 ComfyUI 执行预定义的工作流生成图片。核心模式：**模板化工作流 + 参数运行时覆写**。

### 执行流程

```
用户输入 "画一只猫"
  → LLM 调用 comfyui_draw({ prompt: "画一只猫", model: "krea2_turbo" })
  → executeWebComfyUI / runComfyUIWorkflow
  
  ① 检查 ComfyUI 服务器 (GET /)
  ② 根据 model 参数选择模板:
     - zimage      → z_image_turbo_api.json
     - krea2_turbo → krea2_turbo.json
     - qwen        → qwen_image_api.json
  ③ 应用 overrides (覆写模板中指定节点的字段):
     - prompt 节点的 text → enriched_prompt
     - latent 节点的 width/height/batch_size
     - sampler 节点的 steps/seed
  ④ 发送工作流 → POST /prompt
  ⑤ 轮询结果 → GET /history/{prompt_id} (超时 240s)
  ⑥ 下载文件 → GET /view?filename=...
  ⑦ 返回结果
```

### 模型配置映射

```typescript
const modelConfigs = {
  zimage:      { template: 'z_image_turbo_api.json', promptNode: '6',  latentNode: '13', samplerNode: '3' },
  krea2_turbo: { template: 'krea2_turbo.json',       promptNode: '8',  latentNode: '10', samplerNode: '9' },
  qwen:        { template: 'qwen_image_api.json',    promptNode: '6',  latentNode: '58', samplerNode: '3' },
}
```

三种模型，三套模板，通过 `model` 参数切换，互不干扰。

---

## comfyui_edit_image_krea2_identity：身份保持生图

### 设计思想

在保持人物身份特征（人脸、体型等）不变的前提下，根据文字描述修改图片的其他元素（背景、服装、发型、风格等）。

**核心创新**：将参考图片同时作为 grounding signal 和 source latent，通过 Krea2 Identity Edit 的自定义节点实现身份保持的编辑。

### 重要约束

> **禁止直接调用此工具。** 必须先通过 `question` 工具让用户选择"普通修图"还是"身份保持生图"，用户选择后才能调用对应工具。

这是 agentic 工具的一个设计细节——不让 LLM 自作主张，而是把选择权交给用户。

### 执行流程

```
用户上传图片 + "让我穿红色衣服"
  → question 工具让用户选择模式
  → 用户选择 "身份保持生图"
  → LLM 调用 comfyui_edit_image_krea2_identity({ prompt: "让我穿红色衣服" })
  
  ① 图片获取 (优先级):
     1. session 最后一条消息中的 "图片路径:"
     2. args.image 参数
     3. session 中上一次上传的图片
  
  ② 上传图片到 ComfyUI:
     - multipart/form-data → POST /upload/image
     - 覆写节点 72 (LoadImage) 的 image 字段
  
  ③ 使用模板 krea2_identity_edit.json
  ④ 应用 overrides:
     - 节点 84 (Krea2EditGroundedEncode) 的 prompt → 用户修改描述
     - 节点 53 (KSampler) 的 seed/steps
     - 可选: ref_boost, ref_boost_a, fit_mode → 节点 79
  ⑤ 执行 ComfyUI 工作流
  ⑥ 返回结果
```

---

### 关键自定义节点

| 节点 ID | 类型 | 作用 |
|---------|------|------|
| **79** | `Krea2EditModelPatch` | 将参考图片的 VAE latent 注入 UNet，实现身份保持。`ref_boost` 控制参考强度 |
| **84** | `Krea2EditGroundedEncode` | 将参考图片 + CLIP 文本编码结合，生成带空间 grounding 的 condition |
| **71** | `LoraLoaderModelOnly` | 加载 LoRA 权重，微调 UNet 行为适配身份保持 |

### 身份保持原理

1. **双重参考**：参考图片同时输入 `Krea2EditGroundedEncode`（作为 grounding signal）和 `Krea2EditModelPatch`（作为 source latent）
2. **LoRA 微调**：专用 LoRA 权重调整 UNet 的行为，使其在采样时倾向于保持输入图的人物特征
3. **低 CFG**：`cfg=1`（turbo 模型特性，依赖模型自身理解）
4. **空负向**：负向 prompt 为空，不额外约束生成

---

## 24G 显存怎么同时跑 LLM 和 AI 绘画？

这是我最关心的问题，也是整个方案能否落地的关键。

答案很简单：**互斥执行，动态卸载。**

两种工具在执行前都会先卸载 llama.cpp 模型以释放 VRAM 供 ComfyUI 使用：

```typescript
// Web 端
if (comfySettings.llamaApiUrl) {
  await unloadLlamaModels(comfySettings.llamaApiUrl)
}

// 桌面端
await unloadLlamaModels("http://127.0.0.1:8080/")
```

执行完成后标记 ComfyUI 模型占用 VRAM，下次调用 llama.cpp 前再做清理。

流程如下：

```
用户对话 → LLM 推理 (llama.cpp 占用 VRAM)
  ↓
用户要求画图 → 卸载 llama.cpp 模型 (释放 VRAM)
  ↓
ComfyUI 加载模型 → 执行绘画工作流 (ComfyUI 占用 VRAM)
  ↓
绘画完成 → 标记 ComfyUI 占用 VRAM
  ↓
用户继续对话 → 卸载 ComfyUI 模型 → 加载 llama.cpp (llama.cpp 重新占用 VRAM)
```

**互斥但不冲突**，因为 LLM 推理和 AI 绘画不会同时发生——用户要么在对话，要么在等图片生成。

---

## 效果展示

### Krea2 Turbo 文生图：融合艺术风格

我在工具里输入了一段有趣的指令，让 Krea2 Turbo 从 100 多位艺术家名单中随机选取不同风格进行融合，生成 100 张图片：

| | | |
|---|---|---|
| ![融合风格 1](images/img__00152_.webp) | ![融合风格 2](images/img__00072_.webp) | ![融合风格 3](images/img__00071_.webp) |
| ![融合风格 4](images/img__00177_.webp) | ![融合风格 5](images/img__00212_.webp) | ![融合风格 6](images/img__00173_.webp) |
| ![融合风格 7](images/img__00267_.webp) | ![融合风格 8](images/img__00286_.webp) | ![融合风格 9](images/img__00188_.webp) |

### Krea2 Identity Edit：同一人脸，多种风格

上传一张图片后，利用身份保持生图功能，生成同一人物的不同风格变体：

| | | | | |
|---|---|---|---|---|
| ![身份保持 1](images/img_00416_.webp) | ![身份保持 2](images/img_00365_.webp) | ![身份保持 3](images/img_00368_.webp) | ![身份保持 4](images/img_00438_.webp) | ![身份保持 5](images/img_00460_.webp) |
| ![身份保持 6](images/img_00385_.webp) | ![身份保持 7](images/img_00421_.webp) | ![身份保持 8](images/img_00354_.webp) | ![身份保持 9](images/img_00391_.webp) | ![身份保持 10](images/img_00436_.webp) |

---


---

## 总结

这次集成让我更加确信：**偏好、工作流、效率套路，都是重要的资产。**

适合我不一定适合其他人。我关注的是本地 agentic 闭环——这可能是个人信仰，也可能是资源限制，但理念、行动、工具配合，必须符合个人的生存工作方式。

> 写于 Krea2 生图功能稳定融入我的定制 agentic 工具之后。llama.cpp 在后台安静地跑着推理，ComfyUI 在需要时接管显存生成图片，两者互不干扰，配合默契。24G 显存，刚刚好。

---

## 参考资料

- [llama.cpp GitHub](https://github.com/ggml-org/llama.cpp) — Vulkan 后端
- [ComfyUI GitHub](https://github.com/comfyanonymous/ComfyUI) — 节点式 AI 绘画工作流
