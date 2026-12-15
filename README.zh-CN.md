# Twitter Scraper - X Scraper 防坑指南（中文）

> 面向中文用户的 `apidojo/tweet-scraper` 使用说明。
> 不是官方仓库，与 API Dojo / Apify 无隶属关系。
> 数据依据：Actor 官方 README + 21 条真实用户评价（截至 2026-12）。

## 先看结论

这个 Actor 能用，速度也快（139K 用户在用）。**但它在免费层有一组精心设计的陷阱，第一次用的人几乎必踩。**

如果你只想避开坑，记住三条：

1. **免费层不能用 API** —— 只能在网页控制台点着玩
2. **免费层每次最多返回 10 条** —— 你设 `maxItems: 100` 也没用
3. **标价 $0.40/1000 是付费层的价格** —— 免费层实际单价被抬高，21 条差评里 6 条在骂这个

---

## 一、价格陷阱（被骂最多）

### 官方标价

| 档位 | 月费 | 单价 |
|---|---|---|
| Free | $0 | 见下方说明 |
| Starter | $19/月 | $0.40 / 1000 tweets |
| Scale | $199/月 | $0.25 / 1000 tweets |
| Business | $999/月 | $0.10 / 1000 tweets |

**看起来很便宜，对吧？问题在免费层。**

### 差评里反复出现的坑

> "misleading — it says $0.40/1,000 tweets in the description but in reality it's $40/1,000"
> "A 100x price increase is certainly a choice"
> "Destroys your budget if you're on the free Apify plan"

**原因**：免费层的单价被设置为付费层的约 100 倍，用来防止滥用。$5 免费额度在这个单价下烧得极快。

**作者回复**（21 条里反复出现）：
> "The 100x price increase only applies to the free tier, it's meant to prevent abuse."
> "Clearly you haven't read the documentation."

说明写在 README 里，但绝大多数人不会先看。

### 避坑做法

- **要测试数据 → 直接用网页控制台的"Try for free"**，不要走 API
- **要正式调用 → 先订阅 Starter（$19）再跑**，单价立刻降到 $0.40/1000
- **跑之前先算成本**（见第三节）

---

## 二、免费层的其他限制（被骂第二多）

| 限制 | 数值 | 后果 |
|---|---|---|
| 每月运行次数 | 5 次 | 用完就没了 |
| 每次返回条数 | 10 条 | 设 `maxItems=100` 也只给 10 |
| API 调用 | **禁止** | 必须用网页控制台 |
| 每次查询最低要求 | 50 条 | 少于 50 条的查询不适合这个 Actor |

**典型差评**：

> "doesn't seem to work, I set it to 100 max, and I get 10 each time."
> "Asked for 10 tweets from 2 accounts, keeps only giving me 10 tweets for ONE."
> "not usable on a free tier via API."

**这不是 bug，是设计。** README 里写了："Free users can run the actor up to 5 times per month, with each run capped at a maximum of 10 items."

---

## 三、计费陷阱（最隐蔽）

### 按什么收费

这个 Actor 按 **Dataset items（结果条数）** 收费，不是按"成功的推文"收费。

**坑在哪**：某些情况下会返回占位数据，比如 `{ "noResults": true }`，这些也计入条数、也收费。

**真实差评**：

> "set max results to 20, got a dataset with 1005 'results' and only 5 actual real results. Charged ~$0.40 for 1000 results."
> "gives only 16 results and shows 1005 results, all the others are undefined."
> "gives 0 results and still charges $0.40."

作者承认旧版本曾返回 1000 个 demo 占位对象，说已修复。但差评显示用户仍在遇到。

### 成本速算

| 场景 | 计算 | 费用 |
|---|---|---|
| Starter + 1000 条真实数据 | 1000 × $0.40/1000 | $0.40 |
| Starter + 1005 条（含 5 条真数据） | 1005 × $0.40/1000 | $0.40 |
| 免费层 + 10 条 | 免费额度内，但单价约 $40/1000 | 约 $0.40 |
| 免费层 + $5 额度烧完 | — | $5 |

**结论**：跑之前先确认自己在哪个档位，按付费层单价算一次。

---

## 四、参数避坑

### `maxItems` 在免费层无效

README 写默认值 `Infinity`，但免费层强制截到 10。

**做法**：不要在免费层测批量。要测就订阅后测。

### `sort` 和 `until` 组合有坑

README 原文：
> "We have recently noticed lower result counts especially when using `until` in queries — you can also try removing `until`."

**做法**：结果偏少时，先把 `sort` 改成 `Top`，去掉 `until`，再试。

### `minItems` / 最低 50 条要求

README 明确："Each query must return at least 50 tweets."

少于 50 条的查询不要用它。作者推荐另一个 Actor：`Twitter Scraper Unlimited`（按事件计费，无最低要求）。

### `customMapFunction` 不能用来过滤

README 原文：
> "Custom map function is for data transformation — not for filtering. Filtering items may result in automatic restrictions."

想少拿数据，用查询条件，别用这个函数过滤。

---

## 五、什么时候该换别的 Actor

作者自己在 README 里列了这些场景，建议用 `Twitter Scraper Unlimited`：

- 抓单条推文
- 抓对话/回复串
- 查询可能少于 50 条结果
- 需要灵活、无限制的用法

**避坑原则**：这个 Actor 是为**大规模数据提取**设计的。小规模、单条、对话场景，用它就是浪费钱。

---

## 六、快速上手（付费用户）

```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_API_TOKEN>")

run_input = {
    "searchTerms": ["from:NASA"],
    "sort": "Latest",
    "maxItems": 1000,
}

run = client.actor("apidojo/tweet-scraper").call(run_input=run_input)

for item in client.dataset(run["defaultDatasetId"]).iterate_items():
    if item.get("noResults"):
        continue  # 跳过占位数据
    print(item.get("text"))
```

**关键一行**：`if item.get("noResults"): continue` —— 过滤占位数据，避免把假结果算进你的分析。

---

## 七、适合谁 / 不适合谁

| 适合 | 不适合 |
|---|---|
| 需要 10 万+ 条推文的研究者 | 只抓几条推文的人 |
| 有付费 Apify 账号的团队 | 只想免费试试的人 |
| 熟悉 Twitter 高级搜索语法 | 不会写查询的人（建议先用 Query Wizard） |
| 能接受数据偶尔缺失 | 要求 100% 完整数据的人 |

---

## 八、如果你还没 Apify 账号

用这个链接注册，可以支持本指南的持续更新（我们可能获得少量佣金，不影响你的价格）：

<!-- 联盟链接占位：申请 Apify Affiliate 后替换 -->
> 链接待更新

注册后有 **$5/月免费额度**，不需要信用卡。建议先在网页控制台试，别直接走 API。

---

## 九、配套工具

- **结果清洗脚本**（开发中）：自动过滤占位数据、统计真实条数、核算实际成本

---

## 免责声明

本指南基于公开信息和真实用户评价整理，不是官方文档。Actor 的功能、定价、限制可能随时变化，使用前请以 Apify Store 页面为准。

与 API Dojo 和 Apify 无隶属、授权或背书关系。

---

<!--
发布检查清单：
- [ ] 替换联盟链接占位符
- [ ] 核实当前定价是否仍为 $0.40/1000
- [ ] 核实免费层限制是否仍为 5 runs / 10 items
- [ ] 去除本注释块
-->
