<div align="center">

# world-model-imagegen-research

[English](README.md) · **简体中文**

**一张参考图 → 可 360° 转动的 3D 场景 → 任意机位的清晰商品图**

一个已经结束的技术可行性调研，留下的是实测结论和踩坑经验。

**[▶ 在线打开 3D 验证页](https://kinoward.github.io/world-model-imagegen-research/app/demo.html)** · [全部在线预览](https://kinoward.github.io/world-model-imagegen-research/?lang=zh)

![status](https://img.shields.io/badge/状态-已归档_·_不再更新-6b7280)
![type](https://img.shields.io/badge/性质-技术调研_·_非产品-8b5cf6)
![three.js](https://img.shields.io/badge/three.js-Gaussian_Splats-000000?logo=three.js)
![World Labs](https://img.shields.io/badge/World_Labs-Atlas-2563eb)
![Codex](https://img.shields.io/badge/Codex-image__gen-10a37f)
![Stars](https://img.shields.io/github/stars/kinoward/world-model-imagegen-research?style=flat&label=Stars&color=1679A3)

<br>

<img src="docs/images/hero.jpg" alt="原图 → 3D 场景里挪动瓶子后的虚拟视角 → 图片模型修出的成品图" width="100%">

<sub><b>左</b> 参考图 → <b>中</b> 在 3D 场景里把瓶子挪走、转 35° 后的虚拟视角（模糊、有空洞） → <b>右</b> 图片模型照着中图机位修出的成品图</sub>

</div>

---

## 这是什么

这个仓库是一个**技术可行性调研**，不是产品。它针对用 AI 做电商商品图时的一个问题：

> 从一张参考图出发，能不能得到一个“转得动、挪得动、出图够清楚”的 3D 场景？要花多少钱？

思路是：用世界模型把参考图变成可编辑的 3D 场景，在场景里精确地定机位、摆产品，再交给图片模型出清晰的成品图。

调研已经结束，仓库作为归档保存，不再更新。它的价值在两部分：

- **一个可以打开的验证 demo**：一张香水广告图被重建成可 360° 转动的 3D 场景，产品可以拖动，旁边是图片模型修出的成品图，可以[在线打开](https://kinoward.github.io/world-model-imagegen-research/app/demo.html)；
- **一组技术经验文档**：每条技术路线的做法、实测数据、踩过的坑和适用边界，都单独记录在 [`docs/lessons/`](docs/lessons/) 里。

## 结论速览

| 问题 | 结论 |
|---|---|
| 一张图能变成可转动的 3D 场景吗？ | ✅ **能**。世界模型先“想象”出 19 个新视角，再拼成 3D 场景，可以 360° 转动 |
| 场景里的产品能单独挪动吗？ | ✅ **能**。按位置规则把产品从场景里拆出来，可以拖动、旋转、抬高 |
| 3D 画面本身能直接当成品吗？ | ❌ **不够**。低成本档的 3D 场景偏糊 |
| 那成品图怎么出？ | ✅ **3D 只定机位和摆放，清晰度交给图片模型**。4 组实测的机位和瓶身文字都正确 |
| 一个场景要花多少钱？ | 💰 **最低约 $0.55**，一次性付；之后换多少机位都不用再付场景费 |
| 光影能用对话精确控制吗？ | ⚠️ **不能**。光影已经固定在 3D 场景里，只能靠文字描述交给图片模型 |

## 调研是怎么一步步走过来的

<table>
<tr>
<td width="50%" valign="top">

### ① 不花钱的路线：2.5D 分层和代码建模

先试的是纯本机方案：用深度估计把图切成几层做视差，或者让大模型看图写出场景结构、再用代码搭几何体。

**结果**：最多只能转约 ±15°。原图里看不到的部分只能靠补，而且补得很糊。

📖 [02 单图 2.5D](docs/lessons/02-single-image-2.5d.md) · [03 看图写代码建场景](docs/lessons/03-vlm-scene-coding.md)<br>
▶ 在线：[L1 分层](https://kinoward.github.io/world-model-imagegen-research/archive/l1-layers/index.html) · [L3 代码建模](https://kinoward.github.io/world-model-imagegen-research/archive/l3-code-scene/index.html)

</td>
<td width="50%"><img src="docs/images/l1-l3.jpg" alt="原图、分层、代码建模转 15° 的对比"></td>
</tr>
<tr>
<td valign="top">

### ② 世界模型：让模型“想象”看不到的部分

改用 World Labs Atlas，围着产品补出正面、侧面、背面共 19 个视角，再拼成一个 3D 场景。

**结果**：可以 360° 转动，约 30 秒出一个场景。背面是模型编的，相机姿态和尺度也要自己校正。

📖 [04 世界模型](docs/lessons/04-world-labs-atlas.md)

</td>
<td><img src="docs/images/views-19.jpg" alt="世界模型补出的 19 个视角"></td>
</tr>
<tr>
<td valign="top">

### ③ 在浏览器里拆出产品、自由挪动

在 three.js 里渲染 3D 场景，把产品单独拆出来，按真实厘米拖动、旋转。

**结果**：机位和摆放都能精确控制。但产品挪走后原位置有空洞，影子也不会跟着走。

📖 [05 高斯泼溅进 three.js](docs/lessons/05-gaussian-splat-in-threejs.md)<br>
▶ 在线：[3D 验证页](https://kinoward.github.io/world-model-imagegen-research/app/demo.html)

</td>
<td><img src="docs/images/world-model-viewer.jpg" alt="3D 验证页：1:1 视口、预设机位、移动产品"></td>
</tr>
</table>

### ④ 出成品图：3D 定机位，图片模型修清晰

把 3D 里截出的模糊视角图和原图一起交给图片模型重画。空洞、影子、模糊都在这一步补好了，瓶身文字也拼写正确。

📖 [06 从虚拟视角到成品图](docs/lessons/06-render-to-final-image.md)

<div align="center">
<img src="docs/images/codex-pairs.jpg" alt="4 组视角图与成品图对比" width="92%">
<br>
<sub>每组左边是 3D 视角图，右边是成品图：左转 30° · 右转 45° · 抬高俯视 · 瓶子挪动并旋转 35°</sub>
</div>

## 技术经验沉淀

每篇文档独立成文，开头一句话给结论，正文是做法、实测数据、踩过的坑和适用边界，结尾链接到相关文档。

| # | 文档 | 一句话 |
|---|---|---|
| 01 | [方案设计](docs/lessons/01-solution-design.md) | 3D 管确定性，图片模型管真实感；世界模型只当素材来源 |
| 02 | [单图 2.5D 重建](docs/lessons/02-single-image-2.5d.md) | 深度浮雕只能转约 ±3°，分层能到 ±10°，俯仰更脆弱 |
| 03 | [看图写代码建场景](docs/lessons/03-vlm-scene-coding.md) | 模型擅长看懂，不擅长量准；理解交给模型，测量交给程序 |
| 04 | [世界模型 Atlas](docs/lessons/04-world-labs-atlas.md) | 草稿档又快又便宜；相机姿态和深度尺度是最大的坑 |
| 05 | [高斯泼溅进 three.js](docs/lessons/05-gaussian-splat-in-threejs.md) | 按位置规则拆出产品就能挪；影子和光照改不了 |
| 06 | [从虚拟视角到成品图](docs/lessons/06-render-to-final-image.md) | 3D 的短板都能在这一步补上，所以 3D 不必追求高清 |
| 07 | [成本](docs/lessons/07-cost.md) | 场景费最低约 $0.55，只付一次；报价要以官方计费和实际扣费为准 |
| 08 | [对话控制](docs/lessons/08-chat-agent-control.md) | 机位和摆放可以精确控制，光影和单个道具还不行 |
| 09 | [调研方法](docs/lessons/09-research-practices.md) | 结论靠实测截图和真实账单；过程数据存档前先清理敏感信息 |

**几条推荐的阅读路线**

- **想了解整条技术链路**：01 → 04 → 05 → 06
- **想知道为什么不用更便宜的方案**：02 → 03 → 04
- **想评估能不能做成产品**：07 → 08 → 01

## 最值得带走的几条经验

1. **不要让 3D 去追求“拍得像”**。3D 的价值是机位、摆放可控、可复现；清晰度和质感交给图片模型，低成本的草稿场景就够用。
2. **原图看不见的部分，只能“想象”，不能“还原”**。分层、代码建模的上限都卡在这里，世界模型能突破，但补出来的内容不一定真实。
3. **AI 看懂，程序量准**。大模型理解空间关系很好，具体尺寸和位置交给程序测量更可靠。
4. **世界模型的输入要自己把关**。产品本身是斜的时候，模型会把它误判成相机歪了；改写提示词修不了这类错误。
5. **能用程序做的不交给 AI**。去文字、规则形体、硬规则检查用程序就够；大面积补洞和审美判断才需要 AI。
6. **结论以实测为准**。方案阶段的转角估计、计费汇率都被实测推翻过。

## 没有解决的问题

- 3D 预览本身不够清楚：精修档没有试过；
- 背面和侧面是模型编出来的，不代表真实产品；
- 多张成品图之间的细节不保证一致；
- 出图慢：每张十几分钟，更快的按量模型没有做对比；
- 对话 agent 没有接上：目前都是手动调参数、手动截图、手动出图。

## 仓库里有什么

| 目录 | 内容 |
|---|---|
| `app/` | 本地网页 demo：3D 验证页 |
| `docs/lessons/` | 技术经验沉淀，9 篇 |
| `docs/reproduce.md` | 运行 demo、URL 参数、目录细节和重跑步骤 |
| `pipeline/` | 调研中用到的脚本：预处理、世界模型调用、成品图生成 |
| `data/` | 调研过程数据：请求与返回、生成的视角、3D 场景、成品图 |
| `archive/` | 早期路线的验证页面 |
| `inputs/` | 参考图 |

所有 demo 页面都已发布在 **[GitHub Pages](https://kinoward.github.io/world-model-imagegen-research/?lang=zh)**，每个页面都有中英文两版，右上角可以切换；3D 验证页首次加载约 10 MB。想在本机运行，在项目根目录运行 `start.sh` 即可；具体说明见 [运行与复现](docs/reproduce.md)。

## 贡献者

<p>
  <img src="https://github.com/kinoward.png?size=96" width="40" height="40" align="middle" alt=""> &nbsp;<strong>Kino Ward</strong> · <a href="https://github.com/kinoward">@kinoward</a>
</p>

## Star 趋势

<p align="center">
  <a href="https://www.star-history.com/?repos=kinoward%2Fworld-model-imagegen-research&amp;type=date">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/chart?repos=kinoward/world-model-imagegen-research&amp;type=date&amp;theme=dark">
      <img src="https://api.star-history.com/chart?repos=kinoward/world-model-imagegen-research&amp;type=date" width="680" alt="world-model-imagegen-research 的 GitHub Star 数量随日期变化的折线图">
    </picture>
  </a>
</p>

图表由 Star History 自动更新。[查看交互图表](https://www.star-history.com/?repos=kinoward%2Fworld-model-imagegen-research&type=date)

## 许可证

[MIT](LICENSE)

---

<sub>参考图是第三方品牌的商品图，版权归原权利人。</sub>
