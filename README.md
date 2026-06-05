# Oak Meeting AI — Workstream B: Competitor Intelligence Pipeline

> **Built for ThinkCol · HKU Capstone 2026**
>
> 自动竞品情报爬取 + 变化检测 + AI 分类 + 可视化看板

------------------------------------------------------------------------

## 目录

-   [Overview](#overview)
-   [架构](#架构)
-   [监测的竞品](#监测的竞品)
-   [前置要求](#前置要求)
-   [API Key 配置指南](#api-key-配置指南)
    -   [DeepSeek API（主要）](#deepseek-api主要)
    -   [Gemini API（备选）](#gemini-api备选)
    -   [没有 API Key 会怎样](#没有-api-key-会怎样)
-   [快速开始](#快速开始)
    -   [1. 克隆 & 环境变量](#1-克隆--环境变量)
    -   [2. 一键启动](#2-一键启动)
    -   [3. Python Pipeline 手动跑](#3-python-pipeline-手动跑)
    -   [4. React Dashboard](#4-react-dashboard)
-   [Makefile 命令速查](#makefile-命令速查)
-   [各模块详解](#各模块详解)
-   [数据流](#数据流)
-   [常见问题 & 排错](#常见问题--排错)
-   [项目结构](#项目结构)
-   [相关文档](#相关文档)

------------------------------------------------------------------------

## Overview {#overview}

Automated competitor monitoring system for [Oak Meeting AI](https://oakmeeting.ai).

Pipeline 每 12h 抓取 **19 个竞品**的公开页面，检测内容变化，用 **DeepSeek API**（备选 Gemini）进行分类，生成警报和可视化报告。

| 组件 | 技术栈 | 说明 |
|------------------------|------------------------|------------------------|
| Python Pipeline | Playwright, Requests, BeautifulSoup | 爬虫、Diff、分类、告警 |
| React Dashboard | Vite + React 18 + Tailwind + Recharts | 竞品情报可视化看板 |
| n8n (可选) | n8n Community Edition | 定时调度（每 12h） |

------------------------------------------------------------------------

## 架构 {#架构}

```         
┌─────────────────────────────────────────────────────────────────────┐
│                        n8n / Cron (Every 12h)                      │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      Python Pipeline (pipeline.py)                 │
│                                                                     │
│  ┌─────────────┐   ┌──────────────┐   ┌──────────────┐            │
│  │ Step 1:      │──▶│ Step 2:      │──▶│ Step 3:      │            │
│  │ Scrape Pages │   │ Diff Engine  │   │ RSS Feeds    │            │
│  └─────────────┘   └──────────────┘   └──────────────┘            │
│                           │                                         │
│                           ▼                                         │
│  ┌─────────────┐   ┌──────────────┐   ┌──────────────┐            │
│  │ Step 5:      │◀──│ Step 4:      │◀──│              │            │
│  │ Send Alerts  │   │ AI Classify  │   │              │            │
│  └─────────────┘   └──────────────┘   └──────────────┘            │
└─────────────────────────────────────────────────────────────────────┘
                           │
                           ▼
              ┌─────────────────────────┐
              │  React Dashboard (Vite) │
              └─────────────────────────┘
```

------------------------------------------------------------------------

## 监测的竞品 {#监测的竞品}

共 **19 个竞品**，分布在 3 个大类：

### 直接竞品 — 全球 (6)

Otter.ai · Fireflies.ai · Notta · Fathom · Granola · tl;dv

### 直接竞品 — 港澳/区域 (5)

Subanana · Karmet · VoiceAI · 通义听悟 · CantoSub AI

### 间接竞品 (8)

ChatGPT · Gemini · Claude · Manus · Microsoft Teams (Copilot) · Zoom AI Companion · Notion · Perplexity AI

------------------------------------------------------------------------

## 前置要求 {#前置要求}

| 组件                | 最低版本 | 建议版本                              |
|---------------------|----------|---------------------------------------|
| Python              | 3.9+     | 3.11+                                 |
| Node.js             | 18+      | 20 LTS                                |
| npm                 | 8+       | 10+                                   |
| Playwright Chromium | —        | 随 `playwright install chromium` 安装 |

确认版本：

``` bash
python3 --version
node --version
npm --version
```

> **macOS 首次使用者**：如果还没有装 Node.js 和 Python，建议用 Homebrew：
>
> ``` bash
> brew install node@20 python@3.11
> ```

------------------------------------------------------------------------

## API Key 配置指南 {#api-key-配置指南}

> **为什么需要 API Key？**
>
> Pipeline 抓取到竞品页面变化后，需要 AI 来理解变化的含义——是新功能上线？是降价？还是产品定位变化？这个步骤用的是 **DeepSeek API**（主要）或 **Google Gemini API**（备选）。没有 API Key 也能跑，但分类结果只靠关键词规则，准确度较低。

### DeepSeek API（主要） {#deepseek-api主要}

Pipeline 默认优先使用 DeepSeek，因为价格便宜、响应快（约 ¥1/百万 token）。

**申请步骤：**

1.  打开 [DeepSeek 开放平台](https://platform.deepseek.com/)
2.  注册/登录（支持邮箱或 GitHub 账号）
3.  进入 **API Keys** 页面
4.  点击 **Create API Key**
5.  复制生成的 `sk-xxx...` 格式的 Key

**配置到 .env：**

``` dotenv
# 打开 .env，找到这一行，替换成你的 key
DEEPSEEK_API_KEY=sk-你的真实key在这里
```

**在代码中的使用方式：**

``` python
# classifier.py 内部调用的逻辑（你不需要修改，了解即可）
from openai import OpenAI

client = OpenAI(
    api_key=DEEPSEEK_API_KEY,          # ← 从 .env 读取
    base_url="https://api.deepseek.com",
)
response = client.chat.completions.create(
    model="deepseek-chat",
    messages=[{"role": "user", "content": prompt}],
)
```

代码兼容 OpenAI 格式，所以用的是 `openai` Python 包。每次 Pipeline 运行时会调用这个接口，把竞品变化内容发给 DeepSeek 分析，返回分类结果。

### Gemini API（备选） {#gemini-api备选}

如果 DeepSeek 配置失败或没配，Pipeline 会自动尝试 Gemini。

**申请步骤：**

1.  打开 [Google AI Studio](https://aistudio.google.com/)
2.  用 Google 账号登录
3.  点击左侧 **Get API Key** → **Create API Key**
4.  选择 Google Cloud 项目（或新建一个）
5.  复制生成的 API Key

**配置到 .env：**

``` dotenv
# 打开 .env，找到这一行，替换成你的 key
GEMINI_API_KEY=AIza你的真实key在这里
```

**两种 API 都配了会怎样？**

DeepSeek 优先。如果 DeepSeek 调用失败（比如网络问题、余额不足），会自动 fallback 到 Gemini。两个都失败才走规则分类。

### 没有 API Key 会怎样？ {#没有-api-key-会怎样}

Pipeline 会跳转到 **规则分类（rule-based fallback）**：

-   优点：完全免费，无需任何 API
-   缺点：只靠关键词匹配（比如检测文本中是否有 "price"、"new"、"粤语" 等关键词），准确度不如 AI 分类，特别是对于语义微妙的变化（比如 "We are excited to announce..." 这种营销话术 vs 真正的新功能发布）

规则分类的代码在 `classifier.py` 的 `_rule_based_fallback()` 里，你可以根据实际效果自己优化关键词列表。

------------------------------------------------------------------------

## 快速开始 {#快速开始}

### 1. 克隆 & 环境变量

``` bash
cd workflow

# 复制环境变量模板
cp .env.example .env

# 编辑 .env，填入 API Key（至少配一个 DeepSeek 或 Gemini）
# 详见上面的「API Key 配置指南」
```

> ⚠️ `.env` 包含 API Key，已经加入 `.gitignore`，**不要提交到 git**。

### 2. 一键启动

项目根目录提供了 `.command` 文件（macOS 双击即可运行）： - **`run_pipeline.command`** — 跑 Pipeline（dry-run 模式） - **`start.command`** / **`start_dashboard.command`** — 启动 Dashboard

### 3. Python Pipeline 手动跑

``` bash
# 安装 Python 依赖
cd competitor-monitoring
pip install -r requirements.txt

# 安装 Playwright 浏览器（Chromium 够用）
playwright install chromium

# 跑一次（dry-run 模式，不发送告警）
python3 pipeline.py --dry-run

# 正式跑（发 Slack / Email 告警）
python3 pipeline.py
```

> **首次运行**会在 `competitor-monitoring/data/` 下自动创建状态文件目录。
>
> `--dry-run` 模式下日志照常输出，只是不会真的发消息。

### 4. React Dashboard

``` bash
cd dashboard
npm install
npm run dev
```

浏览器打开 `http://localhost:3000` 即可看到看板。

Dashboard 默认读取 `dashboard/public/data/` 下的 JSON 文件。如果还没跑过 Pipeline，sample data 也能用，不影响看板展示。

或者用 Makefile：

``` bash
make pipeline    # dry-run
make run        # 正式跑
make dashboard  # 启动看板
make full       # pipeline → 导出 → dashboard
```

------------------------------------------------------------------------

## Makefile 命令速查 {#makefile-命令速查}

| 命令             | 作用                             |
|------------------|----------------------------------|
| `make pipeline`  | Pipeline dry-run                 |
| `make run`       | Pipeline 正式运行（带告警）      |
| `make dashboard` | 启动 Dashboard (localhost:3000)  |
| `make n8n`       | 启动 n8n (localhost:5678)        |
| `make export`    | 导出 pipeline 数据到 Dashboard   |
| `make full`      | Pipeline + 导出 + Dashboard      |
| `make dev`       | 开发模式（Dashboard hot reload） |
| `make build`     | 构建 Dashboard 生产版本          |

------------------------------------------------------------------------

## 各模块详解 {#各模块详解}

### 爬虫 (`scrapers/`)

-   `competitors.py` — 竞品清单（名称、URL、分类）
-   `scraper.py` — 双重策略：静态页面用 `requests + BeautifulSoup`，JS 重页面用 Playwright

### 变化检测 (`change-detection/`)

-   `diff_engine.py` — 对比新内容与上次缓存状态，标记 \>1% 变化的内容
-   `feed_monitor.py` — 轮询竞品 RSS/Atom 博客

### AI 分类 (`classification/`)

-   `classifier.py` — 用 **DeepSeek API**（主）/ **Google Gemini**（备选）/ **规则分类**（兜底）进行分类
-   分类维度：类型 (pricing_change / new_feature / product_launch 等)、相关性 (high/medium/low)、紧急度 (immediate/short_term/monitor)

### 告警 (`alerts/`)

-   `alert_manager.py` — Slack Webhook + Email (SMTP) 两种渠道

### 定价提取

-   `pricing_baseline.py` — 定价基线建立
-   `pricing_extractor.py` — 定价页面数据提取（输出 JSON 到 `data/pricing/`）

### 数据导出

-   `data_export.py` — 将 pipeline 输出同步到 Dashboard 可读的 `dashboard/public/data/`

------------------------------------------------------------------------

## 数据流 {#数据流}

```         
Scraping → Diff Engine → Feed Monitor
                ↓
         AI Classification (DeepSeek/Gemini)
                ↓
         Alert Manager (Slack/Email)
                ↓
         Data Export → Dashboard
```

1.  **Scraping**: 每个竞品的目标页面被按计划抓取
2.  **Diff Engine**: 对比 `data/state/` 中的历史状态，标记变化
3.  **Feed Monitor**: 并行检查竞品 RSS/Atom 博客的新条目
4.  **AI 分类**: DeepSeek/Gemini 对变化进行分类和评级；无 API Key 时走规则分类
5.  **Alerts**: 高相关性变化触发 Slack/Email 通知
6.  **Dashboard**: 所有结果通过 `data_export.py` 同步到 React 看板

------------------------------------------------------------------------

## 常见问题 & 排错

### ❌ `ModuleNotFoundError: No module named 'playwright'`

→ 先 `pip install -r requirements.txt`，再 `playwright install chromium`

### ❌ Playwright 浏览器安装失败

``` bash
# 仅安装 Chromium（体积最小，够用）
playwright install chromium

# 如果还不行，试试系统依赖
npx playwright install-deps chromium
```

### ❌ DeepSeek / Gemini API key 报错

-   检查 `.env` 文件是否有正确的 API Key
-   确认 API Key 没有前后空格
-   DeepSeek 和 Gemini 只要配其中一个就行，优先 DeepSeek
-   两个都不配也能跑，只是分类走规则模式

### ❌ Dashboard 白屏

-   确认在 `dashboard/` 目录下执行了 `npm install`
-   检查终端是否有 Vite 编译错误
-   确认 Node 版本 ≥ 18

### ❌ `pip install` 报错 (macOS ARM/M1/M2/M3)

``` bash
# 确保 pip 是最新版
pip install --upgrade pip
```

### ❌ `.command` 文件双击没反应

``` bash
# 给执行权限
chmod +x *.command
```

### ❌ 想只看 Dashboard 不跑 Pipeline

Dashboard 自带 sample data，直接在 `dashboard/` 下 `npm install && npm run dev` 即可。

------------------------------------------------------------------------

## 项目结构 {#项目结构}

```         
workflow/
├── competitor-monitoring/        # 核心 Pipeline
│   ├── scrapers/
│   │   ├── competitors.py        # 竞品清单
│   │   └── scraper.py            # 爬虫引擎 (Playwright + Requests)
│   ├── change-detection/
│   │   ├── diff_engine.py        # 内容差异对比
│   │   └── feed_monitor.py       # RSS/Atom 订阅监控
│   ├── classification/
│   │   ├── classifier.py         # AI 分类 (DeepSeek / Gemini / 规则兜底)
│   │   └── prompts/              # 分类提示词模板
│   ├── alerts/
│   │   └── alert_manager.py      # Slack + Email 告警
│   ├── workflows/
│   │   └── competitor_pipeline_n8n.json  # n8n 工作流导出
│   ├── pipeline.py               # 主流程编排
│   ├── pricing_baseline.py       # 定价基线
│   ├── pricing_extractor.py      # 定价提取
│   ├── data_export.py            # 导出到 Dashboard
│   └── requirements.txt          # Python 依赖
├── dashboard/                    # React Dashboard (Vite)
│   ├── public/
│   │   ├── data/                 # 🔄 运行时生成的看板数据
│   │   └── sample-data/          # 示例数据（跑看板不需要 Pipeline）
│   ├── src/
│   │   ├── components/           # 通用组件
│   │   ├── pages/                # 页面 (Dashboard, CompetitorList, Changes, Pricing)
│   │   ├── App.jsx               # 主应用 + 路由
│   │   └── main.jsx              # 入口
│   └── package.json
├── data/                         # 运行时 pipeline 输出
│   ├── pipeline_output/          # pipeline JSON 快照
│   └── pricing/                  # 定价 JSON 数据
├── docs/
│   ├── ARCHITECTURE.md           # 架构设计
│   ├── RUNBOOK.md                # 运维手册
│   └── MAINTENANCE.md            # 维护 & 扩展指南
├── evaluation-reports/           # 手动竞品测评报告
├── sample-outputs/               # pipeline 示例输出
├── .env.example                  # 环境变量模板
├── .env                          # 实际环境变量（已 gitignore）
├── .gitignore
├── Makefile                      # 命令快捷入口
├── requirements.txt              # 根目录依赖重定向
├── start.command                 # macOS 双击启动看板
├── run_pipeline.command          # macOS 双击跑 Pipeline
└── start_dashboard.command       # macOS 双击启动看板
```

------------------------------------------------------------------------

## 相关文档 {#相关文档}

| 文档                                    | 用途                              |
|------------------------------------|------------------------------------|
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | 架构设计 & 数据流详情             |
| [RUNBOOK.md](docs/RUNBOOK.md)           | 运维操作手册（部署、监控、告警）  |
| [MAINTENANCE.md](docs/MAINTENANCE.md)   | 维护 & 扩展指南（加竞品、改分类） |
| [.env.example](.env.example)            | 环境变量模板 & 说明               |

------------------------------------------------------------------------

*Built for ThinkCol · Oak Meeting AI · HKU Capstone 2026*

🚗
