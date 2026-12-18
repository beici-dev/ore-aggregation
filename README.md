# 物以类聚：流体中成矿微粒的聚集—输运—定位—放大机制

**Project AGGREGATE**（v0.10.0 发布；主工作论文 v0.9.0 整合 Phase 1–25，并附 I6 最小通道化下界四轮探索报告）

**核心问题：** 流体中的成矿物质能否通过微粒聚集，而不是仅靠溶解态离子/分子富集与沉淀，实现超常富集，并在流体构造动力学作用下放大为大规模成矿？

**当前状态：** v0.9.0 主工作论文整合 Phase 1–25（v0.8.0 基线为 Phase 1–14；v0.9.0 新增 Phase 15 分形/多孔絮体沉降、Phase 16 非均一快速路径旅行时间与部分通道化界限、Phase 17 $\\alpha$ × 分形维数 × 非均一旅行时间联合筛选、Phase 18 证据缺口矩阵与预注册验证方案（全部协议尚未开始）、Phase 19 首批 8 个独立论文级科研机会组合、Phase 20 面向矿物学岩石学矿床学/同位素地球化学和沉积学的 8 个定制研究方向（含 Phase 22 新增 T8）、Phase 21 T3 检测功效设计、Phase 22 T8 快速筛选、Phase 23–24 T1 沉降—平流与聚集—沉降耦合相图、Phase 25 T1 降阶双向耦合输运），详见 `docs/phase15_report.md`–`docs/phase18_validation_protocol.md`、`docs/phase19_research_opportunities.md`、`docs/phase20_isotope_sediment_opportunities.md`、`docs/phase22_t8_screening.md`、`docs/phase23_t1_transport_scaling.md`、`docs/phase24_t1_coupled_phase_diagram.md` 与 `docs/phase25_t1_two_way_coupling.md`。**v0.10.0 发布新增 I6 最小通道化下界四轮独立探索报告**（`i6_channelization_bound/`；不改动主工作论文正文，不改变已审计的 439 个数字）：前两轮参数扫描与无量纲主曲线、第三轮剪切/路径长度扩展与 $L^*/b$ 判据、第四轮二维 Darcy 流线 + 准稳态再悬浮/永久埋藏与天然脉系对比。**所有结果仍是探索性模型约束，不是自然发现，未经同行评审，也不构成矿床预测。**

![图 1. Phase 1 聚集—剪切—浓度参数扫描](figures/phase1_regimes.png)

*图 1. Phase 1 探索性参数扫描：不同剪切率与浓度下粒径大于 1 μm 的聚集体质量分数（模型结果，非天然样品实测数据）。全部图件颜色已统一为经色觉缺陷与明度差审计的语义色板；数据与绘图脚本分离，编号可追溯至 `results/`。*

## 文件

- `CHARTER.md`：研究宪章、三个子问题、假说与证伪标准
- `RESEARCH_PLAN.md`：12 个月路线图
- `PROPOSAL.md`：一页中文提案
- `MANUSCRIPT.md`：v0.9.0 工作论文（方法、结果、局限；编号数字可经 `src/audit_manuscript.py` 追溯到 `results/`）
- `build/paper.docx`、`build/paper.pdf`：工作论文编译稿（由 `MANUSCRIPT.md` 生成，v0.9.0 含 24 幅图）
- `docs/phase1_report.md`：Phase 1 模型、结果与局限
- `docs/phase2_report.md`：Phase 2 1D 流动—聚集—沉降结果与局限
- `docs/phase3_dlvo_report.md`：Phase 3 DLVO 筛选与流体化学约束
- `docs/phase4_report.md`：Phase 4 DLVO—输运耦合可行域
- `docs/phase5_report.md`：Phase 5 周期性流动（断层阀运动学代理）结果与局限
- `docs/phase6_report.md`：Phase 6 二维 Darcy 断层阀耦合与时间尺度约束
- `docs/phase7_report.md`：Phase 7 跨越尺度差距的候选机制检验与求解器回归验证
- `docs/phase8_report.md`：Phase 8 单因素参数敏感性与分箱分辨率审计
- `docs/phase9_report.md`：Phase 9 高分辨率收敛与联合 LHS 不确定性审计
- `docs/phase10_report.md`：Phase 10 文献证据约束审计与模型参数对照
- `docs/phase11_report.md`：Phase 11 网络核验证据更新与 DLVO/断层阀一致性检查
- `docs/phase12_report.md`：Phase 12 全文/网络核验参数提取与 Au vs Ag 目标体系筛选
- `docs/phase13_report.md`：Phase 13 Ag-first（Poshan 型 ~130 °C）基准更新
- `docs/phase14_report.md`：Phase 14 CCC 经验代理与高盐自然流体稳定性情景
- `docs/phase15_report.md`：Phase 15 分形/多孔絮体有效密度沉降敏感性
- `docs/phase16_report.md`：Phase 16 非均一快速路径旅行时间与部分通道化界限
- `docs/phase17_report.md`：Phase 17 α × 分形维数 × 非均一旅行时间联合筛选
- `docs/phase18_validation_protocol.md`：Phase 18 证据缺口矩阵与预注册验证方案（无新实验）
- `docs/phase19_research_opportunities.md`：Phase 19 独立论文级科研机会组合（8 个方向，含快速新颖性筛选）
- `docs/phase20_isotope_sediment_opportunities.md`：Phase 20 面向同位素地球化学+沉积学+矿床学的 8 个定制独立论文方向（含 T8）
- `docs/phase22_t8_screening.md`：Phase 22 新候选 T8 快速筛选记录（Burgess Shale 型黑色页岩微生物 vs 胶体银富集）
- `docs/phase23_t1_transport_scaling.md`：Phase 23 T1 沉积容矿胶体硫化物沉降—平流尺度筛查（无新测量）
- `docs/phase24_t1_coupled_phase_diagram.md`：Phase 24 T1 聚集—平流—沉降耦合相图（无新测量）
- `docs/phase25_t1_two_way_coupling.md`：Phase 25 T1 降阶双向耦合聚集—沉降输运（无新测量）
- `docs/phase21_t3_detection_design.md`：Phase 21 T3 颗粒附着碳酸盐团簇同位素的检测功效与分阶段实验设计（无新测量）
- `i6_channelization_bound/`：I6 最小通道化下界四轮探索（v0.10.0 新增）：报告 `README.md`、`SCALING.md`、`SHEAR_LENGTH.md`、`round4_2d_resuspension/ROUND4_2D_RESUSPENSION.md`，代码、结果与图件；第四轮直接检验 I6 证伪条件并对比天然脉系几何
- `tests/test_i6_round4.py`：第四轮质量守恒顶箱聚集回归测试（零沉积总质量守恒）
- `literature/web_evidence_excerpts.json`：网络核验来源的引文摘录（2026-12-16 获取）
- `literature/fulltext_evidence_excerpts.json`：Phase 12 开放获取全文/作者稿的引文摘录（2026-12-16 获取）
- `literature/literature_screen.csv`：OpenAlex 元数据筛选表（53 条，未逐篇全文核对）
- `literature/evidence_notes.md`：初步证据笔记（天然 Au/Ag 微粒与聚集线索）
- `src/aggregation.py`：分段 Smoluchowski 模型（Brownian + shear + differential settling）
- `src/transport.py`：1D 栓塞流聚集—沉降输运模型
- `src/dlvo.py`：筛选级 DLVO 能垒与黏附效率模型
- `src/valve.py`：周期性流动（断层阀运动学代理） Lagrange 颗粒模型
- `src/darcy_valve.py`：二维单相瞬态 Darcy 断层阀模型
- `src/run_phase1.py`、`src/run_phase2.py`、`src/run_phase3.py`、`src/run_phase4.py`、`src/run_phase5.py`、`src/run_phase6.py`、`src/run_phase7.py`、`src/run_phase8.py`、`src/run_phase9.py`、`src/run_phase10.py`、`src/run_phase11.py`、`src/run_phase12.py`、`src/run_phase13.py`、`src/run_phase14.py`、`src/run_phase15.py`、`src/run_phase16.py`、`src/run_phase17.py`、`src/run_phase18.py`、`src/run_phase19.py`、`src/run_phase20.py`、`src/run_phase21.py`、`src/run_phase23.py`、`src/run_phase24.py`、`src/run_phase25.py`、`src/screen_phase19.py`、`src/screen_phase20.py`、`src/screen_phase22.py`、`src/plot_phase1.py`、`src/plot_phase2.py`、`src/plot_phase3.py`、`src/plot_phase4.py`、`src/plot_phase5.py`、`src/plot_phase6.py`、`src/plot_phase7.py`、`src/plot_phase8.py`、`src/plot_phase9.py`、`src/plot_phase10.py`、`src/plot_phase11.py`、`src/plot_phase12.py`、`src/plot_phase13.py`、`src/plot_phase14.py`、`src/plot_phase15.py`、`src/plot_phase16.py`、`src/plot_phase17.py`、`src/plot_phase18.py`、`src/plot_phase19.py`、`src/plot_phase20.py`、`src/plot_phase21.py`、`src/plot_phase23.py`、`src/plot_phase24.py`、`src/plot_phase25.py`：参数扫描、证据审计与作图
- `src/audit_manuscript.py`：论文数字—结果文件追溯检查
- `tests/test_aggregation.py`、`tests/test_transport.py`、`tests/test_dlvo.py`、`tests/test_valve.py`、`tests/test_darcy.py`：质量守恒、零黏附、核函数、Debye 长度、周期流与二维断层阀测试
- `results/`、`figures/`：可复现结果与图

## Phase 1 关键观察

- 在 $C_0=1$ mg L$^{-1}$、5 nm 单体、30 min 条件下，即使 $\alpha=1$ 且 $G=100$ s$^{-1}$，$>1\ \mu$m 聚集体质量分数也仅约 $10^{-6}$；
- 在 $C_0=10$ mg L$^{-1}$、$\alpha=1$ 时，$G=1$ 和 $G=100$ s$^{-1}$ 的 $>1\ \mu$m 质量分数分别为 0.026 和 0.161；
- 90 个网格点中只有 5 个点超过 0.01；质量守恒最大相对误差约 $1.0\times10^{-9}$。
- 解释：微粒聚集路径的可行性高度依赖颗粒负载、黏附效率和有效停留时间；下一步需要 DLVO/表面化学约束和断层阀耦合。

## Phase 2 关键观察

- 在 $10$ mg L$^{-1}$、$\alpha=1$、$G=100$ s$^{-1}$、$H=1$ mm 下扫描停留时间 $T\in[10,86400]$ s：
  - $T=205$ s 时总保留率 0.299，但沉积物下游半段占 62.9%（等效一阶溶解沉淀 45.6%）；
  - $T=562$ s 时总保留率 0.765，下游半段占 43.1%（等效 32.6%），下游半段绝对回收率最大约 0.330；
  - $T=1538$ s 时保留率 0.979，但沉积转向入口附近（下游半段 10.8%，等效 12.7%）。
- 解释：存在一个有限的“下游聚焦窗口”；停留时间过短则沉积量太小，过长则在入口附近过早沉完。这是对断层阀脉动持续时间的一个可检验假说。
- 质量守恒最大相对误差 $1.56\times10^{-5}$；图见 `figures/phase2_transport.png`、`figures/phase2_profiles.png`。

## Phase 3 关键观察

- 5 nm 等球、250°C、$A_H=10^{-20}$ J、$\varepsilon_r=30$ 的 DLVO 筛选：165 个 $(I,|\psi|)$ 点中，$\alpha\ge0.1$ 有 117 点，$\alpha\ge0.01$ 有 149 点，最小 $\alpha\approx8.3\times10^{-4}$。
- 高表面电位会显著压低黏附效率：$I=0.1$ M 时，$|\psi|=60$ mV 给出 $\alpha\approx0.337$，$|\psi|=80$ mV 降到 $\alpha\approx0.077$；低盐度 $I=0.001$ M、$|\psi|=80$ mV 时 $\alpha\approx0.012$。
- 这与 Phase 1 的浓度/黏附门槛相交：流体化学若使 $|\psi|$ 高或盐度低，微粒聚集—沉降路径会被 DLVO 能垒进一步抑制。
- DLVO 参数尚未标定，仅提出待验证的物理化学窗口；图见 `figures/phase3_dlvo_alpha.png`。

## Phase 4 关键观察

- 将 DLVO 的 $\alpha(I,|\psi|)$ 输入 Phase 2 输运模型（$C_0=10$ mg L$^{-1}$、$G=100$ s$^{-1}$、$T=562$ s、$H=1$ mm），扫描 99 个化学点：
  - 下游半段回收率 $>0.1$ 有 83 点，总保留率 $>0.5$ 有 60 点，最大下游半段回收率 0.333；
  - $|\psi|=100$ mV、$I=0.001$ M 时 $\alpha\approx8.3\times10^{-4}$，下游半段回收率仅 0.012；
  - $|\psi|=80$ mV 时从 $I=0.001$ M 提高到 $I=1$ M，下游半段回收率由 0.065 升至 0.327。
- 这给出一个可检验的化学窗口假说；参数未标定，不能作为自然结论。图见 `figures/phase4_viability.png`。
- 首期对象体系建议聚焦 Au–Ag–S 浅成低温热液体系，依据见 `literature/evidence_notes.md`。

## Phase 5 关键观察

- 以方波周期流动作为断层阀运动学代理（$T=562$ s、$C_0=10$ mg L$^{-1}$、$G_{\\mathrm{mean}}=100$ s$^{-1}$、$H=1$ mm），扫描 21 个 $(f, P/T)$ 组合：
  - 稳定基线：保留率 0.7655、下游半段占比 0.4313、下游半段回收率 0.3302；
  - 最大下游半段回收率出现在 $f=0.25$、$P/T=1$：0.3798（保留率 0.7603、下游占比 0.4995、相对基线 +0.0496）；
  - 长闭合期反而降低绝对回收率：$f=0.25$、$P/T=8$ 时保留率 0.2893、回收率 0.1676，但下游占比较高（0.5794）。
- 黏附效率敏感性：$\alpha=0.1$ 时脉动没有正收益（$f=0.25$、$P/T=4$ 回收率 0.1275，稳定基线 0.2027）；$\alpha=0.3$ 时长周期同样显著削弱回收率（0.1593 对比 0.2954）。
- 数值检查：最大质量守恒误差 $2.24\\times10^{-7}$，平均停留时间偏差 $1.14\\times10^{-13}$ s，8/10 点求积下游占比最大差 $1.24\\times10^{-5}$；图见 `figures/phase5_valve.png`。
- 解释：脉动可以促进下游定位，但只在周期与停留时间匹配、开放占比不过低且黏附效率足够高的窗口内；这是可证伪的时序窗口假说，不是二维 Darcy 断层阀模拟。

## Phase 6 关键观察

- 二维单相瞬态 Darcy 断层阀基线（$140\times80$、$h=100$ m、26 旋回，第 19–26 旋回统计）：
  - 周期 $1168.38\pm2.42$ yr，开启时长 $93.10\pm0.49$ yr，开放占比 $0.07968$，断层中段平均 Darcy 通量 $2.506\times10^{-9}$ m s$^{-1}$。
  - 以 $L=8000$ m、$\phi=0.005$–$0.1$ 映射得物理输运时间 $505.7$–$10113.9$ yr（$P/T=0.1155$–$2.3104$）。
- 低开放占比微粒扫描（$T=562$ s 示例）：35 点中 20 点下游回收率高于稳定基线 0.3302；最大 0.3836（$f=0.15$、$P/T=1$）；$f=0.08$、$P/T=1$ 为 0.3831，但 $P/T=4$ 仅 0.1396。$\alpha=0.1/0.3$ 时低开放占比脉动没有正收益。
- 绝对时间尺度扫描：脉动下游回收率超过 $10^{-3}$ 的最大 $T$ 为 10000 s，而二维映射的物理 $T$ 约 $1.6\times10^{10}$–$3.2\times10^{11}$ s；在该物理尺度下模型下游回收率实际为 0。这表明区域尺度 Darcy 断层阀与毫米级沉降高度直接耦合时无法产生有意义的微粒下游聚焦，需要通道化快速路径、再悬浮/大有效截留高度或局部裂隙阀等附加机制。
- 最大质量守恒误差 $3.99\times10^{-6}$；图见 `figures/phase6_coupling.png`。

## Phase 7 关键观察

- 通道化开放期通过（$G_{\\mathrm{open}}=1254.96$ s$^{-1}$）：$\\alpha=1$ 最大下游回收率 0.3651，出现在 $t_{\\mathrm{open}}=354.81$ s、$T_{\\mathrm{eff}}=4452.8$ s；回收率 $>0.1$ 的 $T_{\\mathrm{eff}}$ 窗口 1579.9–12549.6 s；相对二维平均通量映射需要加速 $3.58\\times10^{6}$–$7.17\\times10^{7}$ 倍。
- 局部匹配周期阀（$f=0.07968$、$P=T_{\\mathrm{eff}}$）：$\\alpha=1$ 最大回收率 0.4641（$T_{\\mathrm{eff}}=1414.2$ s，保留率 0.9719、下游占比 0.4775）；最优局部周期比区域二维阀周期短 $2.607\\times10^{7}$ 倍。
- 截留高度检验：在二维物理输运时间 $3.192\\times10^{10}$–$3.192\\times10^{11}$ s 下，把 $H_{\\mathrm{eff}}$ 从 1 mm 增至 1 m（1000 倍）仍使保留率为 1.0、下游占比最大仅 $3.35\\times10^{-14}$；出口中位粒径达 1000 $\\mu$m，沉降位移估计达 $1.23\\times10^{12}$–$1.23\\times10^{13}$ m。
- 求解器检查：`LSODA` 与紧容差 `Radau` 在 4 个代表点的回收率/占比最大差 $8.06\\times10^{-9}$；默认 BDF 在一个强剪切过渡点出现 0.0733 质量误差（保留率 0.3890 对比真实 0.3157），已改用 `LSODA` 并加入回归测试。最大生产结果质量误差 $1.23\\times10^{-5}$；图见 `figures/phase7_bridge.png`。

## Phase 8 关键观察

- 通道化开放期通过最优条件的单因素敏感性（13 个工况、325 个扫描点）：
  - 不含分辨率工况时，最优 $T_{\\mathrm{eff}}$ 范围为 $1.674\\times10^{3}$–$1.674\\times10^{4}$ s，最大下游回收率 0.3304–0.4800；
  - 所需加速因子最低可降至 $9.54\\times10^{5}$、最高达 $1.91\\times10^{8}$；所有工况下界仍接近或超过 $10^{6}$；
  - 提高 $H$ 到 10 mm 时最优回收率 0.4150、所需加速下界降至约 $1.272\\times10^{6}$，表明桥接阈值对沉降汇/有效 $H$ 敏感。
- 分箱分辨率：$n_{\\mathrm{bins}}=16\\to64$ 时下游回收率从 0.2749 增至 0.3700；48 与 64 的相对变化为回收率 0.0136、下游占比 0.0347，说明分箱离散化仍是约 3.5% 量级的不确定性来源。
- 最大质量守恒误差 $8.62\\times10^{-8}$；图见 `figures/phase8_sensitivity.png`。

## Phase 9 关键观察

- 分辨率收敛：稳态输运固定点 $n_{\\mathrm{bins}}=48\\to320$ 时下游回收率 0.3651→0.3736（相对变化 0.0235），下游占比 0.5371→0.5818（相对变化 0.0833）；局部阀 $48\\to128$ 的回收率/占比相对变化约 0.0084/0.0083。
- 高分辨率（$n_{\\mathrm{bins}}=192$）单因素复算：最优 $T_{\\mathrm{eff}}$ 仍为 $1673.5$–$16735.1$ s，最大回收率 0.3471–0.5259，所需加速因子最低 $9.536\\times10^{5}$、最高 $1.907\\times10^{8}$。
- 64 样本联合 LHS（$\\alpha$ 0.01–1、$C_0$ 1–100 mg/L、$H$ 0.1–10 mm、$G_{\\mathrm{mean}}$ 10–1000 s$^{-1}$、$f$ 0.04–0.16，种子 20261215）：最优 $T_{\\mathrm{eff}}$ 中位 14224.5 s；最大回收率 5/50/95% 分位 0.3253/0.3455/0.4856；所需加速因子下界 5/50/95% 分位 $1.6128\\times10^{5}$/$1.1219\\times10^{6}$/$5.9281\\times10^{6}$；98.4% 样本的加速下界 $>10^{5}$，53.1% $>10^{6}$。
- 最大质量守恒误差 $6.54\\times10^{-7}$；图见 `figures/phase9_uq.png`。

## Phase 10 关键观察

- 对 53 条 OpenAlex 筛选记录整理出 16 条摘要级证据行，逐字引文校验 0 条不匹配；全部仅为摘要证据，不是全文/实验标定。
- 黑烟囱高温聚焦流总 Au 1.6–5.4 nM 换算为 $3.15\\times10^{-4}$–$1.06\\times10^{-3}$ mg/L，250°C 弥散流 26.7 nM 为 $5.26\\times10^{-3}$ mg/L；模型基准 $C_0=10$ mg/L 若解释为 Au 质量浓度则比观测高 $9.40\\times10^{3}$–$3.17\\times10^{4}$ 倍。$C_0$ 只能解释为总悬浮颗粒/脉石负载或 Ag 主导体系，这是关键未标定项。
- 摘要报道的流体流速上界 $<0.1$ m/s 给出：Phase 7 开放期最优最大路径长度 445.3 m，回收率 $>0.1$ 窗口对应 158.0–1255.0 m，局部阀最优 141.4 m，LHS 中位 1422.45 m；8 km 区域路径即使以 0.1 m/s 也至少需 80000 s，超过窗口上界 12549.6 s 约 6.375 倍。
- 证据缺口：摘要中无 ζ 电位/离子强度、聚集速率/α、天然断层阀定量周期与占空比、通道化流速/路径长度直接测量；尚无全文核对与独立实验。
- 图见 `figures/phase10_evidence.png`。

## Phase 11 关键观察

- 新增 3 个网络核验来源（Liu et al. 2019 胶体金实验；Barton 2019 温压 DLVO；Bhuyan & Panigrahi 2026 二维断层阀模型），15 条证据行逐字校验 0 不匹配。
- Liu et al. 2019：硫/柠檬酸胶体金实验在加 0.5–1.5 wt% 胶体硅、Na₂S 体系中可稳定到 300 °C，350 °C 聚集沉积；胶体金浓度可达 0.5 mmol（约 95 ppm），比模型基准 $C_0=10$ mg/L 高 9.5 倍。$C_0$ 只在“高浓度、含硅/硫胶体稳定”的体系中可代表金颗粒质量，不能当作典型黑烟囱流体 Au 浓度。
- Barton 2019：经典 DLVO 适用上限 0.2 M NaCl；Phase 3 网格 15 个离子强度中 4 个 $>0.2$ M（26.67% 网格点超界）；从最近 0.08483 M 到 0.61054 M，$\\alpha$ 在 $|\\psi|=40/60/80$ mV 分别增加 0.2367/0.5730/0.2627，但超界点不能当定量预测。
- Bhuyan & Panigrahi 2026 五旋回破裂间隔 58.3–147.6 yr，并警告重复旋回可能不自维持；Phase 6 周期 1168.38 yr 为其 7.92–20.04 倍，二者参数化不同，均非天然周期测量。
- 图见 `figures/phase11_evidence_update.png`。

## Phase 12 关键观察（v0.7.0 发布后续工作）

- 6 个新增开放获取全文/作者稿 + 3 个既有网络核验来源，共整理 52 条可核查参数行，逐字引文校验 0 条不匹配。
- 关键自然约束：Poshan 早白垩世 263–347 °C、盐度 ≤5.1 wt%；晚中新世 Ag₂S 高品位阶段约 130 °C，acanthite 稳定 <177 °C；Ag 流体 ppb–<30 ppm，矿体 >1000 g/t Ag 至 wt% 级；Ag₂S 纳米颗粒 ~5–25 nm → ~1 µm 微米颗粒 → acanthite。El Hilo 沸腾流体 273–397 °C、盐度 13.9–18.7 wt% NaCl 当量（约 2.76–3.94 mol/kg 水），acanthite 颗粒 10–25 nm、electrum 颗粒 5–30 nm、团簇至 100 nm；局部矿段最高 0.2 wt% Au/3.1 wt% Ag 或 2 wt% Au/31 wt% Ag。
- 胶体数据：Pamies 2014 柠檬酸 AuNP（~13 nm）在 298 K、pH 7、NaNO₃ 中 CCC≈0.075 M，>0.1 M 快速絮凝；Barton 2019 经典 DLVO 上限 0.2 M NaCl；El Hilo 高盐远超该上限；Ag₂S 热液胶体稳定性数据仍缺失。
- 目标评分：加权总分 Au 19、Ag 18（满分 24），但 Au 优势仅来自已有实验/DLVO 数据；把“流体浓度与 $C_0$ 重叠”作为硬门槛后，推荐**富 Ag 的 Au–Ag–S 浅成低温体系（Ag₂S/acanthite 为首要天然目标，Poshan 型 ~130 °C）**，El Hilo 型沸腾 Au–Ag 体系作为共同/次目标；Au 实验数据仅作临时 DLVO 类比。
- 图见 `figures/phase12_evidence.png`。

## Phase 13 关键观察（Ag-first ~130 °C 基准）

- 基准：$T=130$ °C、水近似黏度 $2.1106\times10^{-4}$ Pa s、$\varepsilon_r=48.514$、$\rho_f=934$ kg/m³、$\rho_p=7200$ kg/m³（acanthite 近似）、$r_0=5$ nm。
- 盐度：Poshan 早期盐度上限 5.1 wt% NaCl 当量约 0.9196 mol/kg 水，为经典 DLVO 0.2 M 上限的 4.60 倍；El Hilo 13.9–18.7 wt% 约 2.762–3.936 mol/kg 水（13.8–19.7 倍）。自然盐度整体超出经典 DLVO 可信范围。
- 聚集：130 °C、10 mg/L、$\alpha=1$、$G=100$ s⁻¹、30 min 时 $>1\ \mu$m 质量分数仅 0.0031（中位 0.413 $\\mu$m；旧默认 250 °C/3500 密度为 0.161）；30 mg/L 时升至 0.275。
- 输运：Ag 基准最大下游回收率 0.3406（$T=630.96$ s，保留率 0.6946、下游占比 0.4903）；敏感性最大回收率 0.3284–0.3394、最优 $T$ 398.1–1584.9 s。
- 通道化开放期通过：$\\alpha=1$ 最大 0.3662（$T_{\\mathrm{eff}}=6791.45$ s），所需加速 $2.350\\times10^{6}$–$4.700\\times10^{7}$ 倍；α=0.1/0.3 最大值 0.3427/0.3536。尺度差距结论未变。
- 图见 `figures/phase13_ag_benchmark.png`。

## Phase 14 关键观察（CCC 经验代理与高盐自然流体）

- 以 Pamies 2014 室温 AuNP CCC=0.075 M 为锚点建立经验筛选代理 $\\alpha=1/[1+(\\mathrm{CCC}\\cdot S_{\\mathrm{silica}}\\cdot S_T/I)^p]$；定性复现低盐稳定—CCC 转变—高盐絮凝（$p=4$ 时 I=0.02/0.075/0.1/1 M 对应 α=0.00503/0.5/0.760/0.99997）。
- 自然盐度下 α 可在 ~$10^{-4}$–1 间变化：无硅稳定化（$S_{\\mathrm{silica}}=1$）时三种自然盐度 α 均≈1；$S_{\\mathrm{silica}}=50$ 时 Poshan 早期≈0.0036、El Hilo 低/高盐端 0.2275/0.5482；$S_{\\mathrm{silica}}=100$ 时 0.000226/0.0181/0.0705。CCC、硅稳定化与温度因子（0.5–2）都是未测量情景参数。
- 自由优化停留时间时，Ag 130 °C 基准最大回收率仅从 α=10⁻⁵ 的 0.3322 变到 α=1 的 0.3371，但最优停留时间从 63095.7 s 降到 631.0 s；若固定自然流动时间，低 α 仍会显著削弱保留——时间尺度差距并未因此消失。
- 图见 `figures/phase14_ccc_stability.png`。

## Phase 15 关键观察（分形/多孔絮体沉降）

- 新增可选 `fractal_dimension`（默认 3.0 保持旧结果）：$D_f<3$ 时有效密度 $\rho_{\mathrm{eff}}-\rho_f=(\rho_p-\rho_f)(r/r_0)^{D_f-3}$。1 µm 处 $v_s$ 从 $D_f=3$ 的 $6.472\times10^{-5}$ m/s 降到 $D_f=2$ 的 $3.236\times10^{-7}$ m/s（约 200 倍）。
- 稳态输运峰值：$D_f=2$ 时 0.32309（最优 $T=10000$ s），$D_f=3$ 时 0.34055（$T=630.96$ s）；多孔絮体需更长停留时间。
- 通道化开放期通过：$D_f=2$ 最大 0.44565（$T_{\\mathrm{eff}}=42851$ s），所需加速 $3.724\\times10^{5}$–$7.448\\times10^{6}$ 倍；$D_f=3$ 最大 0.36620，加速 $2.350\\times10^{6}$–$4.700\\times10^{7}$ 倍。多孔性降低但未消除 $10^5$–$10^7$ 量级加速要求。
- 最大质量误差 $4.73\\times10^{-8}$；图见 `figures/phase15_fractal.png`。

## Phase 16 关键观察（非均一快速路径与部分通道化）

- 把 Phase 15 开放期通过曲线按对数正态旅行时间分布（$\\sigma_{\\ln T}=0$–2）做流量加权：$\\sigma_{\\ln T}=1$ 时最大期望下游回收率从均匀情形的 0.44565/$D_f$=2 与 0.36620/$D_f$=3 降到 0.22675 与 0.21439；$\\sigma_{\\ln T}=2$ 时进一步降到 0.13217 与 0.12852。
- 全部工况最大期望回收率 0.12852–0.44565，最优中位 $T_{\\mathrm{eff}}$ 6791.45–58210.3 s，所需加速 $2.7415\\times10^{5}$–$4.6996\\times10^{7}$ 倍：非均一性降低峰值，但中位时间仍远低于 2-D Darcy 时间范围。
- 两群体部分通道化：达到下游回收率 0.01/0.05/0.10 所需最小快速流比例分别为 0.02244/0.1122/0.2244（0.10 时最高 0.2731），仍以通道内 $2.74\times10^5$–$4.70\times10^7$ 倍加速为前提。
- 图见 `figures/phase16_heterogeneity.png`。

## Phase 17 关键观察（α × 分形维数 × 非均一旅行时间联合）

- 联合扫描 α∈{2.26×10⁻⁴, 0.0181, 0.0705, 0.3, 1}、$D_f$∈{2,3}、$\\sigma_{\\ln T}$∈{0,0.5,1,1.5,2}：最大期望下游回收率 0.10531–0.44554，最优中位 $T_{\\mathrm{eff}}$ 6791.45–923200 s，仍远低于二维 Darcy 时间。
- 低 α 把最优中位时间推向更长（$D_f=2$、$\\sigma_{\\ln T}=0$ 时 42851→923200 s）；非均一性仍是更大的峰值削减因素。
- 10 个 $(D_f,\\alpha)$ 组合均能达到 0.01/0.05/0.10 的均匀开放期目标；达到 0.10 所需最小快速流比例 0.22445–0.33395。
- 最大质量误差 $3.25\\times10^{-7}$；输运扫描 $n_{\\mathrm{bins}}=64$；图见 `figures/phase17_joint_ensemble.png`。
- 加速要求取决于参数点：高 α/紧实端约 $10^6$–$10^7$；低 α 长停留端（$D_f=2$、$\\sigma_{\\ln T}=0$，$T_{\\mathrm{eff}}=923200$ s）朴素加速下界约 $1.73\\times10^4$，但仍需 4 个数量级以上的时间尺度补偿（Phase 18 锚点 A20/A21）。

## Phase 18 关键观察（证据缺口与预注册验证方案）

- 整理 8 个证据缺口（G1–G8）、8 个预注册协议（P1–P8）与 10 条证伪/模型适用性判据（FC1–FC10）；全部协议状态为 `not_started`，**没有新实验、没有新增文献、没有新增测量**。
- 9 个来源、58 条已保存摘录；26 条引文由脚本从保存摘录逐字抽取并核验，0 条不匹配。
- 模型锚点：Phase 17 最优中位 $T_{\\mathrm{eff}}$ 6791.45–923200.37 s 相对 Phase 6 2-D Darcy 时间 1.596×10¹⁰–3.192×10¹¹ s 的比值 2.128×10⁻⁸–5.785×10⁻⁵，朴素加速因子 1.729×10⁴–4.700×10⁷；目标下游回收率 0.10 需要快速流比例 0.22445–0.33395。
- 图见 `figures/phase18_validation_map.png`；详见 `docs/phase18_validation_protocol.md`。

## Phase 19 关键观察（独立论文级科研机会组合）

- 首批 8 个候选方向（I1–I8）：胶体聚集时钟、自堵塞胶体断层阀、分形絮体孔隙悖论、Ag 同位素胶体指纹、沸腾气泡浮选、最小通道化下界、裂隙开度色谱分选、硅装甲银硫胶体；每个方向均给出独立假说、最小可发表单元、最近邻差异与证伪测试。
- 用 OpenAlex 做了 27 组检索、159 条元数据/摘要记录快速筛选（8 个方向），保存于 `literature/phase19_openalex_screen.csv/json`；**不是系统综述，不保证“未被发现”或任何期刊接收**。
- 近端试点：I6（最小通道化下界，仅计算）、I2（自堵塞断层阀一维模型）、I1（可识别性分析）、I3（自洽分形模型）、I7（尺度筛查）；高风险高回报：I4、I5、I8。
- 待筛查 backlog：重尾品位统计、聚集结构古化学探针、Au–Ag 胶体分异、结构图像机器学习反演。
- 图见 `figures/phase19_opportunity_map.png`；详见 `docs/phase19_research_opportunities.md`。

## Phase 20 关键观察（同位素地球化学+沉积学+矿床学定制方向）

- 按专业“矿物学岩石学矿床学”、方向“同位素地球化学和沉积学”定制 8 个独立论文候选（T1–T8）：沉积容矿胶体硫化物沉降、非经典硫化物生长同位素分馏、颗粒附着碳酸盐团簇同位素、Ag2S 成岩 Ag 同位素、REE 黏土岩纳米聚集同位素、热泉/湖泊胶体金属脉冲档案、缺氧沉积物颗粒穿梭金属同位素、Burgess Shale 型黑色页岩微生物 vs 胶体银富集。
- 快速筛选：Crossref 元数据 27 组检索、162 条记录（OpenAlex 搜索返回 HTTP 429 后改用 Crossref）；最近邻 27 个 DOI 元数据全部保存并校验；**不是系统综述，不保证“未被发现”或子刊接收**。
- 近端试点：T3、T1、T5、T6；高风险高回报：T2、T4、T7、T8（Phase 22 新增：Burgess Shale 型黑色页岩微生物 vs 胶体银富集，6 组 Crossref 检索/36 条记录/6 个最近邻 DOI）。
- 图见 `figures/phase20_isotope_sediment_opportunities.png`；详见 `docs/phase20_isotope_sediment_opportunities.md` 与 `docs/phase22_t8_screening.md`。

## Phase 21 关键观察（T3 检测功效与预注册设计）

- 针对 Phase 20 近端方向 T3（颗粒附着碳酸盐团簇同位素）做统计功效/实验设计：无新测量，所有精度情景均标为假设。
- 两组比较、双侧 α=0.05：每组 n=3/5/10 时，功效 0.8 的最小可检测差异为 2.2875σ/1.7719σ/1.2529σ；功效 0.9 为 2.6467σ/2.0501σ/1.4496σ。
- 样品异质性会抬高门槛：n=5、功效 0.8 时，若样品/分析标准差比 r=1，则所需倍数从 1.7719σ 增至 2.5058σ。
- 预注册分阶段设计 D1–D6：D1 测分析精度 σ；D2/D3 在 25/50 °C 比较经典 vs ACC→颗粒附着方解石；D4 混合线性校准；D5 天然沉积档案筛查；D6 决策门。
- 条件性假设 σ 情景、功效表与设计矩阵见 `results/phase21_*.csv/json`；图见 `figures/phase21_t3_detection_design.png`；详见 `docs/phase21_t3_detection_design.md`。

## Phase 23 关键观察（T1 沉降—平流尺度筛查）

- 针对 Phase 20 近端方向 T1（沉积容矿胶体硫化物沉降）做一维沉降层/平流尺度试算：无新测量，$L,H,u$ 网格为示意参数，不是天然盆地观测；沉降速度来自 Phase 15 的 Ag₂S 130 °C 分形代理。
- 25 个颗粒类别 × 45 网格 = 1125 行；50% 沉积临界流速 $u_{50}=v_sL/(H\ln 2)$。在 $L=1000$ m、$H=10$ m 时，$u_{50}$ 从 Df=2/5 nm 的 $2.334\times10^{-7}$ m/s 增至 1 µm 的 $4.669\times10^{-5}$ m/s；Df=3/1 µm 为 $9.337\times10^{-3}$ m/s，比多孔絮体高约 200 倍。
- 参考情景 $L=1000$ m、$H=10$ m、$u=10^{-7}$ m/s 下，5 nm 颗粒沉积分数 0.8017，Df=2/25 nm 为 0.99969，≥100 nm 几乎为 1。
- Stokes 警告：Ag 基准流体中仅 Df=2.8/10 µm（Re=0.1253）与 Df=3/10 µm（Re=0.5728）超出 Re≤0.1；其余类别可用。
- 可证伪预测：被动沉降主导的沉积容矿矿石应显示粒径/密度（Df）—搬运距离分选；若观测流场远高于 $u_{50}$ 却仍大量就地富集，则需附加捕集机制。
- 图见 `figures/phase23_t1_settling_regime.png`；详见 `docs/phase23_t1_transport_scaling.md`。

## Phase 24 关键观察（T1 聚集—平流—沉降耦合相图）

- 在 Phase 23 基础上，用 Ag₂S 130 °C 聚集模型计算 18 个 $(D_f,C_0,\alpha)$ 情景的时间演化（$t=0/60/600/1800$ s），再把质量加权 $v_{\mathrm{eff}}(t)$ 代入 $St=v_{\mathrm{eff}}L/(uH)$；**单向耦合、无新测量**，$L=1000$ m、$H=10$ m、$u$ 网格为示意。
- 初始 5 nm 颗粒 $v_{\mathrm{eff}}=1.618\times10^{-9}$ m/s（$u_{50}=2.334\times10^{-7}$ m/s）；1800 s 时 $D_f=2$、$C_0=10$ mg/L、$\alpha=1$ 的 $u_{50}=1.8560\times10^{-5}$ m/s，$D_f=3$ 为 $1.7746\times10^{-3}$ m/s；聚集决定沉积相边界。
- 18 个情景 1800 s 的 $u_{50}$ 范围 $6.9439\times10^{-6}$–$0.48038$ m/s；最大质量误差 0.001240（$D_f=3$、$C_0=30$ mg/L、$\alpha=1$，来自 $r_{\max}=1$ mm 截断，与 Phase 13/15 一致）。
- 图见 `figures/phase24_t1_coupled_phase_diagram.png`；详见 `docs/phase24_t1_coupled_phase_diagram.md`。

## Phase 25 关键观察（T1 降阶双向耦合输运）

- 用 Ag₂S 130 °C 聚集网格预计算 $v_{\mathrm{eff}}(t,C)$，在活塞流路径上积分 $\mathrm{d}m/\mathrm{d}t=-v_{\mathrm{eff}}(t,C_0m)m/H$，与固定 $C_0$ 无反馈对照比较；**降阶模型、无新测量**，$t>1800$ s 平台外推，$L=1000$ m、$H=10$ m、$u$ 网格为示意。
- 16 个聚集预计算情景（64 行，最大质量误差 0.001240）；2 模式 × 2 $D_f$ × 2 $\alpha$ × 4 $C_0$ × 5 $u$ = 160 行相图。
- 反馈使沉积分数降低或不变（差值范围 $-0.14135$–$3.66\times10^{-15}$）：沉积降低局部浓度、减慢聚集和沉降，是自限反馈。
- $u=10^{-5}$ m/s、$D_f=2$、$C_0=10$ mg/L、$\alpha=1$：反馈沉积 0.6465 vs 对照 0.7238，50% 沉积距离 619.95 m vs 538.78 m；$D_f=3$ 时约 7.68 m vs 5.64 m 且沉积≈1。
- 图见 `figures/phase25_t1_two_way_regime.png`；详见 `docs/phase25_t1_two_way_coupling.md`。

## I6 最小通道化下界四轮探索（v0.10.0 新增）

> 以下为 Phase 19 候选方向 I6 的独立探索性数值小试，不属于主工作论文 Phase 1–25 的已审计数字体系；所有结果均为未标定降阶模型，不是天然矿床预测。

- **第一轮（参数扫描）**：108 组合 × 25 点时间扫描；插值峰值的最大下游半段产率 $Y_{\max}=0.2985$–$0.6807$、最优有效停留时间 $T_{\mathrm{eff}}=951$–$1.046\times10^7$ s、达到 $Y^\star=0.10$ 所需最小快速流比例 $f_{\mathrm{fast,min}}=0.1469$–$0.3350$；详见 `i6_channelization_bound/README.md`。
- **第二轮（无量纲塌缩）**：引入 $t_B$、$v_0$、$\\Pi_H=H/(v_0t_B)$、$\\tau=t/t_B$，得到按 $D_f$ 分族的峰值主曲线与同 $\\Pi_H$ 不变性；详见 `i6_channelization_bound/SCALING.md`。
- **第三轮（剪切与路径长度）**：$G=0.1$–$10^4$ s$^{-1}$；用 $\\Gamma=G\\mu r_0^3/(k_BT)$ 拟合 $\\tau_{\\mathrm{opt}}/\\tau_{\\mathrm{opt},0}=1/(1+(X/5.13)^{0.913})$（$R^2=0.991$），得到长度—开度判据 $L^*/b=Gt_{\\mathrm{opt}}^*$；基准 $\phi$ 下 $L^*/b=66.4$–$7.96\\times10^9$（随 $G$ 变化）；详见 `i6_channelization_bound/SHEAR_LENGTH.md`。
- **第四轮（二维 Darcy + 再悬浮/永久埋藏，检验核心证伪条件）**：在 Phase 6 网格上求解开放断层稳态 Darcy 场并按 Phase 6 $q_{\\mathrm{mid}}$ 缩放，追踪 11 条流线（$T_{2D}=1.78\\times10^{10}$–$4.20\\times10^{11}$ s）；用质量守恒顶箱 48 分箱聚集模型与准稳态汇 $k_{\\mathrm{eff}}=f_{\\mathrm{perm}}v_s/H=\\lambda v_s$ 扫描 $\\lambda$。**无再悬浮时最大下游半段产率仅 $2.77\\times10^{-11}$（数值为零），I6 成立；允许可逆再悬浮时 $D_f=2$ 全部孔隙度可达约 0.195–0.199，$D_f=3$ 仅在短输运时间端约 0.195（$\\phi=0.05$ 约 0.065），核心证伪条件在极低 $f_{\\mathrm{perm}}$ 参数域被满足**（$H=1$ mm 需 $f_{\\mathrm{perm}}\\sim10^{-11}$–$10^{-10}$）。因此 I6 收窄为条件性下界：仅在不可逆/弱再悬浮下要求通道化。天然脉系 $L/b$ 对比（Poshan/El Hilo 窄脉约 $2\\times10^4$–$5\\times10^5$；Caylloma/Osilo 宽脉约 40–$5\\times10^3$）与条带厚度量级相容，但条带间距不被 I6 约束。详见 `i6_channelization_bound/round4_2d_resuspension/ROUND4_2D_RESUSPENSION.md` 与图 `i6_channelization_bound/round4_2d_resuspension/figures/round4_2d_resuspension.png`。

## 复现

```bash
python src/fetch_literature.py   # 可选：重新获取 OpenAlex 筛选表
python src/run_phase1.py
python src/plot_phase1.py
python src/run_phase2.py
python src/plot_phase2.py
python src/run_phase3.py
python src/plot_phase3.py
python src/run_phase4.py
python src/plot_phase4.py
python src/run_phase5.py
python src/plot_phase5.py
python src/run_phase6.py
python src/plot_phase6.py
python src/run_phase7.py
python src/plot_phase7.py
python src/run_phase8.py
python src/plot_phase8.py
python src/run_phase9.py
python src/plot_phase9.py
python src/run_phase10.py
python src/plot_phase10.py
python src/run_phase11.py
python src/plot_phase11.py
python src/run_phase12.py
python src/plot_phase12.py
python src/run_phase13.py
python src/plot_phase13.py
python src/run_phase14.py
python src/plot_phase14.py
python src/run_phase15.py
python src/plot_phase15.py
python src/run_phase16.py
python src/plot_phase16.py
python src/run_phase17.py
python src/plot_phase17.py
python src/run_phase18.py
python src/plot_phase18.py
python src/screen_phase19.py   # 可选：联网重新查询 OpenAlex
python src/run_phase19.py
python src/plot_phase19.py
python src/screen_phase20.py   # 可选：联网重新查询 Crossref
python src/screen_phase22.py   # 可选：联网重新查询 T8 的 Crossref 与最近邻 DOI
python src/run_phase20.py
python src/plot_phase20.py
python src/run_phase21.py
python src/plot_phase21.py
python src/run_phase23.py
python src/plot_phase23.py
python src/run_phase24.py
python src/plot_phase24.py
python src/run_phase25.py
python src/plot_phase25.py
python -m pytest tests -q
python src/audit_manuscript.py

# I6 四轮探索（v0.10.0 新增）
cd i6_channelization_bound
python plot_pilot_i6.py
python scaling_i6.py && python plot_scaling_i6.py
python analyze_shear_i6.py && python plot_shear_i6.py
cd round4_2d_resuspension
python verify_round4.py && python plot_round4.py   # run_2d_resuspension.py 约 9 分钟
```

另可用 Pandoc 由 `MANUSCRIPT.md` 重建 `build/paper.docx`，再用 Word/LibreOffice 转为 PDF。

## 引用与许可

- 预印本 DOI（最新同步版 v0.10.0）：`10.5281/zenodo.25364382`（concept DOI 为 `10.5281/zenodo.25247590`）
- 上一版本 DOI（v0.9.1）：`10.5281/zenodo.25344403`；v0.9.0：`10.5281/zenodo.25332415`；v0.8.0：`10.5281/zenodo.25250636`
- GitHub Release：`https://github.com/beici-dev/ore-aggregation/releases/tag/v0.10.0`
- Zenodo 记录：`https://zenodo.org/records/25364382`
- 引用信息见 `CITATION.cff`。
- 许可：MIT（见 `LICENSE`）；第三方文献元数据/引文摘录说明见 `NOTICE`。
- 工作论文 PDF：`build/paper.pdf`；可编辑稿：`build/paper.docx`。

## 下一步

1. 完成 30–50 篇核心文献的全文筛选与参数提取，优先核对 $C_0$ 的物理含义（总颗粒/脉石负载 vs Au/Ag 质量浓度）；
2. 用实验 ξ 电位/聚集数据标定 DLVO 与 $\alpha$，替换示例参数并做基于观测分布的概率不确定性传播；
3. 对 Phase 7/10 的桥接与观测判据做独立检验：局部快速路径长度（约 $10^2$–$10^3$ m）、通道化流速、局部阀周期、再悬浮/截留高度；
4. 采用 ≥192 分箱或自适应离散并升级为裂隙尺度流动—颗粒输运—局部沉积触发模型；在外部验证前保持工作论文与探索性结果定位，不将模型结果表述为已证实的成矿机制。
5. I6 第四轮已把绝对下界收窄为条件性下界：下一步用实验/天然观测约束 $k_r$、$k_b$、$H$ 与天然水力开度，并把 Phase 6 瞬态阀循环与再悬浮/埋藏方程显式耦合。
