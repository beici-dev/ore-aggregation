# Phase 3 报告：DLVO 筛选与流体化学约束

> 状态：探索性筛选计算（2026-12-15）。所有参数为示例值，尚未与具体矿物/流体或实验标定。

## 1. 模型

两个等半径球形颗粒（$a=5$ nm）的 DLVO 相互作用：

- van der Waals 吸引：$V_A(h)=-\frac{A_H}{6}\left[\frac{2a^2}{r^2-4a^2}+\frac{2a^2}{r^2}+\ln\frac{r^2-4a^2}{r^2}\right]$，$r=2a+h$；
- 线性化恒电位双电层排斥：$V_R(h)=2\pi\varepsilon_0\varepsilon_r a\psi^2\ln(1+e^{-\kappa h})$；
- Debye 长度 $\kappa^{-1}=\left[\frac{2N_A e^2 (1000 I)}{\varepsilon_0\varepsilon_r k_BT}\right]^{-1/2}$（1:1 电解质）；
- 能垒近似：$\alpha \approx \min(1,e^{-V_{\max}/k_BT})$。

默认示例参数：$T=523.15$ K，$\varepsilon_r=30$，$A_H=10^{-20}$ J，$a=5$ nm；扫描 $I\in[10^{-3},1]$ M（15 点）与 $|\psi|\in[0,100]$ mV（11 点），共 165 点。

## 2. 结果（数字取自 `results/`）

- 165 个参数点中，$\alpha\ge0.1$ 有 117 点，$\alpha\ge0.01$ 有 149 点；最小值 $8.3\times10^{-4}$，最大值 1（`phase3_summary.json`）。
- 在 250°C、5 nm 颗粒下，DLVO 能垒对表面电位和离子强度敏感：
  - $I=0.1$ M、$|\psi|=60$ mV：能垒约 1.09 $k_BT$，$\alpha\approx0.337$；
  - $I=0.1$ M、$|\psi|=80$ mV：能垒约 2.57 $k_BT$，$\alpha\approx0.077$；
  - $I=0.001$ M、$|\psi|=80$ mV：能垒约 4.43 $k_BT$，$\alpha\approx0.012$；
  - $I=1$ M、$|\psi|=100$ mV：能垒约 2.07 $k_BT$，$\alpha\approx0.127$。
- 与 Phase 1 的门槛结合：在 $10$ mg L$^{-1}$ 下，只有接近 $\alpha\gtrsim0.3$ 才产生可观的 $>1\ \mu$m 聚集体；因此高表面电位/低盐度条件会显著压缩微粒聚集—沉降路径的可行域。

## 3. DLVO 筛选提出的地质问题

1. 成矿流体中金属/硫化物/氧化物微粒的实际表面电位是多少？哪些配体、pH、氧化还原条件能使其接近等电点或降低能垒？
2. 高盐度热液（$I\sim0.1$–$1$ M）是否足以屏蔽静电排斥，使 $\alpha$ 进入可聚集区？
3. 高温低介电常数环境下 DLVO 近似是否仍适用？需要实验或分子模拟验证；
4. 剪切/流体混合是否会提供额外碰撞能垒跨越机制？

## 4. 局限

- 使用线性化恒电位、等半径球近似；$\varepsilon_r=30$、$A_H=10^{-20}$ J 是示例值；
- 未包含配体/有机物/水化层/空间位阻、非 DLVO 力、表面电荷不均一；
- 单金属体系未指定（Au、Cu、Fe–Mn 等矿物表面化学差异大）；
- 未与流体包裹体、实验 ξ 电位或聚集实验对比；
- 结果只用于提出待验证的化学窗口，不支持具体矿床结论。

## 5. 复现

```bash
python src/run_phase3.py
python src/plot_phase3.py
python -m pytest tests -q
```

结果：`results/phase3_dlvo_map.csv`、`results/phase3_energy_profiles.csv`、`results/phase3_summary.json`；图：`figures/phase3_dlvo_alpha.png`。
