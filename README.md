# 物以类聚：流体中成矿微粒的聚集—输运—定位—放大机制

**Project AGGREGATE**（Phase 5）

**核心问题：** 流体中的成矿物质能否通过微粒聚集，而不是仅靠溶解态离子/分子富集与沉淀，实现超常富集，并在流体构造动力学作用下放大为大规模成矿？

**当前状态：** 已建立 Phase 1–5 的可复现探索性模型链：分段聚集、1D 流动—沉降、DLVO 筛选、DLVO—输运耦合可行域，以及周期性流动（断层阀运动学代理）；结果只是探索性参数约束，不是自然发现，也未经过外部评审。

## 文件

- `CHARTER.md`：研究宪章、三个子问题、假说与证伪标准
- `RESEARCH_PLAN.md`：12 个月路线图
- `PROPOSAL.md`：一页中文提案
- `MANUSCRIPT.md`：v0.1 工作论文（方法、结果、局限；编号数字可经 `src/audit_manuscript.py` 追溯到 `results/`）
- `build/paper.docx`、`build/paper.pdf`：工作论文编译稿（由 `MANUSCRIPT.md` 生成，含 5 幅图）
- `docs/phase1_report.md`：Phase 1 模型、结果与局限
- `docs/phase2_report.md`：Phase 2 1D 流动—聚集—沉降结果与局限
- `docs/phase3_dlvo_report.md`：Phase 3 DLVO 筛选与流体化学约束
- `docs/phase4_report.md`：Phase 4 DLVO—输运耦合可行域
- `docs/phase5_report.md`：Phase 5 周期性流动（断层阀运动学代理）结果与局限
- `literature/literature_screen.csv`：OpenAlex 元数据筛选表（53 条，未逐篇全文核对）
- `literature/evidence_notes.md`：初步证据笔记（天然 Au/Ag 微粒与聚集线索）
- `src/aggregation.py`：分段 Smoluchowski 模型（Brownian + shear + differential settling）
- `src/transport.py`：1D 栓塞流聚集—沉降输运模型
- `src/dlvo.py`：筛选级 DLVO 能垒与黏附效率模型
- `src/valve.py`：周期性流动（断层阀运动学代理） Lagrange 颗粒模型
- `src/run_phase1.py`、`src/run_phase2.py`、`src/run_phase3.py`、`src/run_phase4.py`、`src/run_phase5.py`、`src/plot_phase1.py`、`src/plot_phase2.py`、`src/plot_phase3.py`、`src/plot_phase4.py`、`src/plot_phase5.py`：参数扫描与作图
- `src/audit_manuscript.py`：论文数字—结果文件追溯检查
- `tests/test_aggregation.py`、`tests/test_transport.py`、`tests/test_dlvo.py`、`tests/test_valve.py`：质量守恒、零黏附、核函数、Debye 长度与周期流测试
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
python -m pytest tests -q
python src/audit_manuscript.py
```

另可用 Pandoc 由 `MANUSCRIPT.md` 重建 `build/paper.docx`，再用 Word/LibreOffice 转为 PDF。

## 下一步

1. 完成 30–50 篇核心文献的全文筛选与参数提取（含 Au–Ag–S 体系的实验约束）；
2. 用实验 ξ 电位/聚集数据标定 DLVO 与 $\alpha$，替换示例参数并做不确定性传播；
3. 将运动学方波代理升级为二维 Darcy 断层阀流动—脉动压力—裂隙开闭模型；
4. 与可能的导师/合作者讨论自然样品与实验验证路径；在外部验证前保持工作论文与探索性结果定位。
