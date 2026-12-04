# Z-Image-i2L 图片转 LoRA

> 微调 LoRA 要跑训练脚本、调参、等几个小时——**Z-Image-i2L 把这一步直接砍掉了**：丢给它几张风格参考图，SigLIP2 + DINOv3 双编码器提指纹，超网络一次前向就"解码"出一个 rank-4 的风格 LoRA，当场存成 safetensors，当场挂上出图。我拿 4 张水彩中国风图喂进去，生成亭台楼阁、武侠人物、俯瞰地图，**风格是真的贴上了**。

---

## 写在前面：为什么我要折腾"免训练"的风格迁移？

先说说我在图像风格上踩过的坑：

1. **传统 DreamBooth / LoRA 训练**——要凑数据集、写训练脚本、调学习率，一套流程下来半天就没了
2. **IP-Adapter 之类的参考图方案**——快是快，但风格还原度时好时坏，而且挂一堆适配器显存吃紧
3. **最近看到 DiffSynth-Studio 的 Z-Image-i2L**——图片直接变 LoRA，第一反应就是：**这个必须搞进我的出图流水线**

**风格 LoRA 不一定要"训"出来，也可以直接"算"出来**。关键看超网络有没有把"图像嵌入 → LoRA 权重"这条映射学扎实。

---

## Z-Image-i2L 是什么？凭什么不用训练？

思路很直接：**用一个"超网络"学会从图片特征直接生成 LoRA 权重**。它基于 Tongyi-MAI 的 Z-Image 文生图模型（DiT 结构：30 层主干 + 2 层 context refiner + 2 层 noise refiner），i2L 那个 1.3G 左右的映射网络专门负责"看图出权重"。

拆开看只有两个算子：

```python
with torch.no_grad():
    embs = ZImageUnit_Image2LoRAEncode().process(pipe, image2lora_images=images)
    lora = ZImageUnit_Image2LoRADecode().process(pipe, **embs)["lora"]
```

### 整条流水线的五个环节

| 环节 | 干什么 | 关键细节 |
|------|--------|----------|
| **预处理** | 每张图裁到 1024×1024 | 统一尺寸喂编码器 |
| **编码** | SigLIP2-G384（1536 维）+ DINOv3-7B（4096 维）拼接 | 每张图得到一个 **5632 维风格指纹** |
| **解码** | 超网络一次前向，生成 34 个 block × 7 个目标层的 LoRA | 4 组 attention（q/k/v/out）+ 3 组 FFN（w1/w2/w3），每层 rank-4，共 476 个张量 |
| **多图融合** | 各图的 LoRA 并联堆叠（A 矩阵纵拼、B 矩阵横拼） | 数学上等效"风格增量取平均"，等效 rank = 4×图片数 |
| **出图** | LoRA 挂到 Z-Image 的 DiT 上推理 | 负向分支不挂 LoRA，CFG=4 会把风格差值放大 4 倍 |

> **说人话就是**：编码器负责"看懂风格"，超网络负责"把看懂的东西翻译成 LoRA 权重"，翻译完挂上 Z-Image 就能稳定复现这个风格。几张图就够，不用训练，权重还能存下来复用。

---

## 实战：脚本怎么搭的

我的脚本在 `ai_train\diffusion\scripts\Z-Image-i2L\generate_i2l_lora.py`，一条命令跑通"喂图 → 出 LoRA → 出图"全流程。

### 第一步：把 6 个模型拼成一条流水线

ZImagePipeline 一次挂 6 个组件，各司其职：

```python
pipe = ZImagePipeline.from_pretrained(
    torch_dtype=torch.bfloat16, device="cuda",
    model_configs=[
        ModelConfig(model_id="Tongyi-MAI/Z-Image", origin_file_pattern="transformer/*.safetensors"),      # DiT 主干
        ModelConfig(model_id="Tongyi-MAI/Z-Image-Turbo", origin_file_pattern="text_encoder/*.safetensors"),# Qwen3-0.6B 文本编码器
        ModelConfig(model_id="Tongyi-MAI/Z-Image-Turbo", origin_file_pattern="vae/diffusion_pytorch_model.safetensors"),
        ModelConfig(model_id="DiffSynth-Studio/General-Image-Encoders", origin_file_pattern="SigLIP2-G384/model.safetensors"),
        ModelConfig(model_id="DiffSynth-Studio/General-Image-Encoders", origin_file_pattern="DINOv3-7B/model.safetensors"),
        ModelConfig(model_id="DiffSynth-Studio/Z-Image-i2L", origin_file_pattern="model.safetensors"),     # i2L 映射网络
    ],
)
```

| 模型 | 角色 |
|------|------|
| Z-Image transformer | 出图主干，LoRA 最终挂它身上 |
| Z-Image-Turbo text_encoder | 0.6B 小模型管文本条件 |
| VAE | 潜空间编解码 |
| SigLIP2-G384 | 看"语义风格"：构图、色调、笔触倾向 |
| DINOv3-7B | 看"结构特征"：纹理、细节、形状语言 |
| Z-Image-i2L model | 超网络，5632 维指纹 → LoRA 权重 |

### 第二步：显存怎么塞下 7B 的 DINOv3

我强制走了 low_vram 模式——所有模型平时躺在 CPU 内存（bf16），算到谁谁上 GPU：

```python
vram_config = {
    "offload_dtype": torch.bfloat16, "offload_device": "cpu",
    "onload_dtype": torch.bfloat16,  "onload_device": "cpu",   # 平时在内存
    "preparing_dtype": torch.bfloat16, "preparing_device": "cuda",
    "computation_dtype": torch.bfloat16, "computation_device": "cuda",  # 算时上卡
}
vram_limit = 0
```

编码阶段只搬两个编码器上卡，解码阶段只搬 i2L 网络，出图阶段只搬 DiT——**任何一个时刻 GPU 上只有当前要用的那个模型**，24G 显存毫无压力。

### 第三步：图片 → LoRA，一步到位

```python
def image_to_lora(pipe, images):
    with torch.no_grad():
        embs = ZImageUnit_Image2LoRAEncode().process(pipe, image2lora_images=images)
        lora = ZImageUnit_Image2LoRADecode().process(pipe, **embs)["lora"]
    return lora
```

Encode 单元内部：每张图裁到 1024²，分别过 SigLIP2 和 DINOv3，特征在最后一维拼接成 5632 维。

Decode 单元内部：每张图的指纹各解出一个 LoRA，然后 `merge_lora(alpha=1/N)` 融合——把 N 个 rank-4 的 A 矩阵纵向拼接、B 矩阵横向拼接，乘 1/N。**这个操作在数学上正好等于把 N 个图的风格增量平均**，所以图越多风格越"中庸"，图少而纯则风格越冲。

最后 `save_file(lora, "style0_lora.safetensors")` 存盘，476 个张量，一个正经的 LoRA 文件，以后 `--reuse_lora` 直接加载，编码阶段全程跳过。

### 第四步：挂 LoRA 出图，但只挂一边

```python
image = pipe(
    prompt=prompt, negative_prompt=NEGATIVE_PROMPT,
    seed=args.seed + i, cfg_scale=4.0, num_inference_steps=50,
    positive_only_lora=lora,        # 关键参数
    sigma_shift=8.0, height=1024, width=1024,
)
```

`positive_only_lora` 是这套方案最巧的地方：**正向分支推理前挂 LoRA、算完立刻卸载，负向分支裸奔**（DiffSynth 的 base_pipeline 里就是这么实现的）。CFG 公式是 `正 + scale×(正−负)`，风格只存在于正向分支，**CFG=4 就等于把风格差值放大 4 倍**——风格浓度白赚一档，负向提示词照常管画质。

生成用的负向提示词直接沿用官方那串中文画质排雷词（泛黄、发绿、模糊、AI感、JPEG压缩条纹……），参数用的是 50 步 + cfg 4 + sigma_shift 8，一次出 4 张不同主题：

1. 荷花池上的中式亭台（水彩游戏场景）
2. 石桥上的猫（水彩中国园林）
3. 蓝色汉服女剑客（武侠角色立绘）
4. 古镇广场俯视图（水彩游戏地图）

---

## 实测一：4 张图喂出一个"水彩中国风"LoRA

风格输入是 4 张水彩风格参考图，脚本自动排序加载：

```
loaded 4 style images from ...\ai_train\data\img\style0
LoRA saved: ...\Z-Image-i2L\style0_lora.safetensors (476 tensors)
```

跑完当场拿到 LoRA 文件，**全程零训练**。

### 挂 LoRA 出图的效果

同一个 LoRA，不同主题的图：

| 提示词主题 | 风格表现 |
|-----------|----------|
| 荷花池亭台 | 灰瓦曲面屋顶、水彩晕染的荷塘，参考图的用色和笔触都在 |
| 石桥上的猫 | 石桥质感、园林背景的水彩处理一致 |
| 汉服女剑客 | 白底彩色泼溅的武侠立绘感，和水彩场景兼容 |
| 古镇俯瞰 | 灰瓦屋顶排布的地图感，色调统一 |

（生成图见 outputs 目录：`style0_0_00.png` ~ `style0_3_03.png`）

**风格迁移是真的发生了，而且跨主题稳定**——场景图、角色立绘、俯视地图都是同一套水彩语言。

### 实测二：LoRA 复用，第二次运行快得多

再跑一次直接加 `--reuse_lora`：

```bash
python generate_i2l_lora.py --reuse_lora
```

编码器全程不加载，跳过"看图"直接"出图"。**这个 LoRA 就是一个普通的 safetensors 文件，存档、分享、换机器用都行**——它本质上是把"训练 LoRA"变成了"下载/生成 LoRA"。

---

## 这套方案的机理，说透了就三句话

1. **LoRA 是 rank-4 的低秩修正**——34 个 block 的 q/k/v/out 和 FFN 各加一个 `ΔW = B×A`，参数量小，改的只是"风格层"的响应
2. **超网络学的是"风格空间 → 权重空间"的映射**——训练时它见过海量风格对，推理时把你的图插值到这个映射上，直接吐权重
3. **多图融合用的是线性叠加**——并联堆叠 + 1/N 缩放，等效风格平均，等效 rank 随图数增长，表达能力也随图数增长

---

## 体验如何？

### 优点

| 优点 | 说明 |
|------|------|
| **零训练** | 几张图前向一次就出 LoRA，分钟级出结果 |
| **产物可复用** | 标准 safetensors，可存档、可分享、可 `--reuse_lora` |
| **双编码器提特征** | SigLIP2 管语义 + DINOv3 管结构，风格指纹信息量足 |
| **显存友好** | low_vram 分时上卡，24G 甚至更小的卡都能跑 |
| **CFG 风格放大** | 只挂正向分支，cfg_scale 直接放大风格差值，浓度可调 |
| **全开源** | DiffSynth-Studio 全链路开源，模型权重 ModelScope 可下 |

### 不足

| 不足 | 说明 |
|------|------|
| **风格上限看编码器** | 超网络没见过的极端风格，还原度会打折 |
| **图越多风格越平均** | 1/N 融合是双刃剑，混合风格容易被"中和" |
| **生图速度没变** | 50 步推理照旧，i2L 省的是训练时间不是出图时间 |
| **依赖 Z-Image 生态** | 生成的 LoRA 只能挂 Z-Image 系列的 DiT 上 |
| **首次加载要下 6 个模型** | SigLIP2 + DINOv3-7B + i2L + 主干，硬盘得备够 |

---

## 给你的建议

如果你也想搭一条"喂图出 LoRA"的流水线，我的建议是：

| 建议 | 说明 |
|------|------|
| **参考图要纯** | 风格统一的 4~8 张最好；风格混杂会被 1/N 融合抹平 |
| **先 low_vram 跑通** | `--low_vram` 分时上卡，小显存也能玩，确认风格对了再考虑常驻 |
| **LoRA 记得存** | 第一次跑完留好 safetensors，之后 `--reuse_lora` 省掉整个编码阶段 |
| **CFG 拿来控浓度** | 风格太淡就升 cfg_scale（只作用于风格差值），太浓就降 |
| **想要风格猛就减图** | 单图 rank-4 风格最冲，多图求稳 |
| **分辨率统一 1024²** | 编码前会强制裁剪，原图长宽比太极端会丢信息 |

---

## 总结：免训练的风格 LoRA，值不值？

回到最开始的问题：**花精力搭这套 Z-Image-i2L 流水线，值不值？**

> 如果你的需求是**快速复现某种参考图风格、批量出风格一致的插画/游戏素材**——**值**。零训练、分钟级出 LoRA、产物可复用，风格跨主题稳定。
>
> 如果你的需求是**对特定角色/物体的精确还原、需要 LoRA 学到"内容"而不只是"风格"**——**还得再权衡**。i2L 本质学的是风格映射，具体内容还原还是老老实实训练 LoRA 靠谱。

这次实测让我验证了一个判断：**风格 LoRA 的门槛不在训练算力，而在"图像特征 → 权重"这条映射学得好不好。**

Z-Image-i2L 用"SigLIP2 + DINOv3 双指纹 → 超网络解码 rank-4 LoRA → 正向分支独占挂载"证明了：**几张参考图 + 一次前向，就能拿到一个能存能分享的风格 LoRA**——以前我觉得"训 LoRA"是道工序，现在我觉得，**对绝大多数风格复刻需求，它已经变成一个函数调用了**。

**训练是手段，拿到风格才是目的。**

---

## 参考资料

- [Z-Image-i2L 模型页（ModelScope）](https://www.modelscope.cn/models/DiffSynth-Studio/Z-Image-i2L)
- [DiffSynth-Studio 开源仓库](https://github.com/modelscope/DiffSynth-Studio)
- [Tongyi-MAI/Z-Image](https://www.modelscope.cn/models/Tongyi-MAI/Z-Image)
- 本地脚本：`ai_train\diffusion\scripts\Z-Image-i2L\generate_i2l_lora.py`
