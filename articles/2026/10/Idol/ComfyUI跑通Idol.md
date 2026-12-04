# ComfyUI 跑通 Idol

> Speridlabs 的 **Idol** 来了——单张图片直接生成 **3D 高斯泼溅（Gaussian Splat）**，ComfyUI 原生支持，不用装任何自定义节点。我把它装进了 master 最新版的 ComfyUI，用官方样例、写实人像、动漫角色跑了 **9 组测试全部通过**：全管线冷启动 **40.4 秒**（含 75 帧转台视频渲染），GLB 网格 **65 万顶点**，还顺手接进了 ai_platform 的 ComfyUI Prompt 流程，新增了 3D 输出通道。

---

## 写在前面：为什么我要折腾图生 3D？

先说说我的 3D 生成演变史：

1. **之前玩 3D 生成**——TRELLIS、Hunyuan3D 这类都试过，管线重、依赖多，出的是网格模型
2. **我的 print3d 打印闭环管线**——3D 模型是刚需输入，但"单图→可用 3D"这一步始终不够顺手
3. **最近看到 ComfyUI 原生接入 Idol**——第一反应就是：**图生 3D 这一步，可以正式收编进我的 ComfyUI 工具链了**

**高斯泼溅不是网格建模的替代品，而是"轻量 3D 资产"的新形态**：一个 `.spz` 文件只有几 MB，浏览器和游戏引擎都能直接渲染。

---

## Idol 是什么？和 TripoSplat 什么关系？

Idol 是 **Speridlabs** 出品的单图转 3D 模型，**微调自 TripoSplat**（Tripo 出品的图生高斯泼溅模型）。对 ComfyUI 用户来说有个巨大的好处：**它直接复用 TripoSplat 的原生节点和工作流**——TripoSplat 是今年 6 月进入 ComfyUI 核心的（comfy_extras/nodes_triposplat.py），架构级自动识别，换模型文件就能跑。

模型仓库地址：

- https://hf-mirror.com/speridlabs/idol （原始模型）
- https://hf-mirror.com/Comfy-Org/Idol （Comfy 官方重新打包）

### 需要的模型文件

| 文件 | 位置 | 体积 | 作用 |
|------|------|------|------|
| **idol_fp16.safetensors** | models/diffusion_models/ | 741 MB | 主干扩散模型（8192 token + 相机条件） |
| **idol_decoder_fp16.safetensors** | models/vae/ | 576 MB | 高斯解码器（octree 高斯泼溅输出） |
| **dino_v3_vit_h_bf16.safetensors** | models/clip_vision/ | 1.68 GB | DINOv3 ViT-H 图像编码器 |
| **flux2-vae.safetensors** | models/vae/ | 336 MB | 条件编码用 VAE（注意：不是解码用的） |
| **birefnet.safetensors** | models/background_removal/ | 424 MB | 抠图（可选，复杂背景必备） |

> **注意两个 VAE 的区别**：`flux2-vae` 负责把输入图编码成参考 latent 塞进条件里；`idol_decoder` 负责把采样结果解码成几十万个高斯点。工作流里是两个独立的 VAELoader，别搞混。

---

## 实战：把 Idol 装进 ComfyUI

### 第一步：更新 ComfyUI 到 master 最新

```bash
git -C ComfyUI pull
```

```
5f415e31 [Partner Nodes] feat(Pika): add Pika Soundtrack, SFX and Music nodes (#17328)
70bcb4e9 [Partner Nodes] feat(Pika): add Pika H3 Flex Video ...
```

启动后确认版本：

```
[INFO] Total VRAM 24564 MB, total RAM 65379 MB
[INFO] pytorch version: 2.13.0+cu132
[INFO] ComfyUI version: 0.44.0
[INFO] To see the GUI go to: http://127.0.0.1:8188
```

> **说人话就是**：Idol 的支持不依赖任何新代码——TripoSplat 节点早就进了 ComfyUI 核心，模型加载是**架构级识别**（检测 `cam_out_layer` 等结构键），文件名叫什么都行。要更新的只是确保你的 ComfyUI 版本包含 TripoSplat 节点（2026 年 6 月之后的版本都有）。

### 第二步：放置模型文件

```
📂 ComfyUI/
├── 📂 models/
│   ├── 📂 diffusion_models/
│   │   └── 📄 idol_fp16.safetensors        (741 MB)
│   ├── 📂 clip_vision/
│   │   └── 📄 dino_v3_vit_h_bf16.safetensors  (1.68 GB)
│   ├── 📂 vae/
│   │   ├── 📄 flux2-vae.safetensors        (336 MB)
│   │   └── 📄 idol_decoder_fp16.safetensors   (576 MB)
│   └── 📂 background_removal/
│       └── 📄 birefnet.safetensors         (424 MB, 可选)
```

### 第三步：22 节点 API 工作流

官方模板是 UI 格式（带子图），我把它摊平成了 **API 格式**（`/prompt` 接口直接提交），节点链是：

```
LoadImage → RemoveBackground(BiRefNet) → InvertMask/JoinImageWithAlpha
  → TripoSplatPreprocessImage (裁方图+黑底, 1024)
    → TripoSplatConditioning (DINOv3 + Flux2VAE 双条件)
      → KSampler (20步 / cfg 3.0 / dpmpp_2m)
        → VAEDecodeTripoSplat (262144 高斯点)
          ├→ SplatToFile3D(spz) → SaveGLB      # 3D 文件导出
          ├→ SplatToMesh → SaveGLB             # 网格导出
          └→ RenderSplat(转台75帧) → CreateVideo → SaveVideo  # 轨道视频
```

完整 JSON 在文末测试目录里（`idol_image_to_3d_api.json`），22 个节点，所有参数可调。

> **踩坑记录**：`CreateCameraInfo` 这类 DynamicCombo 节点，API 格式要用**点号嵌套键**（`"mode.yaw": 35.0`），写平了会被校验器静默忽略——整个视频分支直接不执行，还不报错。查日志才发现 `Required input is missing: camera_type`。

### 第四步：API 提交运行

```python
# POST http://127.0.0.1:8188/prompt
r = requests.post(f"{COMFY}/prompt", json={"prompt": workflow})
# 轮询 /history/{prompt_id} 拿结果
```

---

## 实测一：官方样例建筑 → 3D 场景

输入是 ComfyUI 官方 TripoSplat 模板的样例图（礁石上的白色酒店）：

![输入：礁石酒店](images/input_hotel.webp)

**一键全管线**：抠图 → 条件编码 → 20 步采样 → 解码 26 万高斯点 → SPZ + 网格 + 75 帧转台视频，冷启动 **40.4 秒**全跑完。

转台渲染出来的 3D 场景（不同角度）：

![3D 场景角度1](images/i3d_001_f000.webp)

![3D 场景角度2](images/i3d_001_f037.webp)

**几何完整度出乎意料**：楼宇的窗户分层、屋顶设备、礁石结构、树木遮挡关系全部保留，连背影面（原图完全看不到的部分）都补出了结构一致的建筑背面——虽然细节是模型"脑补"的。

不过 **色彩偏白**：原图绿树、暖色细节在泼溅里过曝发白，这也是这类模型的通病——亮色场景的颜色保持明显不如几何。

---

## 实测二：写实人像 / 动漫角色

测试图选自我 ai_test 测试集里的两件"老演员"：**2K 写实老人像**（txt2img 套件 t2i_013 产物）和**动漫武士少女**（动漫风格套件产物）。

### 写实人像 → 3D 胸像

![写实人像输入](images/input_portrait.webp)

![人像 3D 渲染](images/i3d_002_f000.webp)

**发丝有体积感**：银发的丝缕走向、蓬松度都出来了，耳环这种小物件也保留了。68 秒（网格最密的一个，GLB 80MB）。人像不是 Idol 的主打场景，但作为 3D 胸像素材完全能用。

### 动漫角色 → 3D（Idol 主场）

![动漫角色输入](images/input_anime.webp)

![动漫角色 3D 渲染](images/i3d_003_f018.webp)

**这是三个案例里效果最好的**：白紫配色的和服、刀刃的高光、发带的形状全部保真，色彩几乎没偏——印证了官方说的 **Idol 擅长风格化对象**（角色、道具、创意设计）。

---

## 实测三：参数扫描——点数、步数、CFG、种子

9 组用例全量数据（同一张酒店图做参数扫描，存在节点缓存命中，耗时仅供参考）：

| 用例 | 变量 | 耗时 | SPZ 体积 | 峰值显存 | 结果 |
|------|------|------|----------|----------|------|
| i3d_001 | 基准（冷启动+转台视频） | 40.4s | 3.0 MB | 8.6 GB | ✅ |
| i3d_002 | 人像（网格最密） | 67.5s | 3.1 MB | 8.6 GB | ✅ |
| i3d_003 | 动漫角色 | 63.1s | 3.1 MB | 8.6 GB | ✅ |
| i3d_004 | 高斯点 65536 | 16.6s | **0.81 MB** | 8.6 GB | ✅ |
| i3d_005 | 高斯点 1048576（上限） | 7.3s | **11.1 MB** | 8.6 GB | ✅ |
| i3d_006 | seed=7 | 15.5s | 2.99 MB | 8.6 GB | ✅ |
| i3d_007 | 8 步采样 | 8.3s | 3.0 MB | 8.6 GB | ✅ |
| i3d_008 | cfg=1.5 | 43.7s | 2.98 MB | 18.8 GB | ✅ |
| i3d_009 | 复跑基准（复现性） | 33.7s | 3.0 MB | 11.9 GB | ✅ |

### 三个关键发现

**1. SPZ 体积与高斯点数严格线性**

| 高斯点数 | SPZ 体积 | 适用场景 |
|----------|----------|----------|
| 65536 | 0.81 MB | 移动端/背景道具 |
| 262144（默认） | 3.0 MB | 通用 |
| 1048576（上限） | 11.1 MB | 主视觉资产 |

点数调的是"密度"不是"细节"——上限 105 万点只是把同样的结构铺得更密，**不会凭空多出细节**，代价是解码时间和体积按比例涨。

**2. 种子复现性：视觉一致，字节不一致**

同参数（seed=42）复跑 i3d_001 和 i3d_009，SPZ 文件 **MD5 不同**（b0e06abb vs 610d56cc），但体积几乎一致（±1KB），渲染结果肉眼无差。原因是 GPU 采样内核的非确定性（cuDNN/atomicAdd 类操作），**seed 锁定的是随机序列，不是字节级复现**。做自动化测试要靠"产物大小 + 渲染相似度"校验，不能靠哈希。

**3. 显存很友好**

常规参数下峰值 8.6GB，24GB 的 4090D 跑它绰绰有余，甚至能和其他图像模型共存。

---

## 实测四：接入 ai_platform 的 ComfyUI Prompt 流程

我的 ai_platform 里有现成的 **ComfyUI Prompt Run** 任务图节点（选一个 ComfyUI 导出的 API JSON → 绑定参数 → 运行 → 产物按类型分流）。Idol 接入只改了四处：

**1. 新增工作流模板** `ai_platform/config/comfy_templates/idol_image_to_3d_api.json`（就是上面那个 22 节点 JSON）。

**2. 渲染端执行器新增 3D 产物通道**（comfyuiPromptRunExecutor.ts）：

```ts
const OUT_3D_EXTS = ['glb', 'gltf', 'obj', 'fbx', 'stl', 'ply', 'spz', 'splat', 'ksplat', 'usdz']

function fileKind(p: string): 'text' | 'image' | 'video' | 'audio' | 'mesh' | 'file' {
  // ... glb/spz 等 → 'mesh'
}
// 输出端口新增 out_3d，3D 文件不再错落到 out_text
```

**3. 节点注册表加 3D 输出端口**（nodeRegistry.ts）：

```ts
outputs: [
  { ...P.outText('TEXT'), labelKey: 'port.text' },
  { ...P.outImage('IMAGE'), labelKey: 'port.image' },
  { ...P.outVideo('VIDEO'), labelKey: 'port.video' },
  { ...P.out3d('3D'), labelKey: 'port.3d' }   // 新增
]
```

**4. 主进程识别 3D 节点 + 加长超时**（ipc-handlers.ts）：

```ts
// 图生3D节点（TripoSplat/VAEDecodeTripoSplat/SplatToMesh/RenderSplat/SaveGLB）
// 和视频节点一样走 600s 超时；glb/spz/splat 落盘标记为 'mesh' 类型
```

这样在任务图里挂一个 `ai.comfyui_prompt_run` 节点指向 idol 模板，跑完 **SPZ/GLB 走 3D 通道、转台视频走视频通道**，下游节点可以直接接 3D 文件去打印或渲染。

---

## 图生 3D 体验如何？

### 优点

| 优点 | 说明 |
|------|------|
| **原生支持** | ComfyUI 核心节点，零自定义节点、零额外依赖 |
| **真的快** | 冷启动全管线 40s，温启 30s 内，单图出 3D |
| **显存友好** | 峰值 8.6GB，24G 卡随便跑，可多模型共存 |
| **产物轻** | SPZ 3MB（26 万点），比同内容 GLB 小一个数量级 |
| **输出全** | SPZ/GLB/PLY + 转台视频 + 实时采样预览 |
| **风格化对象强** | 角色、道具的色彩和轮廓保持出色 |

### 不足

| 不足 | 说明 |
|------|------|
| **色彩易偏** | 亮色场景（白色建筑）颜色过曝发白 |
| **背面靠脑补** | 单图输入的物理限制，背面结构合理但细节是幻觉 |
| **人像非主场** | 能用，但发丝边缘和服饰褶皱不如风格化对象干净 |
| **网格是近似** | SplatToMesh 的表面网格带顶点色但无 UV，进传统管线还要处理 |
| **API 有暗坑** | DynamicCombo 点号嵌套键文档少，写错静默不执行 |

---

## 给你的建议

| 建议 | 说明 |
|------|------|
| **场景选风格化对象** | 角色/道具/建筑模型，出片率最高 |
| **点数按用途选** | 预览 65536，通用 262144，主资产再上 1048576 |
| **转台视频先看背面** | 75 帧轨道视频是检验 3D 质量最快的方式 |
| **复杂背景必开 BiRefNet** | 抠图质量直接决定泼溅干净程度 |
| **自动化测试别用文件哈希** | GPU 非确定性，用体积+渲染相似度做断言 |
| **8 步先预览，20 步出正式** | 几何完整度 20 步明显更稳 |

---

## 总结：单图变 3D，值不值？

回到最开始的问题：**在 ComfyUI 里装一套 Idol，值不值？**

> 如果你的需求是**给角色/道具出轻量 3D 资产、给 3D 打印管线供素材、做可交互展示**——**值**。零自定义节点、40 秒全管线、3MB 的 SPZ 文件，把它接进现有工作流的成本几乎为零。
>
> 如果你的需求是**高精度网格、UV 贴图、可编辑拓扑**——**还得再权衡**。高斯泼溅是"资产"不是"模型"，进 DCC 软件还要走网格重建。

这次实测让我验证了一个判断：**图生 3D 的门槛，已经从"会建模"降到了"会拖图"**。ComfyUI 把 TripoSplat 节点做进核心 + Idol 这类微调模型跟进，意味着 3D 资产生产可以和图像生成一样，变成 AI 工作流里的一个普通节点。

**单图即 3D，轻量即正义。**

---

## 参考资料

- [Comfy-Org/Idol 模型仓库](https://hf-mirror.com/Comfy-Org/Idol)
- [speridlabs/idol 原始模型](https://hf-mirror.com/speridlabs/idol)
- [TripoSplat in ComfyUI 官方教程](https://docs.comfy.org/tutorials/3d/triposplat)
- [TripoSplat 官方工作流模板](https://github.com/Comfy-Org/workflow_templates/blob/main/templates/3d_triposplat_image_to_gaussian_splat.json)
- 本地测试产物：`ai_creation/创作/公众号/优创造智能/10/ai_comfyui_test_idol/`（含 SPZ/GLB/转台视频/测试脚本/结果数据）
- 测试集：`ai_test/test_suite/comfyui/image/image_to_3d.json`
