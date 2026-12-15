# 文献筛选索引

`literature_screen.csv` 是通过 OpenAlex API 按 7 个主题检索得到的 53 条去重记录（每主题最多 8 条），字段包括标题、年份、DOI、期刊、被引数、摘要片段和 OpenAlex URL。

- 这是**检索索引**，不是全文综述；尚未逐篇核对方法、样品、参数和结论。
- 当前筛选结果：53 条记录，51 条带 DOI，0 条标记撤稿（以 OpenAlex 返回为准）。
- 下一步：按 CHARTER 的 3 个子问题建立 30–50 篇核心文献表，记录体系（金属/配体/温压/pH/Eh/盐度）、方法、关键参数与局限。
- `web_evidence_excerpts.json`：Phase 11 增补的 3 个网络核验来源摘录（Liu et al. 2019 摘要、Barton 2019 论文段落、Bhuyan & Panigrahi 2026 开放页面，2026-12-16 获取）；仍不是系统全文综述。
