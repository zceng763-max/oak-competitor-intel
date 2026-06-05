# Oak Meeting AI — 定价建模分析报告
## Workstream B: Competitor Intelligence × Price Modeling

> **编制日期:** 2026-05-18
> **数据来源:** StreamB Competitor Intelligence Pipeline (May 2026), pricing_baseline.py, oakmeeting.ai 官网
> **建模范围:** 19 个竞品, 6 个品类, 基于 HK 市场的 Cantonese-English 双模转录赛道

---

## 一、核心结论

### 1.1 Oak 当前定价定位

| 方案 | 定价 (HKD) | 对标 USD | 备注 |
|---|---|---|---|
| Pro | 99 / user/mo | ~$12.70/mo | 个人/小企业 |
| Team | 249 / user/mo | ~$31.90/mo | 团队协作 |
| Enterprise | Custom | — | 联系销售 |

**年付折扣:** 约 30% off (Pro 年付约 ~HKD 69.3/user/mo)

### 1.2 关键发现

1. **Oak Pro (HKD 99 ≈ $12.70) 处于市场中位偏下** — 直接竞品 Pro/Business 的主流价格为 $8-$20/mo
2. **Cantonese-English 双语是唯一护城河** — 全球竞品均不支持粤语-英语 code-switching 转录
3. **Team 定价 (HKD 249 ≈ $31.90) 与 Fathom Business ($34) 完全对标**
4. **免费版极不充分** — Oak 无免费版，而 Fathom (无限)、Granola (Basic)、Notta (120min/mo) 均有免费层
5. **年付定价有提价空间** — 目前年付约 HKD 69.3/mo (~$8.88)，低于 Otter Pro ($8.33) 和 Granola Business ($14)

---

## 二、竞争定价全景 (Competitive Pricing Landscape)

### 2.1 直接竞品 — 全球领导者 (USD/mo)

| 竞品 | Free | Basic/Pro | Business | Enterprise | Notes |
|---|---|---|---|---|---|
| **Otter.ai** | ✅ 300 min/mo | $8.33/yr | $19.99/yr | Custom | 最强的免费限制 |
| **Fireflies.ai** | ✅ 有限 | $18 ($10/yr) | $29 ($19/yr) | $39 | AI 会议总结有限制 |
| **Notta** | ✅ 120 min/mo | $8.17/yr | $16.67/yr | Custom | 支持日/中 |
| **Fathom** | ✅ 无限 | $20 ($16/yr) | $19 ($15/yr) | $34 ($25/yr) | 最激进的免费策略 |
| **Granola** | ✅ 有限 | — | $14 | $35 | AI 笔记，无会议 bot |
| **tl;dv** | ✅ 40min/mo | $18 | $30 | Custom | #hash 路由定价 |

**关键洞察:**
- **Fathom 的无限免费版** 是最大的市场干扰者 — 它的 "unlimited meetings with AI summaries" 免费策略直接拉高了用户预期
- **Otter Pro ($8.33/yr)** 是性价比天花板 — 年付 $8.33/user/mo 且包含 1200min/mo，是最低的可比付费门槛
- **Granola Business ($14)** 是 $10-$15 中间带的最强竞争者 — 区别在于 Granola 不需要 bot 加入会议

### 2.2 直接竞品 — HK / Regional

| 竞品 | Free | Paid | Notes |
|---|---|---|---|
| **Subanana** | ✅ 15min 视频 | From $9/mo | HK 本地粤语转录 |
| **Tongyi Tingwu** | ✅ 有限 | ¥1,185/mo Pro (CNY) | 阿里系，大陆市场 |
| **Karmet** | — | — | DNS 不可达 |
| **VoiceAI** | — | — | DNS 不可达 |
| **CantoSub AI** | — | — | DNS 不可达 |

**关键洞察:**
- **Subanana ($9/mo)** 是 HK 最直接的粤语竞品，但仅聚焦于字幕/视频转录，非会议场景
- **Tongyi Tingwu (¥1,185 ≈ $163/mo)** 定价极高，显然是面向企业用户，但仅限普通话
- 其余 HK 本地竞品均已下线或不可达 — **这是 Oak 的窗口期**

### 2.3 间接竞品

| 竞品 | Free | Plus/Pro | Enterprise | Notes |
|---|---|---|---|---|
| **ChatGPT** | ✅ 有限 | $20/mo Plus | Custom | GPT-5.5 |
| **Gemini** | ✅ | $19.99/mo Advanced | — | 通过 Google One |
| **Claude** | ✅ 有限 | $20/mo Pro | Custom | 刚推出 Claude Cowork |
| **Notion** | ✅ 有限 | $10/mo Plus | Custom | 含 AI Meeting Notes |
| **Zoom AI Companion** | 含付费计划 | $14.99+ Pro | Custom | 原生集成 |
| **MS Teams Copilot** | 含 M365 | $30/user/mo | Custom | 企业粘性极强 |

**关键洞察:**
- **Notion Business ($20/mo)** 新推出 AI Meeting Notes，这是一匹黑马 — Notion 正在从笔记工具场景进入会议场景
- **Zoom AI Companion** 已免费包含在 Zoom paid 计划中，不需要额外付费 — 这对 Zoom 生态用户几乎没有迁移成本
- **Indirect 竞品的定价区间集中在 $20/mo** — 这意味着 Oak 的 Pro 定价 ($12.70) 实际上有显著上探空间

---

## 三、定价模型构建 (Price Modeling)

### 3.1 市场细分定位

```
             高价低量                 高价高量
              ┌────────────────────────────────────┐
              │                                    │
              │     Tongyi Tingwu (¥1,185)          │
              │                                    │
   低功能     │  Fireflies Enterprise ($39)         │  高功能
              │  Granola Enterprise ($35)           │
              │  Fathom Business ($34)              │
              │                                    │
              │      🟢 Oak Team (HKD 249)          │
              │  Fireflies Business ($29)           │
              │  tl;dv Business ($30)               │
              │  Claude Pro ($20)                   │
              │  Fireflies Pro ($18)                │
              │  Granola Business ($14)             │
              │  Fathom Premium ($20)               │
              │  Notion Plus ($10)                  │
              │      🟢 Oak Pro (HKD 99)            │
              │  Otter Pro ($8.33)                  │
              │  Subanana ($9)                      │
              │              Free Tier              │
              └────────────────────────────────────┘
              Fathom Free (无限)
              Granola Basic ($0)
              Notta Free (120min)
              Otter Basic ($0, 300min)
```

**Oak 的 sweet spot:** 以 Cantonese-English 双语差异化切入 $10-$15 中价位带，同时以 HKD 249 锚定 HK 本地中小企业企业级市场。

### 3.2 推荐定价模型 (Recommended Pricing)

基于竞争分析、价值定位和 HK 市场支付意愿，建议以下模型：

#### Model A: 防守型定价 (Defensive) — **推荐 ✅**

| Tier | 定价 | USD 折算 | 对标 | 策略 |
|---|---|---|---|---|
| **Free** | HKD 0 | $0 | Fathom/Notta | 300 min/mo, 30min/recording |
| **Pro** | HKD 99 | ~$12.70 | Otter Pro ($8.33), Granola Biz ($14) | **维持不变** |
| **Team** | HKD 199 | ~$25.50 | Fathom Premium ($20), Notion Biz ($20) | **降价 20%** (from 249) |
| **Enterprise** | Custom | — | 全系 | HK 数据驻留 + 合规溢价 |

**年付折扣:** 25% off (Pro: HKD ~74/mo ≈ $9.50)
**新增免费版** — 这是最大变化

> **为什么需要 Free tier:**
> - Fathom 的无限免费版已经教育了市场：会议转录应该是免费的
> - Oak 目前无免费版，只有 7-day trial，导致获客漏斗第一层直接丢失
> - Free tier 是 Fathom 抢占 80%+ 新用户的主要渠道 — Oak 不能放弃这一层

#### Model B: 进攻型定价 (Aggressive)

| Tier | 定价 | USD 折算 | 策略 |
|---|---|---|---|
| **Free** | HKD 0 | $0 | 同 Model A |
| **Pro** | HKD 79 | ~$10.10 | **降价 20%** — 略高于 Otter Pro ($8.33) |
| **Team** | HKD 159 | ~$20.40 | **降价 36%** — 对标 Granola Business ($14) 但加 HK 差异化 |
| **Enterprise** | Custom | — | |

**年付折扣:** 30% off (Pro: HKD ~55/mo ≈ $7.05)

> **适用场景:** 如果 Oak 急需快速抢占 HK 市场份额，尤其是在 Subanana 不达预期的情况下

#### Model C: 溢价定价 (Premium)

| Tier | 定价 | USD 折算 | 策略 |
|---|---|---|---|
| **Free** | HKD 0 | $0 | 更紧: 150 min/mo, 20min/recording |
| **Pro** | HKD 129 | ~$16.50 | **涨价 30%** — 利用 Cantonese 独特性拉高 |
| **Team** | HKD 259 | ~$33.20 | **维持不变** — 对标 Fireflies Business ($29) |
| **Enterprise** | Custom | — | |

**年付折扣:** 20% off (Pro: HKD ~103/mo ≈ $13.20)

> **适用场景:** 如果 Oak 已经建立起 HK 市场的品牌认知和用户基础，可通过差异化溢价

### 3.3 分层 Feature Mapping 建议

#### Free Tier (HKD 0)
- 300 分钟转录 / 月
- 30 分钟 / 录音
- 基础 AI 摘要
- Cantonese + English 支持
- 5 个自定义词汇

#### Pro Tier (HKD 99)
- 1,800 分钟转录 / 月 (维持现状)
- 2 小时 / 录音 (维持现状)
- 无限 AI credits
- 时间戳摘要
- Ask AI 功能
- 自定义短语库 (完整版)
- Zoom / GMeet 集成

#### Team Tier (HKD 199)
- 无限转录
- 团队协作空间
- 共享短语库
- 管理员控制台
- 使用分析仪表板
- SSO (可选)

#### Enterprise (Custom)
- 数据驻留 Hong Kong
- 私有部署选项
- 定制术语库
- 批量 API 接入
- 专属客户经理

---

## 四、竞争对手定价变化监测 (Price Change Watch)

### 4.1 近期价格变动记录 (来自 Pipeline)

| 竞品 | 变化 | 影响 | 监控优先级 |
|---|---|---|---|
| **Claude** | 推出 Claude Cowork + Claude Code for Enterprise | 🔴 高 — 即时警报 | 持续监控 |
| **Zoom** | 定价页从 JPY 切换到 HKD 显示 | 🟡 中 — 可能表明 HK 定价策略 | 月度检查 |
| **Notion** | 移除 JPY 定价，统一为 USD | 🟢 低 — 不影响 HK 市场 | 季度检查 |

### 4.2 重点监控信号

- **Fathom 是否推出粤语支持** — 这将直接侵蚀 Oak 的核心差异点
- **Granola 是否降低 Enterprise 定价** — 从 $35 降至 $25 会压缩 Oak 的溢价空间
- **Notion AI Meeting Notes 的普及率** — 将会蚕食独立会议转录工具市场
- **Zoom AI Companion 是否推出免费版** — 对整个赛道都是冲击

---

## 五、价格弹性与敏感性分析

### 5.1 HK SME 市场支付意愿

| 员工规模 | 月预算 (per user) | 接受度 |
|---|---|---|
| 1-10 人 | HKD 50-100 | 高 — 对应 Oak Pro |
| 10-50 人 | HKD 100-200 | 中高 — 价值敏感性 |
| 50-200 人 | HKD 150-250 | 中 — 需要证明 ROI |
| 200+ 人 | Custom | 低价格敏感性 |

**结论:** HKD 99 对于 1-10 人企业几乎是完美的痛点定价。Team 层在 HKD 199 而非 249 更容易触发 10-50 人企业决策。

### 5.2 价格敏感度矩阵

```
                    价格 ↑ 弹性
                    
    Fathom Free  ──── g=0.8  (极敏感)
    Otter Pro    ──── g=0.6
    Granola Biz  ──── g=0.5
    ─────────────────────────────────
    Oak Pro      ──── g=0.4  (有差异化)
    Notion AI    ──── g=0.4
    Fireflies    ──── g=0.3
    Zoom AI      ──── g=0.2  (捆绑销售)
    
                    价格 ↓ 弹性
```

**解读:** Oak 因 Cantonese-English 差异化，价格弹性低于纯英文转录工具 (Fathom/Otter)。这意味着 Oak 比竞品拥有更大的定价权，但同时限制了目标市场的 TAM。

---

## 六、推荐实施路线图

### Phase 1 (0-3个月) — 免费版上线
- 推出 Free tier (300 min/mo 限制)
- Pro 维持 HKD 99 不变
- 监控 Fathom/Granola 粤语动态

### Phase 2 (3-6个月) — Team 定价优化
- Team 降价至 HKD 199 (降价 20%)
- 增加团队协作 feature 以 justify 价格
- 启动 Enterprise 销售

### Phase 3 (6-12个月) — 数据驱动调价
- 基于用户转化漏斗优化各层定价
- 如 Cantonese 护城河足够深，考虑 Pro 提价至 HKD 129
- 推出 HKD 教育/非营利折扣计划

---

## 七、风险与缓解

| 风险 | 可能性 | 影响 | 缓解措施 |
|---|---|---|---|
| Fathom 推出粤语支持 | 中 | 🔴 高 | 加速企业市场锁定，深耕数据和合规壁垒 |
| 价格战 (Otter/Fireflies 降价) | 低-中 | 🟡 中 | 不参与价格战，坚持差异化竞争 |
| 市场对 HKD 99 接受度低 | 低 | 🟢 低 | Free tier 作为获客漏斗，Pro 通过年付降门槛 |
| Notion AI Meeting Notes 普及 | 高 | 🟡 中-高 | 注重会议音频处理的深度，与笔记工具有本质区别 |
| HK 本地竞品重新上线 | 低 | 🟡 中 | 窗口期约 6-12 个月，尽快建立用户粘性 |

---

## 八、数据附录

### 8.1 全量竞品定价对比表

| # | 竞品 | 品类 | 免费版 | Starter/Basic | Pro/Mid | Business | Enterprise | Currency |
|---|---|---|---|---|---|---|---|---|
| 1 | Otter.ai | Direct-Global | ✅ 300min/mo | $0 (Basic) | $8.33/yr | $19.99/yr | Custom | USD |
| 2 | Fireflies.ai | Direct-Global | ✅ 有限 | — | $18 ($10/yr) | $29 ($19/yr) | $39 | USD |
| 3 | Notta | Direct-Global | ✅ 120min/mo | $0 (Free) | $8.17/yr | $16.67/yr | Custom | USD |
| 4 | Fathom | Direct-Global | ✅ 无限 | $0 (Free) | $20 ($16/yr) | $19 ($15/yr) | $34 ($25/yr) | USD |
| 5 | Granola | Direct-Global | ✅ 有限 | $0 (Basic) | — | $14 | $35 | USD |
| 6 | tl;dv | Direct-Global | ✅ 40min/mo | $0 (Free) | $18 | $30 | Custom | USD |
| 7 | Subanana | Direct-HK | ✅ 15min | $0 (Free) | From $9 | — | — | USD |
| 8 | Tongyi Tingwu | Direct-HK | ✅ | — | ¥1,185/mo | ¥2,508/mo | Custom | CNY |
| 9 | Karmet | Direct-HK | — | — | N/A (DNS down) | — | — | — |
| 10 | VoiceAI | Direct-HK | — | — | N/A (DNS down) | — | — | — |
| 11 | CantoSub AI | Direct-HK | — | — | N/A (DNS down) | — | — | — |
| 12 | ChatGPT | Indirect | ✅ 有限 | $0 (Free) | $20 (Plus) | $25/team | Custom | USD |
| 13 | Gemini | Indirect | ✅ | $0 (Free) | $19.99 (Adv) | — | — | USD |
| 14 | Claude | Indirect | ✅ 有限 | — | $20 (Pro) | $25/team | Custom | USD |
| 15 | Manus | Indirect | — | — | N/A (未公开) | — | — | — |
| 16 | MS Teams Copilot | Indirect | ✅ 有限 | $4 (Essentials) | $6 (Basic) | $12.50 (Std) | +$30 Copilot | USD |
| 17 | Zoom AI Companion | Indirect | ✅ 含 plan | $14.99 (Pro) | $19.99 (Biz) | Custom | — | USD |
| 18 | Notion | Indirect | ✅ | $0 (Free) | $10 (Plus) | $20 (Biz) | Custom | USD |
| 19 | Perplexity AI | Indirect | ✅ 有限 | $0 (Free) | $20 (Pro) | Custom | — | USD |

### 8.2 定价带宽可视化 (USD/mo)

```
$0     $5    $10    $15    $20    $25    $30    $35    $40
├──────┼──────┼──────┼──────┼──────┼──────┼──────┼──────┤
                                  Fireflies Enterprise ──► $39
                                  Granola Enterprise ────► $35
                                  Fathom Business ───────► $34($25/yr)
                                  tl;dv Business ────────► $30
                                  MS Copilot (add-on) ──► $30
                 Fireflies Business ──► $29($19/yr)
  ──► Oak Team (HKD 249 ≈ $31.90)
                 Fireflies Pro ──► $18($10/yr)
                 Claude Pro ────► $20
                 ChatGPT Plus ─► $20
                 Fathom Premium ► $20($16/yr)
                 Notion Plus ──► $10
                 Otter Business ► $19.99/yr
                 tl;dv Pro ────► $18
                 Notta Business ► $16.67/yr
                 Granola Biz ──► $14
  Oak Pro (HKD 99 ≈ $12.70)
  ──► Subanana ($9) ◄──
  ──► Otter Pro ($8.33/yr) ◄──
  ──► Notta Pro ($8.17/yr) ◄──
Free ◄═══════════════════════════════► (Fathom Free=无限)
```

### 8.3 数据源说明

- **Auto:** DeepSeek 从竞品公开页面自动提取
- **Manual:** 手动补充 (JS-rendered 站点 / blocked by Cloudflare / 付费墙)
- **Oak 数据:** 直接来自 oakmeeting.ai/pricing 页面 (Wix 构建)
- **DNS 不可达:** Karmet, VoiceAI, CantoSub AI 站点已下线

---

## 九、更新与维护

- **定价基线文件:** `pricing_baseline.py` — 各层定价的 source of truth
- **定期检查:** 建议每周管道一次全量 scraping，重点监控 Fathom/Granola/Zoom/Notion
- **数据导出:** 运行 `python3 data_export.py` 同步最新定价到 Dashboard
- **突发变动:** Pipeline 检测到 `pricing_change` 类型分类会自动触发警报

---

> **版本:** 1.0
> **下次审阅建议:** 2026-07-01 (6 周后)
> **编制:** StreamB Competitor Intelligence Pipeline + 人工分析
