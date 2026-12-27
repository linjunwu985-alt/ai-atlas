# AI ATLAS · 视觉志

一座可以慢慢逛的 AI 视觉博物馆：聚合全球 **316 件** AI 精品，分成 **9 座展馆**；**每页一个重点**，每件展品都有独立展签，**31 个 AI Skill 全部配单独绘制的原创插画**。第 09 展馆「多机器人总控」收录 14 个来自 GitHub 的开源项目，涵盖 Agent 总控台、多平台机器人、多实例编排与模型路由网关。

**线上地址**：<https://linjunwu985-alt.github.io/ai-atlas/>

![AI ATLAS 视觉志预览](assets/img/og.png)

## 这一版做了什么

旧版把 302 张卡片堆在同一片星图里，信息密度高，却很难停下来看。新版沿用参考模板的深空星野、钴蓝强调色、克制玻璃质感与胶囊按钮，把浏览方式重排为三层：

1. **首页**：一个星野首屏 + 九座展馆的海报入口（3×3）+ 特别展「31 个技能，31 幅亲手画的插画」。
2. **展馆页**（9 页）：每页只讲一个主题。顶部是展馆信息，接着是唯一的「馆长首选」，最后是本馆藏品的子类筛选网格。
3. **展品展签页**（316 页）：每页只讲一件藏品。大图在左，右边是导语、为什么收录、三个看点、适合人群、上手建议与信息卡；底部可切换同馆上一件 / 下一件。

另外还有：

- **多机器人总控（第 09 展馆）**：`rooms/control.html` 收录 14 个 GitHub 开源项目，分为「Agent 总控台 / 多平台机器人 / 总控与编排 / 模型路由网关」四个子类，回答「怎么用一个面板统一管理多个机器人、编程 Agent 与多家模型」。馆长首选为 Orca。
- **技能图鉴**：`rooms/skills.html` 专门展示 31 个 AI Skill。每个技能都有一幅 **1600×1000 原创插画**（矢量源文件在 `assets/skills/src/`），展签页可以一键在「原创插画」与「官网预览 / 旧版封面」之间切换。
- **站内搜索**：按 `⌘K` / `Ctrl K` / `/` 或点击导航搜索，按名称、子类、类型与说明加权检索。
- **我的藏品**：卡片和展签页都可以点亮心形收藏，收藏保存在浏览器 `localStorage`，不上传任何数据。
- **深 / 浅 / 跟随系统**：首屏 Canvas 会随主题重绘，偏好写入 `localStorage` 并在首次绘制前生效，无闪烁。
- **零第三方请求**：字体（自托管 Roboto Variable，OFL）、样式、脚本、图片全部本地化；没有统计脚本、外部字体或追踪代码。

## 数据与图像

| 项目 | 数量 | 说明 |
| --- | ---: | --- |
| 精选藏品 | 316 | 9 座展馆、51 个子类 |
| 展馆 | 9 | 导航与发现 / 模型与实验室 / AI Skill / 自动化工作流 / MCP 生态 / CLI 与编程智能体 / 排行榜与基准 / 隐藏宝藏 / 多机器人总控 |
| AI Skill 原创插画 | 31 | 为每个技能单独绘制、单独构图；WebP 成品 + SVG 矢量源 |
| 实拍 / 仓库卡片 / 官方预览 | 299 | 原站公开页面截图、GitHub 仓库卡片、官方看板截图、官方社交预览图 |
| 旧版原创星图封面 | 17 | 官网被登录墙或风控拦截时保留的明确标注封面，不冒充实拍 |

### 第 09 展馆「多机器人总控」收录清单

| 子类 | 项目 | GitHub | 用途 |
| --- | --- | --- | --- |
| Agent 总控台 | **Orca**（馆长首选） | `stablyai/orca` | Bot 舰队 + 多 Agent 编排，桌面 / 手机 / 远程运行时统一调度（约 21.7 万星） |
| Agent 总控台 | **VibeX** | `vibex-ai/vibex` | 本地优先工作台：59+ ACP Agent + 本地模型网关与路由组 |
| Agent 总控台 | **Paseo** | `getpaseo/paseo` | 多 Agent 并行开发环境，桌面 / 手机 / SSH 全端接管（约 2.9 万星） |
| Agent 总控台 | **Paradev**（原 Superset） | `ParadevAI/Paradev` | 一任务一 worktree，本地 / 云端并行跑 Agent（约 1.8 万星） |
| Agent 总控台 | **Claude Squad** | `smtg-ai/claude-squad` | 终端 TUI 管理多个编程 Agent，各自隔离 git workspace |
| Agent 总控台 | **Emdash Classic** | `generalaction/emdash` | 开源桌面 ADE：并行 Agent、工单派活、SSH 远程 |
| 多平台机器人 | **AstrBot** | `AstrBotDevs/AstrBot` | 多平台机器人 + 多模型 + 插件 + Agent 沙箱的统一 WebUI（约 4.9 万星） |
| 多平台机器人 | **LangBot** | `langbot-app/LangBot` | 模型、知识库、工作流、插件与多平台 Bot 一体化平台 |
| 多平台机器人 | **Koishi** | `koishijs/koishi` | 控制台 + 3000+ 插件的跨平台 TypeScript 机器人框架 |
| 多平台机器人 | **NoneBot2** | `nonebot/nonebot2` | Python 异步多平台机器人框架，一套插件适配多协议 |
| 总控与编排 | **AstrBot Launcher** | `AstrBotDevs/astrbot-launcher` | AstrBot 多实例图形化总控：隔离环境、启停升级与备份 |
| 总控与编排 | **Edict · 三省六部** | `cft0808/edict` | 12 个角色 Agent 的多智能体总控看板，支持逐 Agent 切模型与审核 |
| 模型路由网关 | **New API** | `QuantumNous/new-api` | 自托管 LLM 统一网关：渠道、令牌、路由、用量与成本 |
| 模型路由网关 | **GPT-Load** | `tbphp/gpt-load` | 多通道多凭据 AI 网关：权重调度、重试冷却、日志与用量估算 |

> GitHub Star 数为 2026-12-27 / 28 快照；开源项目迭代很快，功能与协议以各仓库最新说明为准。

每件展品的展签底部与 `data/assets.json` 都标明图像类型、来源与版权说明。截图、标识与预览图版权归原站所有，这里仅用于索引、介绍与评论；如权利人希望移除某张图片，欢迎提 Issue。

## 页面结构

```text
index.html                 首页：星野首屏 + 九座展馆（3×3）+ 特别展
rooms/
  nav.html                 01 导航与发现
  models.html              02 模型与实验室
  skills.html              03 AI Skill（31 幅原创插画）
  workflow.html            04 自动化工作流
  mcp.html                 05 MCP 生态
  cli.html                 06 CLI 与编程智能体
  rank.html                07 排行榜与基准
  more.html                08 隐藏宝藏
  control.html             09 多机器人总控（14 个 GitHub 开源项目）
exhibits/<slug>.html       316 个独立展签页
collection.html            我的藏品（本地收藏）
about.html                 关于这本图鉴
404.html                   404
data/
  items.json               全站内容源（316 条结构化数据）
  assets.json              图片清单与来源标注
  atlas-data.js            由脚本生成，供搜索与收藏使用
  stars.json               GitHub Star 快照
assets/
  css/site.css             视觉系统与全部页面样式
  js/hero.js               首屏星野 / 点阵星球 Canvas
  js/site.js               主题、导航、搜索、筛选、收藏、展签切换
  skills/src/*.svg         31 幅原创插画的矢量源文件
  skills/*.webp            1600×1000 成品与 800×500 缩略图
  shots/                   实拍截图 / 仓库卡片 / 官方预览
  covers/                  旧版原创星图封面
  fonts/                   Roboto Variable
scripts/
  draw_skills.py           31 幅原创插画的绘制脚本（纯 Python 生成 SVG）
  render_skill_plates.mjs  用无头 Chrome 把 SVG 光栅化为 PNG
  convert_plates.py        转为优化后的 WebP 双尺寸
  build_site.py            生成全部 HTML、atlas-data.js、sitemap、robots、llms.txt
  og.html                  1200×630 分享图源文件
sitemap.xml / robots.txt / llms.txt
```

## 本地预览

站点是纯静态 HTML / CSS / JS，不需要安装任何依赖：

```sh
python3 -m http.server 8080
# 打开 http://127.0.0.1:8080/
```

## 修改内容与重新生成

1. **改条目**：编辑 `data/items.json`（`slug` 唯一；`cat` 取 `nav / models / skills / workflow / mcp / cli / rank / more / control`）。发布前请先看 `scripts/build_site.py` 顶部的 `LEADS`（各馆馆长首选）、`ROOM_COVERS`（单图展馆封面）与 `CONTROL_COVER`（多机器人总控拼贴封面）。页面里的藏品数、展馆数、子类数、页脚与关于页均由数据自动计算，无需手改。
2. **重新生成页面**：

   ```sh
   python3 scripts/build_site.py
   ```

   会重新生成首页、9 个展馆页、316 个展签页、收藏页、关于页、404、`data/atlas-data.js`、`data/assets.json` 的图片与技能插画字段、`sitemap.xml`、`robots.txt` 与 `llms.txt`。
3. **改原创插画**：编辑 `scripts/draw_skills.py` 中对应函数，然后执行：

   ```sh
   python3 scripts/draw_skills.py
   node scripts/render_skill_plates.mjs   # 需要 Playwright + 本机 Chrome
   python3 scripts/convert_plates.py      # 需要 Pillow
   python3 scripts/build_site.py
   ```

   光栅化脚本默认从 `/Users/mac/.local/lib/node_modules` 加载 Playwright，也可以用环境变量 `PLAYWRIGHT_MODULE` 指定模块路径。

## 设计语言

- 首屏的星野、点阵地平线星球、轨道弧线与滚动视差，是对参考模板首页 Hero Canvas 的独立 Canvas 重写（`assets/js/hero.js`）。
- 设计语言参考开源个人博客模板 [Mica · personal-blog-template](https://github.com/wekobear/personal-blog-template)（MIT）：深空底色、钴蓝强调色、玻璃导航、胶囊按钮、分段主题控件、巨型描边字标、克制的留白与 Roboto Variable 字体。
- 本仓库不依赖 Next.js 或任何运行时框架，全部页面在构建期生成，直接由 GitHub Pages 托管。

## 部署

GitHub Pages 从 `main` 分支根目录直接发布（`.nojekyll` 已就位，所有资源使用相对路径，可部署在任意子路径）。更新后提交并推送即可：

```sh
git add -A
git commit -m "Redesign AI ATLAS as a visual atlas"
git push origin main
```

## 许可与致谢

- 站点代码与 31 幅 AI Skill 原创插画：MIT（见 [LICENSE](LICENSE)）。
- 设计语言参考：[Mica · personal-blog-template](https://github.com/wekobear/personal-blog-template)（MIT）。
- Roboto Variable 字体：SIL Open Font License 1.1。
- 截图、标识与预览图版权归各自原站所有，仅用于索引、介绍与评论。
