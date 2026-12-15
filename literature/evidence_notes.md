# 初步证据笔记（仅基于 OpenAlex 返回摘要，尚未读全文）

筛选表：`literature_screen.csv`（53 条，7 个检索主题）。以下是与项目核心问题最直接相关的记录；摘要信息只作为立项线索，不能替代全文核对。

## 天然流体与矿石中的金属微粒/胶体

- **Detection of Gold Nanoparticles in Hydrothermal Fluids**（2019，DOI 10.5382/econgeo.2019.4636）：摘要指出金在热液中的迁移必须同时考虑溶解态与颗粒态；Au 纳米颗粒常通过 0.2 μm 滤膜，常规酸化前处理会把固体重新溶解，导致颗粒载量被低估。
- **Boiling-induced formation of colloidal gold in black smoker hydrothermal fluids**（2017，DOI 10.1130/g39492.1）：在 250–325°C 黑烟囱流体中发现 <50 nm 至 2 μm 的自然金颗粒，高温聚焦流体总金浓度 1.6–5.4 nM，沸腾喷口出现胶体金。
- **The role of nanoparticles in mediating element deposition and transport at hydrothermal vents**（2019，DOI 10.1016/j.gca.2019.06.045）：热液喷口流体中存在丰富纳米颗粒，需评估其对元素迁移与沉淀汇的影响。
- **Transient non-soluble noble metal transport in hydrothermal ore systems**（2025，DOI 10.1038/s41467-025-57740-7）：在 <400°C 浅成低温热液流体中观察到 5 nm–40 μm 的 Ag–Au–Cu–Pb(–Fe–Zn)–As–Sb–S–Se 硫化物/硫盐熔体包裹体，数值模型讨论颗粒流化与沉降搬运。
- **The hyper-enrichment of silver through the aggregation of silver sulfide nanoparticles**（2024，DOI 10.1038/s41467-024-54726-9）：天然样品显示高品位银矿石可由硫化银纳米颗粒聚集，经中间微米颗粒/枝晶到辉银矿，提出低浓度流体形成超高品位矿石的颗粒聚集路径。
- **Formation and Aggregation of Gold (Electrum) Nanoparticles in Epithermal Ores**（2017，DOI 10.3390/min7090163）：综述浅成低温矿床中 Au/electrum 纳米颗粒与胶体的形成、聚集假说。
- **Textural Evidence of Episodic Introduction of Metallic Nanoparticles into Bonanza Epithermal Ores**（2012，DOI 10.3390/min2030228）：提出高品位浅成低温矿中贵金属纳米颗粒/胶体聚集的结构证据，并指出不同硫化物表面性质可能不同。
- **Inferred pyrite growth via the particle attachment pathway in the presence of trace metals**（2023，DOI 10.7185/geochemlet.2318）：合成实验显示痕量金属加速黄铁矿形成并可能通过纳米颗粒附着路径生长。
- **Mobilization and agglomeration of uraninite nanoparticles**（2017，DOI 10.2138/am-2017-5984）：铀矿床蚀变带中观察到铀钇矿纳米颗粒单颗粒及团簇，指向纳米颗粒迁移/聚集。

## 对模型参数的启示

1. **对象体系聚焦**：首期最合适的体系是 **Au–Ag–S / 自然金–硫化物微粒的浅成低温热液体系**，因为已有天然流体、矿石结构与实验线索；Fe–Mn 或铀体系留作后续对照。
2. **粒径**：天然/实验观测跨越数 nm 到数十 μm，与模型 5 nm–1 mm 分箱范围一致；但 >10 μm 的聚集体沉降 Re 不在 Stokes 范围内，需要单独处理。
3. **盐度/表面电位/配体**：现有检索摘要未给出可直接用于 DLVO 标定的统一 ζ 电位/离子强度表，必须进行专门文献与实验核对。
4. **迁移/沉淀机制**：已有工作分别强调沸腾、流体混合、颗粒附着/聚集与硫化物熔体悬浮；项目需要把这些机制作为竞争假说而不是只验证单一机制。
