# Phase 14 报告：CCC 经验代理与高盐自然流体稳定性情景

> 状态：高盐端经验筛选代理（2026-12-16，v0.7.0 发布后续工作）。该模型以室温 AuNP 实验 CCC 为锚点，外推到自然热液盐度；不是高温高压实验标定，也不是经典 DLVO 的替代理论。

## 1. 模型

针对 Phase 13 指出的“自然盐度全部超出经典 DLVO 0.2 M 上限”，采用一个显式的经验筛选代理：

$$
\alpha(I)=\frac{1}{1+\left(\frac{\mathrm{CCC}\cdot S_{\mathrm{silica}}\cdot S_T}{I}\right)^p}
$$

- 锚点：Pamies et al. (2014) 室温、pH 7、NaNO₃ 中柠檬酸 AuNP 的 CCC≈0.075 M；该实验观察到低盐长期稳定、约 0.075 M 转变、>0.1 M 快速絮凝。
- 参数范围：$p\in\{3,4,6\}$；胶体硅稳定化因子 $S_{\mathrm{silica}}\in\{1,10,50,100\}$（表示 CCC 提高倍数）；温度因子 $S_T\in\{0.5,1,2\}$（Barton 2019 指出升温通常降低稳定性，取 $S_T<1$ 表示更易失稳；反之表示其他稳定化）。这些因子是情景假设，不是测量值。
- 自然盐度：Poshan 早期上限 5.1 wt% NaCl 当量≈0.9196 mol/kg；El Hilo 13.9–18.7 wt%≈2.762–3.936 mol/kg。
- 将该 α 与 Ag-first 130 °C 输运扫描连接：$\alpha\in\{10^{-5},10^{-4},10^{-3},10^{-2},0.1,1\}$，每个 α 在 $T\in[10,10^5]$ s 上扫描 21 个停留时间，$n_{\mathrm{bins}}=64$。

## 2. 结果（数字取自 `results/`）

### 2.1 代理对室温实验的定性校验

`phase14_ccc_proxy_validation.csv`：$p=4$ 时，$I=0.02$ M 的 $\alpha=0.00503$，0.075 M 为 0.5，0.1 M 为 0.760，1.0 M 为 0.99997。定性上复现 Pamies 的“低盐稳定—CCC 快速转变—高盐快速絮凝”三区，但不代表精确的 α 曲线；$p=3/6$ 给出不同过渡陡度。

### 2.2 自然盐度下硅稳定化与温度因子的影响

`phase14_natural_scenarios.csv` / `phase14_summary.json`（$p=4$、$S_T=1$）：

- 若 $S_{\mathrm{silica}}=1$（无硅稳定化），三种自然盐度下 $\alpha\approx1$；
- $S_{\mathrm{silica}}=50$：Poshan 早期（0.9196）$\alpha\approx0.00360$，El Hilo 低盐端（2.762）0.2275，高盐端（3.936）0.5482；
- $S_{\mathrm{silica}}=100$：Poshan 早期 0.000226，El Hilo 低盐端 0.0181，高盐端 0.0705。
- 温度因子 $S_T\in\{0.5,2\}$ 与幂指数 $p\in\{3,6\}$ 进一步把同一盐度下的 α 拉开数量级。结论：**自然高盐热液中 Ag₂S/Au 胶体的 α 不是由当前数据决定的；它可以在 ~10^{-4} 到 ~1 之间变化**，取决于尚未测量的 CCC、硅胶体稳定化与温度效应。

### 2.3 自由停留时间扫描下 α 的补偿作用

`phase14_transport_alpha_optima.csv`：

- 在 Ag 130 °C 基准下，自由优化停留时间时，最大下游半段回收率从 $\alpha=10^{-5}$ 的 0.3322 仅变到 $\alpha=1$ 的 0.3371；但最优停留时间从 **63095.7 s** 降到 **631.0 s**（相差约 100 倍）。
- 这解释了一个重要区分：若停留时间可以随 α 自由调整，聚焦峰值对 α 几乎不敏感；但自然体系中停留时间由流动/断层阀控制，不能任意延长。固定天然流动时间尺度时，低 α 会显著降低保留与回收（Phase 6 的时间尺度差距依然成立）。
- 用自由 T 的插值估计自然盐度情景的最大回收率仅为 0.3339–0.3371；该数字不应被解读为“高盐不成问题”，因为它忽略了绝对时间尺度和真实流动路径。

图见 `figures/phase14_ccc_stability.png`。

## 3. 限制与下一步实验判据

- CCC 锚点是 25 °C 附近、NaNO₃、柠檬酸包覆 AuNP 的实验，不是 130 °C、2.76–3.94 mol/kg NaCl 当量、含硫/硅热液中的 Ag₂S。
- 硅稳定化因子和温度因子仅用于量化不确定性，不能作为模型预测。
- 下一步实验应至少测：Ag₂S 纳米颗粒在 Na₂S/胶体硅/NaCl 介质中的 ζ 电位、CCC 或临界聚集浓度、聚集速率，以及 130 °C 与 300 °C 下的时间演化；同时用独立流动模型/观测约束停留时间与局部通道尺度。

## 4. 复现

```bash
python src/run_phase14.py
python src/plot_phase14.py
python -m pytest tests -q
```

结果：`results/phase14_ccc_proxy_validation.csv`、`phase14_natural_scenarios.csv`、`phase14_transport_alpha_scan.csv`、`phase14_transport_alpha_optima.csv`、`phase14_summary.json`；图：`figures/phase14_ccc_stability.png`。
