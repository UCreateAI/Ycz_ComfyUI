# 本地ComfyUI实测，Ideogram 4.6 实测：标题几乎不错字

> 24G 的 4090D，640 条真实提示词 + 4 次中文版式 + 1 次换背景 + 3 组与 Qwen-Image-2.1 的 A/B。一句话：**标题和版式几乎零错字，正文超过两行就开始崩；编辑只改该改的地方，15 秒一张。**

**想复现的，先 clone 仓库：**

- GitHub：`git clone https://github.com/UCreateAI/Ycz_ComfyUI`
- 国内加速：`git clone https://githubfast.com/UCreateAI/Ycz_ComfyUI.git`（githubfast 只能 clone，不能网页查看）

- **权重**：int8 DiT 8.93G + Qwen3-VL-8B 8.71G + VAE 0.32G ≈ **18.7G**（Magic Prompt LoRA 0.78G 可选）
- **采样**：12 步 `euler`，2MP 采样 7~8 秒，整条链路 22~38 秒
- **分辨率**：2MP 起，最高 4096×4096
- **许可**：Non-Commercial，年收 <100 万美元可商用，禁止对外提供 API

---

## 文生图：640 张，平均 30 秒一张

平均 **29.7 秒/张**，区间 21~56 秒，失败 0；画布 1088×1920 占 373 张。抽看的 48 张里没有多手指、歪脸这类硬崩。

<div class="img-show"><img src="images/t2i_grid.webp" alt="640 张批量出图抽样"><span class="cap">48 张抽样：写实人像、服装、风景、动物、插画、建筑、静物都在，风格一致性很高</span></div>

<div class="img-grid">
  <div class="img-show"><img src="images/t2i_portrait_beauty.webp" alt="portrait_beauty"><span class="cap">特写/美妆档，皮肤质感和打光最稳</span></div>
  <div class="img-show"><img src="images/t2i_portrait_street.webp" alt="portrait_street"><span class="cap">户外/街头档，环境光跟着提示词走</span></div>
</div>

<div class="img-grid">
  <div class="img-show"><img src="images/t2i_portrait_fashion.webp" alt="portrait_fashion"><span class="cap">礼服/时装档，布料和褶皱没崩</span></div>
  <div class="img-show"><img src="images/t2i_art.webp" alt="art"><span class="cap">绘画/3D/插画档，笔触和风格词能落地</span></div>
</div>

<div class="img-show"><img src="images/t2i_hero_street.webp" alt="雪山骑马"><span class="cap">1088×1920，30 秒。提示词只写了"骑黑马的女人，雪山日落"，两只飞鸟、侧逆光、前景松针都是它自己补的</span></div>

<div class="img-show"><img src="images/t2i_hero_fashion.webp" alt="灰棚时装"><span class="cap">1440×1440，22 秒。纯灰棚 + 墨绿吊带裙，白底能直接进详情页</span></div>

<div class="img-show"><img src="images/t2i_hero_scene.webp" alt="星空孔雀插画"><span class="cap">1440×1440。"风格化孔雀 + 星空"，它按插画逻辑重画，线条和星芒都是矢量思维</span></div>

---

## 中文版式：4 次标题全对，正文两行就崩

五张参考图（脸、上衣、裤、包、鞋）+ 40 多字排版要求，同一提示词跑 4 次。

<div class="img-show"><img src="images/mag_cover_a.webp" alt="杂志封面 A"><span class="cap">第 2 次：刊名「优创志」、期号「2026年9月 总第128期」、竖排「封面故事」、主标题「破界而行」、副标题「她的多面人生」全对</span></div>

<div class="img-show"><img src="images/zoom_text_compare.webp" alt="正文放大对比"><span class="cap">上：第 2 次；下：第 4 次。「镜头」写成「锋头」、「未来边界」写成「未来之界」，另一版直接糊成「镜头前欢吡前，蟓昧后」</span></div>

<div class="img-show"><img src="images/mag_cover_b.webp" alt="杂志封面 B"><span class="cap">第 4 次：版式、光影、人物都没问题，只有正文段落烂了</span></div>

<div class="warn-box"><p><strong>规律：</strong>字号越大、字数越少越准（4~8 字标题基本 100%）；字号一小、段落一长，就开始同音替换、近形替换、短句复读。4 次里只有 1 次正文全对。</p></div>

---

## 换背景：15 秒，人没动

<div class="img-show"><img src="images/pair_edit_bg.webp" alt="编辑前后"><span class="cap">左：灰背景棚拍原图；右：换成木书架 + 暖光。头发边缘、毛衣纹理、脸型几乎逐像素保留</span></div>

1360×768，**15.3 秒**，Snapback `15 / 8 / 60`。它不保证生成时像素一致，而是事后把差异小于阈值的像素贴回原图，所以脸和发丝是原图数据。副作用：要改的如果正是皮肤质感、发丝细节，得把阈值调低或者给 mask。

---

## 同题 A/B：和 Qwen-Image-2.1 比

<div class="img-show"><img src="images/pair_magazine.webp" alt="杂志封面 A/B"><span class="cap">左 Qwen：主标题被人物压住、右侧出血，正文有「她从不被磎定人」。右 4.6：竖排栏目、主标题压顶、小标题分列、页脚对齐</span></div>

<div class="img-show"><img src="images/pair_street.webp" alt="五件套街拍 A/B"><span class="cap">左 Qwen，右 4.6。五件单品都还原，4.6 的褶皱和材质更实，Qwen 的姿态更自然</span></div>

<div class="img-show"><img src="images/pair_product_24.webp" alt="外套提取 A/B"><span class="cap">左 Qwen 是棋盘格（透明底），右 4.6 是浅灰摄影棚底</span></div>

<div class="img-show"><img src="images/pair_product_23.webp" alt="裤子提取 A/B"><span class="cap">同一条工装裤：链条、口袋、水洗纹理都还原，同样不是透明底</span></div>

<div class="warn-box"><p><strong>4.6 的 VAE 只输出 RGB，没有 alpha 通道。</strong>商品抠图要另挂 RMBG / BiRefNet，否则拿到的是"带背景的棚拍图"。</p></div>

| 维度 | Ideogram 4.6 | Qwen-Image-2.1 |
|---|---|---|
| 中文标题 / 版式 | **明显更好**，几乎不错字 | 被人物压住、出现乱码字 |
| 正文长段落 | 20 字以上开始错 | 同样不可靠 |
| 多参考一致性 | 五件单品全对 | 五件单品全对 |
| 透明通道 | **无**（RGB） | **有**（RGBA） |
| 画布 | 跟随第一张参考图 | 可自由指定 |
| 人物自然度 | 略僵、偏棚拍 | 更松弛 |

---

## 优点

| 优点 | 说明 |
|---|---|
| 中文标题几乎不写错 | 4 次运行 4 次全对，含成语、竖排、期号 |
| 版式有人排过的感觉 | 字号层级、留白、页脚分栏都对 |
| 编辑只改该改的 | Snapback 把未改像素换回原图 |
| 一个模型两件事 | 文生图和编辑同权重，不用切模型 |
| 5 张参考图融合 | 五件单品全还原 |
| 24G 卡能跑 | int8 组合 18.7G，2MP 采样只要 8 秒 |

## 不足

| 不足 | 说明 |
|---|---|
| 正文长段落必错 | 同音（镜头→锋头）、近形（边界→之界）、短句复读 |
| 无 alpha 通道 | VAE 输出 RGB，抠图要额外挂节点 |
| 画布跟参考图走 | 多图融合尺寸由第一张参考图决定 |
| 同 seed 也不复现 | 开 Magic Prompt 时 42/42 两次结果完全不同 |
| 会自己加戏 | 没写的光斑、飞鸟、装饰会自动补 |
| sage attention 不生效 | head_dim 256 不支持，回退 PyTorch |
| 许可限制 | 非商用，年收 >100 万美元或对外提供 API 都不行 |

---

## 参考

- [Comfy-Org/workflow_templates](https://github.com/Comfy-Org/workflow_templates) — 官方文生图 / 图像编辑模板
- [comfyanonymous/ComfyUI](https://github.com/comfyanonymous/ComfyUI) — 0.48.0 起原生支持 Ideogram 4.6
- [UCreateAI/Ycz_ComfyUI](https://github.com/UCreateAI/Ycz_ComfyUI) — 本次实测的脚本、工作流与全部原图