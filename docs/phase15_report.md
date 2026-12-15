# Phase 15 报告：分形/多孔絮体有效密度沉降敏感性

> 状态：Ag-first 130 °C 基准的沉降代理敏感性（2026-12-16，v0.8.0 发布后续工作）。不是完整的“分形质量—半径”群体平衡模型；质量网格仍按紧实球标定，仅沉降速度使用多孔絮体有效密度近似。

## 1. 模型

在 `aggregation.py` 与 `transport.py` 增加可选参数 `fractal_dimension`（默认 3.0，保持旧结果不变）。对 $D_f<3$，不同半径的有效密度与沉降速度取：

$$
\rho_{\mathrm{eff}}(r)-\rho_f=(\rho_p-\rho_f)\left(\frac{r}{r_0}\right)^{D_f-3},\qquad
v_s(r)\propto (\rho_p-\rho_f)\frac{r^{D_f-1}}{r_0^{3-D_f}}
$$

即紧实球 $D_f=3$ 时回到 $v_s\propto r^2$；$D_f=2$ 时 $v_s\propto r$。扫描 $D_f\in\{2.0,2.3,2.5,2.8,3.0\}$，其他参数沿用 Ag-first 130 °C 基准：$T=130$ °C、$\mu=2.1106\times10^{-4}$ Pa s、$\rho_f=934$、$\rho_p=7200$ kg m$^{-3}$、$r_0=5$ nm、$C_0=10$ mg/L、$\alpha=1$、$G=100$ s$^{-1}$、$H=1$ mm。输运扫描 $n_{\mathrm{bins}}=96$、`LSODA`；所有扫描无 `Radau` 回退，最大质量误差 $4.73\times10^{-8}$。

## 2. 结果（数字取自 `results/phase15_*.csv/json`）

### 2.1 沉降速度与有效密度

在 $r=1\ \mu$m（`phase15_settling_scaling.csv`）：

- $D_f=3$：$\rho_{\mathrm{eff}}=7200$ kg m$^{-3}$，$v_s=6.472\times10^{-5}$ m s$^{-1}$；
- $D_f=2.5$：$\rho_{\mathrm{eff}}=1377.07$ kg m$^{-3}$，$v_s=4.576\times10^{-6}$ m s$^{-1}$；
- $D_f=2$：$\rho_{\mathrm{eff}}=965.33$ kg m$^{-3}$，$v_s=3.236\times10^{-7}$ m s$^{-1}$。
多孔分形近似使 1 µm 絮体的沉降速度下降约 200 倍（Df=3→2），这是 Phase 13 紧实 acanthite 密度假设的主要不确定性之一。

### 2.2 聚集与稳态输运

- 10 mg/L、30 min 聚集：$>1\ \mu$m 质量分数从 $D_f=2$ 的 0.00123 到 $D_f=3$ 的 0.00310，中位质量半径均为 0.413 µm；质量误差 $\le2.7\times10^{-12}$（`phase15_fractal_aggregation.csv`）。
- 稳态输运峰值（`phase15_fractal_transport_optima.csv`）：
  - $D_f=2$：最大回收率 0.32309，最优 $T=10000$ s；最大定位优势 0.11414（$T=3981.1$ s）；
  - $D_f=2.3$：0.32613（$T=3981.1$ s）；
  - $D_f=2.5$：0.32659（$T=2511.9$ s）；
  - $D_f=2.8$：0.33616（$T=1000$ s）；
  - $D_f=3$：0.34055（$T=630.96$ s），最大定位优势 0.18503（$T=25.1$ s）。
- 多孔絮体沉降更慢，需要更长停留时间才能达到最优聚焦；最大下游回收率在 0.3231–0.3406 之间变化，聚焦机制本身并未消失。

### 2.3 通道化开放期通过

`phase15_fractal_open_pass_optima.csv`：

- $D_f=2$：最大回收率 0.44565（$t_{\mathrm{open}}=3414.5$ s、$T_{\mathrm{eff}}=42851$ s），所需加速 $3.724\times10^{5}$–$7.448\times10^{6}$ 倍；
- $D_f=2.3$：0.40283（$T_{\mathrm{eff}}=31523$ s），加速 $5.063\times10^{5}$–$1.013\times10^{7}$ 倍；
- $D_f=2.5$：0.38633（$T_{\mathrm{eff}}=17059$ s），加速 $9.355\times10^{5}$–$1.871\times10^{7}$ 倍；
- $D_f=2.8$：0.36616（$T_{\mathrm{eff}}=9232$ s），加速 $1.729\times10^{6}$–$3.457\times10^{7}$ 倍；
- $D_f=3$：0.36620（$T_{\mathrm{eff}}=6791.5$ s），加速 $2.350\times10^{6}$–$4.700\times10^{7}$ 倍。
多孔絮体把通道化所需加速下界从 $2.35\times10^{6}$ 降到 $3.72\times10^{5}$，且峰值回收率可升到 0.44565；但加速要求仍在 $10^5$–$10^7$ 量级，未消除区域 Darcy 尺度与颗粒窗口的 6–7 个数量级差距。

图见 `figures/phase15_fractal.png`。

## 3. 局限

- 质量网格仍是紧实球半径（$m\propto r^3$），不是自洽的分形质量—半径模型；$D_f$ 只修改沉降速度。
- 没有考虑絮体破碎、再悬浮、剪切导致的尺寸依赖 $D_f$ 变化，也没有实验测定的 Ag₂S 絮体分形维数；真实 $D_f$ 可能随粒径/机制变化（常见约 2–2.5）。
- 仍是 130 °C、7200 kg m$^{-3}$ 固体密度、10 mg/L 的示例基准；实验标定仍缺失。

## 4. 复现

```bash
python src/run_phase15.py
python src/plot_phase15.py
python -m pytest tests -q
```

结果：`results/phase15_settling_scaling.csv`、`phase15_fractal_aggregation.csv`、`phase15_fractal_transport.csv`、`phase15_fractal_transport_optima.csv`、`phase15_fractal_open_pass.csv`、`phase15_fractal_open_pass_optima.csv`、`phase15_summary.json`；图：`figures/phase15_fractal.png`。
