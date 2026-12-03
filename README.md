<div align="center">

# world-model-imagegen-research

**English** · [简体中文](README.zh-CN.md)

**One reference image → a 3D scene you can orbit 360° → a sharp product shot from any camera angle**

A finished feasibility study. What remains are measured results and lessons learned.

**[▶ Open the live 3D demo](https://kinoward.github.io/world-model-imagegen-research/app/demo.en.html)** · [All online previews](https://kinoward.github.io/world-model-imagegen-research/?lang=en)

![status](https://img.shields.io/badge/status-archived_·_no_longer_maintained-6b7280)
![type](https://img.shields.io/badge/type-research_·_not_a_product-8b5cf6)
![three.js](https://img.shields.io/badge/three.js-Gaussian_Splats-000000?logo=three.js)
![World Labs](https://img.shields.io/badge/World_Labs-Atlas-2563eb)
![Codex](https://img.shields.io/badge/Codex-image__gen-10a37f)
![Stars](https://img.shields.io/github/stars/kinoward/world-model-imagegen-research?style=flat&label=Stars&color=1679A3)

<br>

<img src="docs/images/hero.jpg" alt="Reference image → virtual view after moving the bottle in the 3D scene → final image repaired by an image model" width="100%">

<sub><b>Left:</b> reference image → <b>Middle:</b> virtual view from the 3D scene after moving the bottle and rotating it 35° (blurry, with holes) → <b>Right:</b> final image an image model redrew from the middle view's camera angle</sub>

</div>

---

## What this is

This repository is a **feasibility study**, not a product. It looks at one question that comes up when using AI to make e-commerce product shots:

> Starting from a single reference image, can we get a 3D scene that can be orbited, lets you move the product, and produces images sharp enough to use? And what does it cost?

The approach: use a world model to turn the reference image into an editable 3D scene, set the camera angle and product placement precisely in that scene, and let an image model produce the sharp final image.

The research is finished. The repository is kept as an archive and will not be updated. It contains two things worth keeping:

- **A demo you can open.** A perfume ad image rebuilt into a 3D scene that can be orbited 360°, with a draggable product, shown next to the final images an image model produced. [Open it online](https://kinoward.github.io/world-model-imagegen-research/app/demo.en.html).
- **A set of lesson documents.** Each technical route has its own document in [`docs/lessons/`](docs/lessons/), covering the method, measured data, pitfalls and limits. The documents are written in Chinese.

## Results at a glance

| Question | Answer |
|---|---|
| Can one image become a 3D scene you can orbit? | ✅ **Yes.** A world model first "imagines" 19 new views, which are then fused into a 3D scene that can be orbited 360° |
| Can the product be moved on its own inside the scene? | ✅ **Yes.** Position rules split the product out of the scene, so it can be dragged, rotated and raised |
| Is the 3D render good enough to use as the final image? | ❌ **No.** Scenes at the low-cost tier are blurry |
| Then how is the final image made? | ✅ **3D sets the camera and layout; an image model provides the sharpness.** In all 4 measured cases the camera angle and the text on the bottle came out correct |
| How much does one scene cost? | 💰 **From about $0.55**, paid once; changing camera angles afterwards costs nothing more for the scene |
| Can lighting be controlled precisely through chat? | ⚠️ **No.** Lighting is baked into the 3D scene and can only be described in words to the image model |

## How the research progressed

<table>
<tr>
<td width="50%" valign="top">

### ① The free routes: 2.5D layers and model-written scenes

First we tried methods that run entirely on a local machine: using depth estimation to cut the image into layers for parallax, or having a large model read the image, write out the scene structure, and build it with geometry in code.

**Result:** at most about ±15° of rotation. Anything not visible in the original image has to be filled in, and the fill is blurry.

📖 [02 Single-image 2.5D](docs/lessons/02-single-image-2.5d.md) · [03 Model-written scenes](docs/lessons/03-vlm-scene-coding.md)<br>
▶ Online: [L1 layers](https://kinoward.github.io/world-model-imagegen-research/archive/l1-layers/index.en.html) · [L3 code-built scene](https://kinoward.github.io/world-model-imagegen-research/archive/l3-code-scene/index.en.html)

</td>
<td width="50%"><img src="docs/images/l1-l3.jpg" alt="Original image, layered version and code-built scene, each rotated 15°"></td>
</tr>
<tr>
<td valign="top">

### ② World models: let a model "imagine" what isn't visible

We switched to World Labs Atlas, which generated 19 views around the product covering the front, sides and back, then fused them into one 3D scene.

**Result:** the scene can be orbited 360°, and a scene takes about 30 seconds to build. The back is made up by the model, and we had to correct the camera pose and scale ourselves.

📖 [04 World model](docs/lessons/04-world-labs-atlas.md)

</td>
<td><img src="docs/images/views-19.jpg" alt="The 19 views generated by the world model"></td>
</tr>
<tr>
<td valign="top">

### ③ Splitting out the product in the browser and moving it freely

We render the 3D scene in three.js, split the product out as a separate object, and drag or rotate it in real-world centimeters.

**Result:** camera angle and placement can both be controlled precisely. But moving the product leaves a hole where it stood, and its shadow does not follow it.

📖 [05 Gaussian splats in three.js](docs/lessons/05-gaussian-splat-in-threejs.md)<br>
▶ Online: [3D demo](https://kinoward.github.io/world-model-imagegen-research/app/demo.en.html)

</td>
<td><img src="docs/images/world-model-viewer.jpg" alt="3D demo page: 1:1 viewport, preset camera angles and product moving"></td>
</tr>
</table>

### ④ Making the final image: 3D sets the camera, an image model adds the sharpness

The blurry view captured from the 3D scene and the original image are both given to an image model to redraw. The holes, shadows and blur are all fixed at this step, and the text on the bottle is spelled correctly.

📖 [06 From virtual view to final image](docs/lessons/06-render-to-final-image.md)

<div align="center">
<img src="docs/images/codex-pairs.jpg" alt="4 pairs of 3D views and final images" width="92%">
<br>
<sub>In each pair, the 3D view is on the left and the final image on the right: 30° left · 45° right · raised, looking down · bottle moved and rotated 35°</sub>
</div>

## Lessons learned

Each document stands on its own. It opens with a one-sentence conclusion; the body covers the method, measured data, pitfalls and limits; and it ends with links to related documents. All documents are in Chinese.

| # | Document | In one sentence |
|---|---|---|
| 01 | [Solution design](docs/lessons/01-solution-design.md) | 3D handles certainty, the image model handles realism; the world model is only a source of material |
| 02 | [Single-image 2.5D reconstruction](docs/lessons/02-single-image-2.5d.md) | A depth relief only turns about ±3°, layers reach ±10°, and pitch is even more fragile |
| 03 | [Model-written scenes](docs/lessons/03-vlm-scene-coding.md) | Models are good at understanding, not at measuring; leave understanding to the model and measuring to code |
| 04 | [World model: Atlas](docs/lessons/04-world-labs-atlas.md) | The draft tier is fast and cheap; camera pose and depth scale are the biggest pitfalls |
| 05 | [Gaussian splats in three.js](docs/lessons/05-gaussian-splat-in-threejs.md) | Splitting out the product with position rules makes it movable; shadows and lighting can't be changed |
| 06 | [From virtual view to final image](docs/lessons/06-render-to-final-image.md) | This step makes up for every weakness of the 3D scene, so the 3D doesn't need to be high resolution |
| 07 | [Cost](docs/lessons/07-cost.md) | A scene costs from about $0.55, paid once; quote prices from the official billing and actual charges |
| 08 | [Chat control](docs/lessons/08-chat-agent-control.md) | Camera and placement can be controlled precisely; lighting and individual props can't yet |
| 09 | [Research practices](docs/lessons/09-research-practices.md) | Base conclusions on measured screenshots and real bills; remove sensitive data before archiving process data |

**Suggested reading paths**

- **To understand the whole pipeline:** 01 → 04 → 05 → 06
- **To see why the cheaper routes weren't used:** 02 → 03 → 04
- **To judge whether this could become a product:** 07 → 08 → 01

## The lessons most worth keeping

1. **Don't make 3D chase photorealism.** The value of 3D is a controllable, reproducible camera and layout. Leave sharpness and texture to the image model; a low-cost draft scene is enough.
2. **What the original image doesn't show can only be imagined, not recovered.** That is the ceiling for layering and code-built scenes. World models get past it, but what they fill in isn't necessarily true.
3. **The AI understands, code measures.** Large models are good at understanding spatial relations; exact sizes and positions are more reliable when measured by code.
4. **Check the world model's inputs yourself.** When the product itself is tilted, the model mistakes it for a tilted camera, and rewriting the prompt doesn't fix this kind of error.
5. **Don't hand to AI what code can do.** Removing text, regular shapes and hard rule checks are fine in code; only large-area inpainting and aesthetic judgment need AI.
6. **Trust measurements over estimates.** Both the rotation estimates from the planning stage and the credit exchange rate were overturned by measurement.

## Open problems

- The 3D preview itself isn't sharp enough; the refined tier was never tried.
- The back and sides are made up by the model and don't represent the real product.
- Details aren't guaranteed to stay consistent across multiple final images.
- Image generation is slow: over ten minutes per image, and faster pay-per-use models were not compared.
- The chat agent was never connected: camera adjustments, screenshots and image generation were all done by hand.

## What's in the repository

| Folder | Contents |
|---|---|
| `app/` | Local web demo: the 3D scene viewer |
| `docs/lessons/` | Lesson documents, 9 in total |
| `docs/reproduce.md` | Running the demo, URL parameters, folder details and rerun steps |
| `pipeline/` | Scripts used in the research: preprocessing, world model calls, final image generation |
| `data/` | Research process data: requests and responses, generated views, 3D scenes, final images |
| `archive/` | Demo pages from the early routes |
| `inputs/` | Reference image |

All demo pages are online in English and Chinese at **[GitHub Pages](https://kinoward.github.io/world-model-imagegen-research/?lang=en)**; the 3D demo loads about 10 MB the first time. To run them locally, run `start.sh` from the project root. See [Run and reproduce](docs/reproduce.md) (in Chinese) for details.

## Contributors

<p>
  <img src="https://github.com/kinoward.png?size=96" width="40" height="40" align="middle" alt=""> &nbsp;<strong>Kino Ward</strong> · <a href="https://github.com/kinoward">@kinoward</a>
</p>

## Star history

<p align="center">
  <a href="https://www.star-history.com/?repos=kinoward%2Fworld-model-imagegen-research&amp;type=date">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/chart?repos=kinoward/world-model-imagegen-research&amp;type=date&amp;theme=dark">
      <img src="https://api.star-history.com/chart?repos=kinoward/world-model-imagegen-research&amp;type=date" width="680" alt="GitHub star count for world-model-imagegen-research by date">
    </picture>
  </a>
</p>

Star History updates this chart automatically. [Explore the interactive chart](https://www.star-history.com/?repos=kinoward%2Fworld-model-imagegen-research&type=date)

## License

[MIT](LICENSE)

---

<sub>The reference image is a product image of a third-party brand. Its copyright belongs to the original rights holder.</sub>
