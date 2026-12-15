# Phase 17 报告：α × 分形维数 × 非均一旅行时间的联合筛选

> 状态：Phase 14 的低 α 情景与 Phase 16 的非均一快速路径集合的联合传播（2026-12-16，v0.8.0 发布后续工作）。所有参数仍为筛选代理，不是实验标定；输运扫描 $n_{\mathrm{bins}}=64$。

## 1. 模型

- 取 Phase 14 自然盐度/硅稳定化情景中的代表性 $\alpha$：$\{2.26\times10^{-4}, 0.0181, 0.0705, 0.3, 1\}$（分别对应强硅稳定化到无硅稳定化的范围）。
- 取两个端元分形维数 $D_f=2.0$（多孔絮体代理）与 $D_f=3.0$（紧实 acanthite）；Ag 130 °C 基准其余参数同 Phase 13。
- 对每个 $(D_f,\alpha)$ 在 $t_{\mathrm{open}}\in[10,10^5]$ s（31 点）上计算开放期通过曲线（$n_{\mathrm{bins}}=64$，`LSODA`），再用 Phase 16 的 41 点 Gauss–Hermite 对数正态旅行时间集合积分，扫描 $\sigma_{\ln T}\in\{0,0.5,1,1.5,2\}$ 与中位时间 $T_{\mathrm{med}}\in[10^2,10^9]$ s。
- 用两群体模型计算达到目标下游回收率 0.01/0.05/0.10 所需的最小快速流比例 $f_{\mathrm{fast,min}}=Y^\star/Y_{\max}$（若 $Y_{\max}<Y^\star$ 则标记不可能）。

## 2. 结果（数字取自 `results/phase17_*.csv/json`）

### 2.1 联合集合的最大期望下游回收率

`phase17_joint_ensemble_optima.csv` / `phase17_summary.json`：

- 全部 $(D_f,\alpha,\sigma_{\ln T})$ 工况的最大期望回收率范围 **0.10531–0.44554**；最优中位 $T_{\mathrm{eff}}$ 范围 **6791.45–923200 s**。后者仍远低于 Phase 6 的二维 Darcy 物理时间范围（$1.6\times10^{10}$–$3.2\times10^{11}$ s）。
- 代表性结果：
  - $D_f=2$、$\alpha=2.26\times10^{-4}$：$\sigma_{\ln T}=0/1/2$ 时最大期望回收率 0.2994/0.1653/0.1053，对应最优中位 $T_{\mathrm{eff}}=923200$/767361/436516 s；
  - $D_f=3$、$\alpha=2.26\times10^{-4}$：0.3310/0.2073/0.1250，对应 270373/229087/270373 s；
  - $D_f=2$、$\alpha=1$：0.44554/0.22619/0.13237，对应 42851/42851/42851 s；
  - $D_f=3$、$\alpha=1$：0.36074/0.21300/0.12820，对应 6791.45/6791.45/6791.45 s。
- 低 $\alpha$ 会把最优中位停留时间推向更长（例如 $D_f=2$、$\sigma_{\ln T}=0$ 时从 42851 s 增至 923200 s），但在自由优化中位时间的前提下，仍能保持 >0.1 的峰值期望回收率；非均一旅行时间仍是更大的峰值削减因素（$\sigma_{\ln T}=1$ 时峰值约减半，$\sigma_{\ln T}=2$ 时约为 1/3）。

### 2.2 部分通道化界限

`phase17_joint_fastflow_fraction.csv`：

- 10 个 $(D_f,\alpha)$ 组合在均匀开放期通过下都能达到 0.01、0.05、0.10 的目标回收率（10/10、10/10、10/10）。
- 达到下游回收率 0.10 所需最小快速流比例范围为 **0.22445–0.33395**；低 $\alpha$（$2.26\times10^{-4}$）使所需快速流比例升至约 0.32–0.33，而高 $\alpha$ 端约为 0.22–0.30。所需加速取决于参数点：高 $\alpha$/紧实端仍约 $10^6$–$10^7$；低 $\alpha$ 长停留端（$D_f=2$、$\alpha=2.26\times10^{-4}$、$\sigma_{\ln T}=0$，最优中位 $T_{\mathrm{eff}}=923200$ s）把相对二维 Darcy 的朴素加速下界降至约 $1.73\times10^4$，但仍需 4 个数量级以上的时间尺度补偿（详见 Phase 18 的 `phase18_quantitative_anchors.csv`）。
- 最大质量守恒误差 $3.25\times10^{-7}$。

图见 `figures/phase17_joint_ensemble.png`。

## 3. 局限

- $\alpha$ 来自 Phase 14 的 CCC 经验代理情景，CCC 锚定于室温 NaNO₃ 中 AuNP；$\alpha$ 值不是 Ag₂S 热液实验测量。
- 对数正态旅行时间分布与两群体“快/慢”划分没有天然约束；未考虑通道间混合、再悬浮或床层交换。
- 输运扫描 $n_{\mathrm{bins}}=64$（低于 Phase 13 的 96 分箱），与 Phase 13/15 的数值存在约 1% 量级差异；Phase 17 用于联合情景排序，不作精确峰值预测。
- 仍不构成矿床预测。

## 4. 复现

```bash
python src/run_phase17.py
python src/plot_phase17.py
python -m pytest tests -q
```

结果：`results/phase17_joint_open_pass.csv`、`phase17_joint_ensemble_optima.csv`、`phase17_joint_fastflow_fraction.csv`、`phase17_summary.json`；图：`figures/phase17_joint_ensemble.png`。
