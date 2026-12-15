# Phase 13 报告：Ag-first（Poshan 型 ~130 °C）基准更新

> 状态：基于 Phase 12 参数约束的探索性模型更新（2026-12-16，v0.7.0 发布后续工作）。没有新的实验标定；水温、黏度、密度和 Ag₂S 颗粒密度仍为近似值。

## 1. 更新内容

按 Phase 12 的推荐，优先建立 **Poshan 型 Ag₂S/acanthite、约 130 °C** 的自然基准：

- 温度 $T=130$ °C（403.15 K）；水的近似黏度 $\mu=2.1106\times10^{-4}$ Pa s（水黏度经验相关式）；水介电常数 $\varepsilon_r=48.514$（Malmberg–Maryott 型经验式在 130 °C 的外推，作近似值）；流体密度 $\rho_f=934$ kg m$^{-3}$；固体 acanthite 颗粒密度 $\rho_p=7200$ kg m$^{-3}$；初始粒径 $r_0=5$ nm。
- 用同一模型链重新计算：130 °C 下聚集、稳态输运、$C_0$/粒径/密度敏感性、通道化开放期通过界限；并与 Phase 3 DLVO 盐度适用边界和 Phase 12 的自然盐度对照。
- 所有输运扫描用 `LSODA`（失败回退紧容差 `Radau`）；130 °C 的 21 点输运扫描无回退，最大质量误差 $1.51\times10^{-8}$。30 mg/L、$\alpha=1$ 的聚集体在固定枢轴上界 $r_{\max}$ 处有 0.124% 质量截断损失（BDF 与 Radau 一致，不是求解器错误）；10 mg/L 基准点质量误差可忽略。

## 2. 结果（数字取自 `results/`）

### 2.1 自然盐度全部超出经典 DLVO 适用上限

`phase13_salinity_validity.csv` 与 `phase13_summary.json`：

- 经典 DLVO 上限 0.2 M（Barton 2019）。
- Poshan 早期阶段盐度上限 5.1 wt% NaCl 当量，换算约 **0.9196 mol/kg 水**，是 0.2 M 上限的 **4.60 倍**；
- El Hilo 13.9–18.7 wt% NaCl 当量，换算约 **2.762–3.936 mol/kg 水**，是 0.2 M 上限的 **13.8–19.7 倍**。
- 结论：包括 Poshan 早期与 El Hilo 在内，这些自然热液体系都已超出经典 DLVO 的可信范围；Phase 3/4 的高盐结果是外推，不能作为定量预测。130 °C 下 DLVO 筛选在仍属形式适用范围的 $I=0.1$ M 给出：$|\psi|=40/60/80$ mV 时 $\alpha=0.4040/0.0455/0.001375$，仅作为低盐端筛选参考。

### 2.2 130 °C Ag₂S 密度下的聚集门槛

`phase13_aggregation_ag.csv`（$t=1800$ s，$G=100$ s$^{-1}$，$\alpha=1$）：

- $C_0=10$ mg/L：$>1\ \mu$m 质量分数 **0.0031**，质量加权中位半径 **0.413 $\mu$m**；
- $C_0=30$ mg/L（银流体 <30 ppm 上端）：$>1\ \mu$m 质量分数 **0.275**，中位半径 0.695 $\mu$m；
- 对比旧默认 250 °C、$\rho_p=3500$ 的 Phase 1 点（10 mg/L、$\alpha=1$、$G=100$）：$>1\ \mu$m 分数 0.161。新的 Ag₂S/130 °C 参数使 10 mg/L 下的微米级聚集明显更难（约低两个数量级），说明此前 0.161 的可行性不能直接移植到 Ag 体系。

### 2.3 输运聚焦窗口与敏感性

`phase13_transport_ag_scan.csv`、`phase13_transport_sensitivity_optima.csv`：

- 130 °C Ag 基准（$C_0=10$ mg/L、$\alpha=1$、$G=100$ s$^{-1}$、$H=1$ mm）最大下游半段回收率 **0.3406**，出现在 $T=630.96$ s（保留率 0.6946、下游半段占比 0.4903）；最大下游定位优势 0.1850 出现在 $T=25.1$ s；质量误差 $1.51\times10^{-8}$。相比旧默认基准（0.3302@561.8 s），窗口位置略移，但量级和形状相近。
- 敏感性工况（$n_{\mathrm{bins}}=64$）：最大回收率范围 0.3284–0.3394，最优停留时间 398.1–1584.9 s。具体：基准 0.3371@631 s；$C_0=1$ mg/L 0.3349@1585 s；$C_0=30$ mg/L 0.3394@398 s；$r_0=15$ nm 0.3383@631 s；$r_0=25$ nm 0.3386@631 s；$\rho_p=3500$ 0.3284@1000 s。初始粒径在 5–25 nm 内变化对最优回收率影响很小，而颗粒密度和浓度会移动最优时间。

### 2.4 通道化开放期通过界限

`phase13_open_pass_ag.csv` / `phase13_open_pass_ag_optima.csv`：

- $\alpha=1$：最大下游半段回收率 0.3662，出现在 $t_{\mathrm{open}}=541.17$ s、$T_{\mathrm{eff}}=6791.45$ s；相对 Phase 6 平均通量映射需要加速 $2.350\times10^{6}$–$4.700\times10^{7}$ 倍（旧默认基准为 $3.58\times10^{6}$–$7.17\times10^{7}$）。
- $\alpha=0.3$：最大 0.3536，$T_{\mathrm{eff}}=12549.6$ s，加速 $1.272\times10^{6}$–$2.543\times10^{7}$ 倍；
- $\alpha=0.1$：最大 0.3427，$T_{\mathrm{eff}}=23189.7$ s，加速 $6.882\times10^{5}$–$1.376\times10^{7}$ 倍。
- 结论：采用 Ag 基准后加速要求仍为 $10^6$–$10^7$ 量级；该负结果对参数更新稳健。

图见 `figures/phase13_ag_benchmark.png`。

## 3. 解释与限制

- 更新后的模型仍不支持“区域 2-D Darcy 断层阀直接驱动颗粒聚集—下游聚焦—大规模成矿”；盐度、温度、颗粒密度和浓度改用 Phase 12 的 Ag 约束后，核心尺度差距没有被消除。
- 主要未解决问题没有改变：缺少 Ag₂S 在含硫/含硅热液中的 ζ 电位/CCC/聚集速率实验；自然高盐流体超出经典 DLVO；水的介电常数、黏度与 acanthite 密度仍为近似参数；颗粒密度未考虑聚集体孔隙率（用 3500 作敏感性会改变最优时间）。
- 默认上界 $r_{\max}=1$ mm 在 30 mg/L、$\alpha=1$ 时出现 0.124% 质量截断，提示高浓度/高黏附端需要更高上限或动态分箱。

## 4. 复现

```bash
python src/run_phase13.py
python src/plot_phase13.py
python -m pytest tests -q
```

结果：`results/phase13_salinity_validity.csv`、`phase13_dlvo_130C.csv`、`phase13_aggregation_ag.csv`、`phase13_transport_ag_scan.csv`、`phase13_transport_sensitivity.csv`、`phase13_transport_sensitivity_optima.csv`、`phase13_open_pass_ag.csv`、`phase13_open_pass_ag_optima.csv`、`phase13_summary.json`；图：`figures/phase13_ag_benchmark.png`。
