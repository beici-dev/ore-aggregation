# Phase 16 报告：非均一快速路径旅行时间分布与部分通道化界限

> 状态：基于 Phase 15 Ag 130 °C 开放期通过曲线的集合/两群体筛选（2026-12-16，v0.8.0 发布后续工作）。不是裂隙网络或 2-D 颗粒输运数值解；没有天然旅行时间分布标定。

## 1. 模型

**（1）对数正态旅行时间集合**：把 Phase 15 的开放期通过曲线 $y(T)$、保留率 $r(T)$ 视为不同路径单位的响应，假设流量加权的有效旅行时间服从对数正态分布：

$$
\ln T \sim \mathcal{N}(\ln T_{\mathrm{med}}, \sigma_{\ln T}^2)
$$

用 41 点 Gauss–Hermite 求积计算期望下游半段回收率与保留率，对每个 $D_f\in\{2.0,2.3,2.5,2.8,3.0\}$ 和 $\sigma_{\ln T}\in\{0,0.5,1,1.5,2\}$ 优化中位时间 $T_{\mathrm{med}}$（网格 $10^2$–$10^9$ s，并并入 Phase 15 最优点）；曲线外推超出 Phase 15 网格范围时取 0。

**（2）两群体部分通道化界限**：设比例为 $f_{\mathrm{fast}}$ 的流量走最优快速路径（下游回收率 $Y_{\max}$），其余 $1-f_{\mathrm{fast}}$ 为缓慢区域流（下游回收率近似 0）；达到目标下游回收率 $Y^\star$ 所需的最小快速流比例为 $f_{\mathrm{fast,min}}=Y^\star/Y_{\max}$。

## 2. 结果（数字取自 `results/phase16_*.csv/json`）

### 2.1 旅行时间非均一性的代价

`phase16_lognormal_optima.csv`：

- $\sigma_{\ln T}=0$ 时退化为 Phase 15 的均匀最优：$D_f=2$ 最大回收率 0.44565（$T_{\mathrm{med}}=42851$ s）；$D_f=3$ 为 0.36620（6791.5 s）。
- 分布变宽会显著降低最大期望回收率：
  - $D_f=2$：$\sigma_{\ln T}=1$ 时 0.22675，$\sigma_{\ln T}=2$ 时 0.13217；
  - $D_f=3$：$\sigma_{\ln T}=1$ 时 0.21439，$\sigma_{\ln T}=2$ 时 0.12852。
- 全部 $(D_f,\sigma_{\ln T})$ 工况：最大期望回收率范围 0.12852–0.44565；最优中位 $T_{\mathrm{eff}}$ 范围 6791.45–58210.3 s；对应加速因子范围 $2.7415\times10^{5}$–$4.6996\times10^{7}$ 倍。
- 非均一性使聚焦峰值下降（$\sigma_{\ln T}=1$ 约为均匀情形的一半），但最优中位时间仍远低于 2-D Darcy 物理时间范围（$1.6\times10^{10}$–$3.2\times10^{11}$ s）；加速要求未消失。

### 2.2 部分通道化所需流量比例

`phase16_fastflow_fraction.csv`：

- 目标下游回收率 0.01：最小快速流比例 0.02244（取 $D_f=2$ 的 0.44565 峰值；不同 $D_f$ 下略高）；
- 目标 0.05：最小比例 0.1122；
- 目标 0.10：最小比例 0.2244，最大 0.2731（取决于 $D_f=2$–3）。
- 即仅靠极小部分（约 2%–27%）流量进入最优快速通道，在极端加速前提下可以产生 0.01–0.10 的总体下游回收率；但这仍要求这些通道的有效旅行时间比区域 Darcy 时间短 $10^6$–$10^7$ 倍，且其余慢流贡献有限。

图见 `figures/phase16_heterogeneity.png`。

## 3. 局限

- 对数正态旅行时间分布与两群体划分是筛选假设，没有天然断层带旅行时间分布或通道面积分数测量；
- 忽略慢流可能产生的局部再悬浮/再搬运以及通道间质量交换；
- 仅使用 Phase 15 的 Ag 130 °C、$\alpha=1$ 开放期通过曲线；$\alpha$ 的低值情景（Phase 14）尚未联合传播；
- 仍不构成对具体矿床的预测。

## 4. 复现

```bash
python src/run_phase16.py
python src/plot_phase16.py
python -m pytest tests -q
```

结果：`results/phase16_lognormal_ensemble.csv`、`phase16_lognormal_optima.csv`、`phase16_fastflow_fraction.csv`、`phase16_summary.json`；图：`figures/phase16_heterogeneity.png`。
