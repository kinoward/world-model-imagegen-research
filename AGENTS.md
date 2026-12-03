# AGENTS.md

给在这个仓库里工作的 AI agent 看的说明。项目介绍见 [README.md](README.md)，文档索引见 [llms.txt](llms.txt)，目录结构和复现命令见 [docs/reproduce.md](docs/reproduce.md)。

## 项目状态

- 这是一个**已经完成的公开技术调研**，不是产品，一般不再更新。不要新增功能、改结论或补实验，除非用户明确要求。
- 仓库公开，`main` 分支根目录直接发布到 GitHub Pages：https://kinoward.github.io/world-model-imagegen-research/

## 内容边界（公开仓库）

- 只写技术调研本身：做了什么、实测结果、成本、踩过的坑。不写产品规划、商业设想、"正式版会怎么做"，也不提任何未公开的项目或仓库。
- 不提交密钥和账号信息：Atlas API key 只放在本机 `pipeline/atlas/.wlt_key`（已在 `.gitignore`）。
- `data/atlas/operations/*.json` 里的账号 ID、项目 ID 已换成 `acct_REDACTED` / `proj_REDACTED`，签名下载链接已去掉。新增 Atlas 返回数据时按同样方式处理。

## 双语约定

- README：`README.md`（英文，默认）和 `README.zh-CN.md`（中文），两边内容要同步。
- 页面：入口页 `index.html` 用 `?lang=` 切换；其余页面中文是 `*.html`，英文是 `*.en.html`，脚本逻辑相同，改动要两边一起改。
- `docs/lessons/` 和 `docs/reproduce.md` 只有中文。

## 搜索引擎与 AI 可发现性

以下设置已经完成，不需要重复做：

| 项目 | 位置 / 状态 |
|---|---|
| 页面元数据 | 7 个页面都有 `description`、`canonical`、`hreflang`、Open Graph、Twitter card，以及指向根目录 `favicon.svg` 的网站图标；入口页另有 JSON-LD（`SoftwareSourceCode`） |
| 社交预览图 | `docs/images/social-preview.png`（1280×640），所有页面的 `og:image` 指向它；同一张图也已上传到 GitHub 仓库设置里的 Social preview |
| AI 摘要 | 根目录 `llms.txt`（llmstxt.org 格式，链接用相对路径） |
| 引用信息 | `CITATION.cff`（GitHub 显示 "Cite this repository"） |
| 站点地图 | `sitemap.xml`，列出 7 个页面和 `llms.txt` |
| Google | Search Console 网址前缀资源已用 `google6d45aa6be9177845.html` 验证，`sitemap.xml` 已提交，入口页已请求编入索引 |
| Bing 等 | 已通过 IndexNow 提交；密钥文件是 `a96eb4ed4f19631ef8558cee6d939564.txt` |
| GitHub | 20 个 topics（GitHub 上限 20）；Wiki 和 Projects 已关闭 |

**不要删除或改名**根目录的 `google6d45aa6be9177845.html` 和 `a96eb4ed4f19631ef8558cee6d939564.txt`，否则 Google 验证会失效、IndexNow 提交会被拒。

### 改动页面后要同步的地方

- **新增或删除页面**：更新 `sitemap.xml`、`llms.txt`、`docs/reproduce.md` 的页面表；新页面照现有页面补齐元数据（`canonical` 和 `og:url` 写完整的 Pages 网址，中英文页面互相写 `hreflang`）。
- **页面内容有实质改动**：把 `sitemap.xml` 里对应网址的 `<lastmod>` 改成当天日期；入口页有改动时同时改 JSON-LD 的 `dateModified`。
- **结论或数字变化**：同步 README 两个语言版本、`llms.txt` 的 Key findings、`CITATION.cff` 的 `abstract`。
- **推送并且 Pages 构建完成后**，可以用 IndexNow 通知 Bing 等搜索引擎（`keyLocation` 在子路径下，所以 `urlList` 只能是这个子路径下的网址）：

  ```bash
  curl -sS -X POST https://api.indexnow.org/indexnow \
    -H 'Content-Type: application/json; charset=utf-8' \
    -d '{"host":"kinoward.github.io",
         "key":"a96eb4ed4f19631ef8558cee6d939564",
         "keyLocation":"https://kinoward.github.io/world-model-imagegen-research/a96eb4ed4f19631ef8558cee6d939564.txt",
         "urlList":["https://kinoward.github.io/world-model-imagegen-research/"]}'
  ```

  返回 200 或 202 表示已接收。Google 不支持 IndexNow，需要用户在 Search Console 里操作，agent 无法代办。

### 已知情况

- `kinoward.github.io/robots.txt` 返回 404，Google 按"不限制抓取"处理，不需要处理。
- Search Console 里新提交的站点地图可能先显示"无法读取"，通常几小时到几天后自动变成"成功"。先用 `curl -I` 确认 `sitemap.xml` 返回 200、`application/xml`，没问题就等待，不要为此改文件。
- Bing Webmaster Tools 不支持子路径站点，所以 Bing 只走 IndexNow。

## 提交

- 只在用户要求时提交和推送；提交按改动拆细。
- 提交信息用 Conventional Commits 英文写法，常用 scope：`pages`、`app`、`archive`、`readme`、`reproduce`、`lessons`、`images`、`data`、`pipeline`。
- 推送后可以这样等 Pages 构建完成，再检查线上文件：

  ```bash
  gh api repos/kinoward/world-model-imagegen-research/pages/builds/latest --jq '.commit[0:7] + " " + .status'
  ```
