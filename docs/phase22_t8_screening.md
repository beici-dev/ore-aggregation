# Phase 22 报告：新候选 T8（Burgess Shale 型黑色页岩微生物 vs 胶体银富集）快速筛选

> 状态：Phase 20 组合的新增候选快速筛选（2026-12-16，v0.8.0 发布后续工作）。仅为 Crossref 元数据级筛选，不是系统综述；不保证“未被发现”或期刊接收。无新实验/测量。

## 1. 候选与入选理由

- **候选 T8**：*Microbial templating versus colloidal silver sulfide aggregation in Burgess Shale-type black shales: a coupled textural-isotope test*
- **与用户专业/方向契合**：矿床学（Burgess Shale 型银富集）、矿物学（纳米—微米 Ag 颗粒/Ag₂S）、同位素地球化学（Ag/S/C/N 同位素）、沉积学（黑色页岩微相、纹层、化石/粪化石、氧化还原）。
- **独立论文问题**：Burgess Shale 型黑色页岩中 Ag 颗粒/富集究竟来自微生物模板与生物富集，还是水柱 Ag₂S 纳米颗粒胶体聚集与沉降？用 FIB-SEM/TEM 结构、原位 S 同位素、有机 C/N 与 Ag 同位素跨微环境联合判别。
- **快速筛选判定**：通过（契合用户方向、有明确独立最小可发表单元与证伪测试、快速检索未发现直接同题“结构+同位素判别”研究）。因此加入 Phase 20 组合为 **T8**。

## 2. 快速筛选记录

- 使用 Crossref 公共 API 做 6 组检索（Burgess Shale silver enrichment；microbial silver enrichment black shale；silver sulfide nanoparticles black shale organic matter；silver isotope black shale；silver isotope organic matter sediment；black shale base metal enrichment sedimentology isotope），保存 36 条元数据记录：`literature/phase22_t8_screen.csv/json`。
- 6 个最近邻 DOI 已解析并保存：`literature/phase22_closest_works.json`（脚本 `src/screen_phase22.py` 校验全部解析成功）；摘要见 `results/phase22_t8_screen_summary.json`。
- 最近邻工作与差异：
  - Kimmig & Pratt 2022（DOI `10.1139/cjes-2021-0035`）：Burgess Shale 型矿床微生物介导 Ag 富集，依据结构/产状推断；未做 Ag 同位素或非生物胶体聚集定量比较。
  - Hess River 2015（DOI `10.4095/296333`）：中寒武世 Hess River 组黑色页岩贱金属富集区域背景。
  - Chai 2024（DOI `10.1038/s41467-024-54726-9`）：热液矿床 Ag₂S 纳米颗粒聚集，但非黑色页岩/微生物体系。
  - Ag 同位素综述 2020（DOI `10.1029/2020gc009097`）：矿石 Ag 同位素变化，未涉及 Burgess Shale/微生物 vs 胶体。
  - Se 同位素黑色页岩 2020（DOI `10.1016/j.gca.2019.12.016`）：氧化还原/水文控制黑色页岩 Se 富集与同位素，非 Ag 路径判别。
- 快速筛选局限：Crossref 检索结果可能有噪音、未做全文精读；正式立项前需系统综述与查新。

## 3. 是否加入 Phase 20 组合

- **已加入**：`results/phase20_opportunity_portfolio.csv` 与 `results/phase20_summary.json` 现包含 T1–T8 共 8 个方向；`docs/phase20_isotope_sediment_opportunities.md` 已补 T8 详细条目与更新后的总览。
- 层级：高风险高回报（可行性 3/5，主要风险为样品可及性、Ag 低含量与 Ag 同位素前处理）；内部均分 4.6（启发式，仅用于排序）。
- 第一个最小试点：获取 Burgess Shale 型富 Ag 剖面样品，先做 FIB-SEM/TEM 与空间关联统计，确认自生 Ag 纳米颗粒跨微相分布后再做同位素。

## 4. 复现

```bash
python src/screen_phase22.py
python src/run_phase20.py
python src/plot_phase20.py
python -m pytest tests -q
```

结果：`results/phase22_t8_screen_summary.json`、更新后的 `results/phase20_opportunity_portfolio.csv` / `phase20_summary.json`；筛选记录：`literature/phase22_t8_screen.csv/json`、`literature/phase22_closest_works.json`。
