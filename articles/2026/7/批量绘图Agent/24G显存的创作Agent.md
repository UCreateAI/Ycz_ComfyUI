# 24G 显存的创作 Agent


---

## 写在前面：一个搞 Agent 创作的"烦恼"

最近我一直在折腾定制化的 Agent 创作工具，需要同时跑 LLM（llama.cpp）和 AI 绘画（ComfyUI）。

我的硬件配置是 RTX 4090D，24G 显存。

**听起来不错？但 24G 显存，只够同时跑一个"大家伙"。**

llama.cpp 加载 Qwen3.6 27B Q4_K_M 量化模型就占了 22G，ComfyUI 的 Krea2 画图模型也需要 20G 左右。两个根本不能共存。

之前我已经实现了一套显存切换方案：*24G 显存跑 llama.cpp + ComfyUI：卸载清理重载，8-21 秒切换*。

但问题在于，每次从生成文本切换到生成图片，都要走一遍这样的流程：

```
卸载 LLM 模型 → 释放显存 → 加载 ComfyUI 模型 → 画一张图
→ 卸载画图模型 → 重新加载 LLM → 生成下一张图的提示词
→ 再卸载 LLM → 再加载 ComfyUI → ...
```

来回切换一次，**8-21 秒**。画 3 张图要切换 6 次，画 10 张图要切换 20 次。

**画图数量一多，光是显存切换的等待时间，就要浪费好几分钟。**

这种体验，画一张图的时候还能忍。但当我想让 AI 帮我批量生成一组图片时——比如文章配图、分镜草图、产品图——来回切换的次数多到让我想砸键盘。

---

## 折腾之路：从"画一张切一次"到"想清楚再动手"

### 最初的方案：串行切换，能跑就行

之前的逻辑很简单——LLM 生成一个提示词，切显存画一张图，再切回来生成下一个提示词，再切显存画下一张……

```typescript
// 旧逻辑：画一张，切一次
for (const prompt of prompts) {
  unloadComfyuiModels()    // 卸载画图模型，切回 LLM
  const prompt = await callLLM(...)  // LLM 生成提示词
  unloadLlamaModels()      // 卸载 LLM，切给 ComfyUI
  await runComfyUIWorkflow(prompt)   // 画一张图
}
// N 张图 = 2N 次显存切换，每张图多等 30 秒
```

能用，但慢。慢到每次批量画图的时候，我都去泡了杯咖啡，回来还没画完。

### 问题的根源：提示词和画图被"耦合"了

后来我想通了一件事：**为什么一定要"生成一个提示词就画一张图"？**

LLM 不是能一次性把所有提示词都生成好吗？

```
❌ 旧流程：提示词1 → 画图1 → 提示词2 → 画图2 → 提示词3 → 画图3
✅ 新流程：提示词1+2+3 → 画图1 → 画图2 → 画图3
```

**把"想"和"做"分开**——LLM 先把所有提示词想好，然后 ComfyUI 一次性把所有图画完。中间只需要切换一次显存。

这个思路一旦想通，后面的改造就顺理成章了。

---

## 柳暗花明：Batch 批量生成的实现

### 核心改进：一次卸载，连续画图

新的流程非常清晰：

```
Step 1: LLM 一次性生成 N 个提示词（不需要切换显存）
Step 2: 卸载 LLM 模型，释放显存给 ComfyUI（切换 1 次）
Step 3: ComfyUI 连续画 N 张图（不需要切换显存）
Step 4: 画完，返回结果（不需要切换显存）
```

**N 张图，只需要 1 次显存切换。**

核心代码在 `smart-chat-service.ts:3917`：

```typescript
// LLM 模型已经卸载，显存全给 ComfyUI 了
// 现在一口气把 N 张图全画完
for (let pi = 0; pi < batchPrompts.length; pi++) {
  const result = await runComfyUIWorkflow(batchCfg.template, [...])
  // 等待完成、保存结果，然后画下一张
  // 注意：此时 llama.cpp 模型已经被卸载了，显存稳稳在 ComfyUI 手里
}
```

就这么一个简单的 `for` 循环，但效果立竿见影：

| 场景 | 旧方案（串行切换） | 新方案（批量生成） | 节省时间 |
|------|-------------------|-------------------|---------|
| **3 张图** | 6 次切换 ≈ 3 分钟 | 1 次切换 ≈ 8 秒 | **≈ 2 分 50 秒** |
| **5 张图** | 10 次切换 ≈ 5 分钟 | 1 次切换 ≈ 8 秒 | **≈ 4 分 50 秒** |
| **10 张图** | 20 次切换 ≈ 10 分钟 | 1 次切换 ≈ 8 秒 | **≈ 9 分 50 秒** |

那种感觉，就像你以前每次取一件快递都要跑一趟驿站，现在终于学会了"一次拿完"。

---

## 三个 Batch 工具：覆盖所有批量场景

改造完成后，我实现了三个 Batch 工具，覆盖了 AI 绘画的三大批量场景：

### 1. `comfyui_draw_batch` — 批量 AI 绘画

**最常用**。给 N 个提示词，生成 N 张图。

```json
{
  "name": "comfyui_draw_batch",
  "arguments": {
    "prompts": [
      "一只戴着墨镜的猫，赛博朋克风格",
      "一只穿西装的狗，商务风",
      "一只戴皇冠的兔子，童话风"
    ],
    "width": 1024,
    "height": 1024,
    "steps": 8,
    "model": "zimage"
  }
}
```

注册的工具描述如下（LLM 利用该信息决定是否调用）：

> 【批量AI绘画】一次性生成多张图片。接受 prompts 数组，逐个生成每张图片后统一返回。适合多镜头/分镜场景：先让 LLM 生成所有镜头的提示词数组，然后用此工具批量生成图片，所有图片生成完成后才继续对话。每个 prompt 独立生成一张图片。支持参数：model(模型: zimage/krea2_turbo/qwen, 默认zimage)。

支持三种模型：`zimage`（默认，速度快）、`krea2_turbo`（画质细腻）、`qwen`（通用）。每个模型对应不同的 ComfyUI 工作流模板，系统自动切换。

### 2. `comfyui_edit_image_krea2_identity_batch` — 批量身份保持修图

**这个很实用**。上传一张人物照片，用多种风格生成不同效果图，但人脸保持不变。

```json
{
  "name": "comfyui_edit_image_krea2_identity_batch",
  "arguments": {
    "prompts": [
      "赛博朋克风格，霓虹灯光",
      "水墨画风格，淡雅意境",
      "油画风格，厚重笔触"
    ],
    "image": "auto",
    "steps": 12
  }
}
```

注册的工具描述如下：

> 【AI批量身份保持修图】一次性使用 Krea2 Identity Edit 对同一个人物图片用多种风格进行修改。接受 prompts 数组（每个 prompt 是一种风格描述），以及一张身份参考图，逐张生成后统一返回。适合：需要保持人物身份特征（人脸不变），但用多种文字风格生成不同效果图的场景。

一张参考图 + N 种风格 = N 张风格化图片，人脸不变。做个人形象设计、虚拟试衣的时候特别好用。

### 3. `comfyui_edit_image_2_batch` — 批量双图编辑

**适合批量风格迁移**。每组两张参考图 + 一个修改描述，批量处理。

```json
{
  "name": "comfyui_edit_image_2_batch",
  "arguments": {
    "items": [
      { "prompt": "将图1内容用图2风格渲染", "image1": "path1", "image2": "path2" },
      { "prompt": "融合两张图的元素", "image1": "path3", "image2": "path4" }
    ]
  }
}
```

---

## 数据流：一张图从诞生到落盘的完整旅程

理解了 Batch 工具怎么用之后，我顺便把整个数据流也梳理了一遍。一张图从 LLM 的 Tool Call 到最终显示在聊天窗口里，要经过 7 个步骤：

```
Step 1: LLM 发起 Tool Call（Function Calling）
  ↓
Step 2: executeSmartChatTool() 路由到对应的 batch handler
  ↓
Step 3: 卸载 LLM 模型，释放显存
  ↓
Step 4: for 循环，每个 prompt 依次执行 ComfyUI 工作流
  ├── 加载 JSON 模板
  ├── 参数覆盖（prompt、尺寸、步数）
  ├── POST 到 ComfyUI 队列
  ├── WebSocket 监听完成（5s 超时后降级 HTTP 轮询）
  └── 下载生成的图片
  ↓
Step 5: 保存图片到两个位置
  ├── 日期归档：ai_gen/img/2026/07/23/image_xxx.png
  └── 会话存储：data/agent/general/img/{sessionId}/image_xxx.png
  ↓
Step 6: 生成缩略图 + 写入数据库（sc_images 表）
  ↓
Step 7: 返回结果给前端，渲染为图片网格
```

---

## VRAM 管理：24G 显存的"调度员"

整个方案能跑通，离不开 `vram-manager.ts` 这个"调度员"。它负责协调 LLM 和 ComfyUI 之间的显存分配：

```
vram-manager.ts
├── markComfyuiUsed()     → 标记 ComfyUI 模型已加载
├── ensureLlamaVram()     → 执行 LLM 推理前，清理 ComfyUI 显存
└── unloadLlamaModels()   → 执行 ComfyUI 前，释放 LLM 显存
```

每次执行 ComfyUI 前，系统会自动调用 `unloadLlamaModels()` 把 LLM 模型从显存中踢出去，确保 ComfyUI 有足够空间加载画图模型。

**Batch 模式的关键**：因为所有画图任务在一个 for 循环里连续执行，LLM 模型只需要卸载一次，画完 N 张图后也不需要重新加载——除非用户继续和 LLM 对话。

---

## 前端渲染：从数据到图片网格

后端生成的图片数据返回给前端后，`SmartChatPage.vue` 会检测 `meta.type === 'comfyui_image'`，然后渲染为图片网格：


---

![alt text](images/image-1.webp)

## 我的最终方案

```
批量图片生成系统
├── 触发方式：LLM Function Calling（3 种 Batch 工具）
├── 核心优化：LLM 先想好所有提示词 → 一次性切换显存 → 连续画图
├── 显存管理：vram-manager.ts 协调 LLM/ComfyUI 切换
├── 容错机制：单项失败不影响其他项，部分成功也返回
├── 存储策略：日期归档 + 会话存储，双重备份
└── 前端渲染：图片网格 + 分页 + 重新生成
```

简单总结：

| 问题 | 旧方案 | 新方案 |
|------|--------|--------|
| **N 张图切换 N 次显存** | 每张图等 30 秒 | N 张图只切换 1 次，省 90% 时间 |
| **提示词和画图耦合** | 生成一个画一个 | 先生成全部，再画全部 |
| **单项失败全盘重来** | 全部失败 | 部分成功也返回 |

---

## 给你的建议

如果你也在本地跑 LLM + ComfyUI，显存不够用，我的建议是：

| 建议 | 说明 |
|------|------|
| **把"想"和"做"分开** | LLM 先生成所有提示词，ComfyUI 再批量画图，中间只切换一次显存 |
| **不要并发** | Batch 里的图要串行画，避免显存竞争 |
| **容忍部分失败** | 10 张图画了 9 张也是胜利，不要一张失败就全盘重来 |
| **模板化工作流** | ComfyUI 工作流用 JSON 模板管理，新增模型只需加模板，不用改代码 |

---

## 关键设计决策回顾

1. **顺序执行而非并发**：每个 batch item 串行处理，避免 ComfyUI 队列竞争和显存不足
2. **模板化工作流**：ComfyUI 工作流以 JSON 模板形式管理，新增模型只需新增模板 + 配置
3. **LLM 驱动**：由 LLM 决定何时调用 batch 工具以及构造哪些参数，系统仅做执行和结果返回

---

这次改造让我学到了一个重要教训：**不要默认"生成一个就处理一个"是最优解**。在显存受限的本地 AI 场景下，**批量处理、减少切换**才是王道。有时候，多花点时间想清楚架构，能省下每天 10 分钟的等待时间。

> 写于批量生成稳定运行之后。ComfyUI 在后台安静地画着图，不再需要来回切换显存。世界很安静，出图速度也快了很多，这就是最好的结果。

---

*参考资料*

- [llama.cpp GitHub](https://github.com/ggml-org/llama.cpp) — 本地 LLM 推理
- [ComfyUI GitHub](https://github.com/comfyanonymous/ComfyUI) — 节点式 AI 绘画工作流
