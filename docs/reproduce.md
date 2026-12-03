# 运行与复现

这里收集了 README 里不放的操作细节：启动网页 demo、URL 参数、目录结构，以及按调研顺序重跑各阶段的命令。

> 本项目是技术调研，已经完成，一般不再更新。下面的命令是调研结束时的状态。依赖的在线服务（three.js / Spark CDN、Atlas API、Codex CLI）可能已经变化。

---

## 在线预览

不用安装，直接打开 GitHub Pages：

| 页面 | 中文版 | 英文版 |
|---|---|---|
| 入口 | https://kinoward.github.io/world-model-imagegen-research/?lang=zh | `?lang=en` |
| 3D 验证页 | https://kinoward.github.io/world-model-imagegen-research/app/demo.html | `demo.en.html` |
| L1 深度分层 | https://kinoward.github.io/world-model-imagegen-research/archive/l1-layers/index.html | `index.en.html` |
| L3 代码建模 | https://kinoward.github.io/world-model-imagegen-research/archive/l3-code-scene/index.html | `index.en.html` |

入口页按浏览器语言自动显示中文或英文，`?lang=` 参数和页面上的切换按钮可以改。其余页面顶部有返回入口页和 GitHub 仓库的链接，以及中英文切换链接（切换时保留 URL 参数）。英文版是中文版的翻译，两版的脚本逻辑相同，改动时要两边一起改。

下面的 URL 参数在线上同样可用，例如 `https://kinoward.github.io/world-model-imagegen-research/app/demo.html?az=-30&el=10`。Pages 直接发布 `main` 分支的根目录，根目录的 `.nojekyll` 让 GitHub 原样托管文件。

## 启动本地网页 demo

```bash
./start.sh          # 默认端口 8080，会自动打开 3D 验证页；换端口写 ./start.sh 9000
```

3D 验证页（`app/demo.html`）展示 Atlas 重建的香水场景：360° 转动、拖动和旋转产品、19 个补出的视角、Codex 成品图对比。

- 只需要 macOS 自带的 `python3`。
- 3D 页面从 jsdelivr 加载 three.js 和 Spark，需要联网，首次加载约 10 MB。

### 3D 验证页的 URL 参数

例如 `http://localhost:8080/demo.html?az=-30&el=10&mx=-10&mz=-6&mr=35`：

| 参数 | 含义 |
|---|---|
| `az` / `el` | 相机方位角、俯仰角（度） |
| `mx` / `mz` | 产品左右、前后位移（cm，按瓶宽 9.5 cm 换算） |
| `mr` | 产品旋转角度（度） |

### 早期路线页面

L1、L3 两个早期页面可以直接在线打开（见上文）。在本机看时，它们通过 `fetch` 读取素材，直接双击 html 打不开，要进入对应目录启动静态服务：

```bash
cd archive/l1-layers && python3 -m http.server     # 或 archive/l3-code-scene
```

## 目录结构

```text
.
├── README.md                英文说明（默认）
├── README.zh-CN.md          中文说明
├── AGENTS.md                给 AI agent 的维护说明（内容边界、双语约定、搜索引擎设置）
├── CLAUDE.md                只引用 AGENTS.md，让 Claude Code 也读到同一份说明
├── index.html               GitHub Pages 入口页（中英文切换）
├── llms.txt                 给 AI 和搜索工具读的项目摘要与文档索引（llmstxt.org 格式）
├── sitemap.xml              Pages 页面清单
├── favicon.svg              网站图标（7 个页面共用）
├── CITATION.cff             引用信息（GitHub 显示为 Cite this repository）
├── google6d45aa6be9177845.html     Google Search Console 验证文件，不要删除
├── a96eb4ed4f19631ef8558cee6d939564.txt  IndexNow 密钥文件（向 Bing 等搜索引擎提交页面用），不要删除
├── start.sh                 一键启动本地网页 demo
├── app/                     网页 demo（3D 验证页）
│   ├── demo.html            Atlas 3D 场景：360° 预览、拆产品、挪动、Codex 对比
│   ├── demo.en.html         同上，英文版
│   └── assets/              3D 场景（scene.spz.txt）、19 个视角、成品图等素材
├── inputs/                  参考图（png 原图 + 脚本用的 jpg）
├── pipeline/                脚本
│   ├── prep/                去文字、抠瓶子、深度、分层、场景贴图、无头 Chrome 截图
│   ├── atlas/               Atlas API 客户端（只用 Python 标准库）+ 环绕机位生成
│   ├── codex/               成品图提示词 + 调用脚本
│   └── requirements.txt
├── data/                    调研过程数据（按阶段分）
│   ├── prep/                去文字图、瓶子遮罩、深度图、调试拼图
│   ├── atlas/
│   │   ├── requests/        发给 Atlas 的请求 JSON
│   │   ├── operations/      Atlas 返回结果（已去掉签名链接，账号和项目 ID 换成 REDACTED）
│   │   ├── views*/          补出的视角（views_a_offcenter 是偏心、作废的那一批）
│   │   ├── studio/          网页版 Studio 手动生成的视角和英文场景描述
│   │   ├── draft.spz        第一版草稿：8 个视角，±45°
│   │   ├── draft2.spz       第二版草稿：19 个视角，360°
│   │   └── geo.json         从点云量出的瓶心、墙面、台面位置
│   └── codex/               视角图（renders/）、成品图（*/final.png）、对比图
├── docs/
│   ├── lessons/             技术经验沉淀（9 篇）
│   ├── reproduce.md         本文
│   ├── atlas-api/           Atlas API 文档摘录（调研时下载）
│   └── images/              README 配图和社交预览图（social-preview.png）
└── archive/                 早期验证，不在网页 demo 里
    ├── l1-layers/           L1 深度分层视差（index.html 中文，index.en.html 英文）
    └── l3-code-scene/       L3 模型写场景描述 + 代码建模（同上）
```

## 重跑各阶段

### 1. 预处理（本机 CPU，免费）

```bash
python3 -m venv .venv && .venv/bin/pip install -r pipeline/requirements.txt
mkdir -p work && cp inputs/perfume.jpg work/
.venv/bin/python pipeline/prep/masks.py  work/perfume.jpg work/out            # 去文字 + 抠瓶子
# 深度模型需要自己下载：onnx-community/depth-anything-v2-small（Hugging Face）
.venv/bin/python pipeline/prep/depth.py  <model.onnx> work/out/no_text.jpg work/out/depth.png
.venv/bin/python pipeline/prep/layers.py work/out work/assets                   # L1 分层
.venv/bin/python pipeline/prep/scene_prep.py work/out pipeline/prep/scene_spec.json work/assets   # L3
```

`work/`、`.venv/` 和模型权重都不在仓库里，`.gitignore` 已忽略 `*.onnx`、`.venv/`。

### 2. Atlas 重建 3D 场景（会扣点）

调研用的 API key 已在平台上吊销。重跑前要在 Atlas 的 Developer → API keys 里新建一个，保存到 `pipeline/atlas/.wlt_key`，权限设为 600。这个文件已写进 `.gitignore`，不会被提交。

```bash
cd pipeline/atlas
python3 atlas_api.py upload <图片或 EXR>                       # 上传素材，返回 assetId
python3 atlas_api.py run images2PosedRGBD   req.json op.json   # 相机姿态，2 点
python3 atlas_api.py run atlasGenerate      req.json op.json   # 补视角，每个约 15 点
python3 atlas_api.py run posedImages2Splats req.json op.json   # 草稿（refine:false）500 点
```

- 请求 JSON 的写法参考 `data/atlas/requests/`。
- `mk_targets.py` 用来生成侧面和背面的环绕机位（`python3 mk_targets.py a|b`）。它从当前目录读取 `geo.json`、`gen.json` 等文件，要在放齐这些文件的目录里运行。
- 相机姿态和深度尺度要自己校正，原因见 [lessons/04](lessons/04-world-labs-atlas.md)。

### 3. Codex 出成品图（走 ChatGPT 订阅）

```bash
pipeline/codex/run.sh data/codex/renders/moved.png data/prep/no_text.jpg work/codex/moved
```

需要本机已安装 Codex CLI 并登录 ChatGPT 账号。每张约 11～12 分钟。
