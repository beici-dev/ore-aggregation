# I6 最小通道化下界：第一轮参数扫描小试

> 状态：探索性数值小试（2026-12-18）。复用 `ore-aggregation` 的 Phase 17 一维栓塞流聚集—沉降模型，
> **不是天然矿床标定，也不是“未被发现”或“子刊录用”的证明**。所有数值均来自本目录 `results/`。

## 1. 本轮要回答的问题

Phase 17 仅在 $C_0=10\ \mathrm{mg\,L^{-1}}$、$H=1\ \mathrm{mm}$、$D_f\in\{2,3\}$ 的有限工况上给出
“达到下游半段回收率 0.10 所需最小快速流比例约 0.22–0.33、且最优停留时间远短于 Phase 6 二维 Darcy
输运时间”的单点结论。本轮按 Phase 19 的 I6 定义，把扫描扩展到：

- 附着效率 $\alpha\in\{2.26\times10^{-4},\ 0.0705,\ 0.3,\ 1.0\}$；
- 入口浓度 $C_0\in\{1,\ 10,\ 50\}\ \mathrm{mg\,L^{-1}}$；
- 分形维数 $D_f\in\{2.0,\ 2.5,\ 3.0\}$；
- 有效截留高度 $H\in\{10^{-4},\ 10^{-3},\ 10^{-2}\}\ \mathrm{m}$；
- 开放期输运时间 $t_{\mathrm{open}}\in[10,\ 10^6]\ \mathrm{s}$（25 个对数点）。

共 108 个参数组合、2720 个模型点（其中 1 个低 $\alpha$、大 $H$ 组合在上边界附近达到峰值，追加了
20 个延伸点定位真实峰值）。目标量是下游半段回收率 $Y=D_{\mathrm{end}}\times
f_{\mathrm{downstream}}$ 的最大值 $Y_{\max}$，以及理想两群体混合下达到 $Y^\star=0.10$ 所需的最小快速流比例
$f_{\mathrm{fast,min}}=Y^\star/Y_{\max}$。

模型参数固定为 Ag 130 °C 基准：$T=403.15\ \mathrm{K}$、$\mu=2.414\times10^{-5}\times
10^{247.8/(T-140)}\ \mathrm{Pa\,s}$、$\rho_p=7200\ \mathrm{kg\,m^{-3}}$、
$\rho_f=934\ \mathrm{kg\,m^{-3}}$、$r_0=5\ \mathrm{nm}$、$G=100/0.0796839\ \mathrm{s^{-1}}$、
$n_{\mathrm{bins}}=64$。`T_eff = t_open / 0.0796839` 为 Phase 17 一致的有效停留时间定义。

## 2. 数值验证

- 与 Phase 17 在重叠工况（$C_0=10\ \mathrm{mg\,L^{-1}}$、$H=1\ \mathrm{mm}$、$\alpha$ 四个值、
  $D_f\in\{2,3\}$、$t_{\mathrm{open}}\le10^5\ \mathrm{s}$）的 16 个重叠点比较：
  `downstream_half_yield` 最大绝对差为 **0.0**（逐点复现）。
- 全部 2720 个点的最大质量守恒相对误差为 **$5.28\times10^{-7}$**。
- 108/108 个组合均完成；没有失败点，最大峰值不再落在时间网格边界上。
- 数值注意：`LSODA` 在少数高 $\alpha$、高 $C_0$、$H=10\ \mathrm{mm}$ 的点会进入收敛失败循环；
  本轮用独立子进程 60 s 超时保护，并对唯一超时组合改用 `BDF(max_step=0.02)` 完成（质量误差
  $\le3.8\times10^{-7}$），未修改或伪造任何模型输出。

## 3. 结果

![I6 pilot summary](figures/pilot_i6_summary.png)

### 3.1 总体

- $Y_{\max}=0.2921$–$0.6422$（中位数 0.3334），**108/108 组合均能超过目标 0.10**。
- 最优 $T_{\mathrm{eff}}=8.55\times10^2$–$9.97\times10^6\ \mathrm{s}$（中位数
  $6.41\times10^4\ \mathrm{s}$），全部远低于 Phase 6 的二维 Darcy 物理时间
  $1.596\times10^{10}$–$3.192\times10^{11}\ \mathrm{s}$。
- 达到 $Y^\star=0.10$ 所需最小快速流比例
  $f_{\mathrm{fast,min}}=0.1557$–$0.3424$（中位数 0.3000）；91/108 组合需要
  $f_{\mathrm{fast,min}}>0.25$，54/108 组合需要 $>0.30$。
- 相对最快二维 Darcy 输运时间的朴素加速因子为 **$1.60\times10^3$–$1.87\times10^7$**；
  若相对最慢二维时间，则为 $3.20\times10^4$–$3.73\times10^8$（对应约 $10^{3.2}$–$10^{8.6}$ 倍）。

> 注：以下 3.1–3.3 节为 25 点时间网格上的原始峰值。第二轮无量纲分析用局部对数抛物插值修正后，
> 连续峰值范围为 $Y_{\max}=0.2985$–$0.6807$、$T_{\mathrm{eff}}=951$–$1.046\times10^7\ \mathrm{s}$、
> $f_{\mathrm{fast,min}}=0.1469$–$0.3350$；主曲线与修正结果见 [SCALING.md](SCALING.md)。

### 3.2 按关键参数分组（中位数与全范围）

| $\alpha$ | $Y_{\max}$ 范围 | $T_{\mathrm{eff}}$ 中位数 (s) | $f_{\mathrm{fast,min}}$ 范围 | 加速因子（相对最快 2-D） |
|---:|---:|---:|---:|---:|
| $2.26\times10^{-4}$ | 0.2921–0.3329 | $4.37\times10^5$ | 0.3004–0.3424 | $1.60\times10^3$–$4.02\times10^5$ |
| 0.0705 | 0.2951–0.5150 | $6.41\times10^4$ | 0.1942–0.3389 | $8.66\times10^3$–$4.43\times10^6$ |
| 0.3000 | 0.2994–0.6063 | $3.97\times10^4$ | 0.1649–0.3340 | $1.40\times10^4$–$1.16\times10^7$ |
| 1.0000 | 0.3107–0.6422 | $1.52\times10^4$ | 0.1557–0.3219 | $3.65\times10^4$–$1.87\times10^7$ |

- **$\alpha$ 是最主要的控制因素**：高附着效率使聚集在更短时间内完成，最优 $T_{\mathrm{eff}}$ 缩短、
  峰值回收率升高、所需快速流比例下降；低 $\alpha$ 端把时间窗口推长到约 $10^7\ \mathrm{s}$，但依然
  比二维 Darcy 时间快至少约 $10^3$ 倍。
- **$D_f$ 影响明显**：多孔絮体（$D_f=2$）在最优窗口的 $Y_{\max}$ 可达 0.642，紧实颗粒
  （$D_f=3$）最高只有 0.474；但 $D_f=3$ 的最优时间整体更短（中位数 $2.46\times10^4$ vs
  $1.35\times10^5\ \mathrm{s}$）。
- **$H$ 主要控制时间窗口与峰值上限**：$H=10\ \mathrm{mm}$ 时最优时间更长、峰值可达 0.642；
  $H=0.1\ \mathrm{mm}$ 时峰值最高仅 0.381，且所需快速流比例下限升至 0.262。
- **$C_0$ 作用较弱且与 $\alpha$、$D_f$、$H$ 耦合**：$C_0=50\ \mathrm{mg\,L^{-1}}$ 给出最高峰值
  0.642、最短中位最优时间 $2.46\times10^4\ \mathrm{s}$，但 $C_0=1$ 与 10 的范围大量重叠；单靠提高
  $C_0$ 不能消除通道化时间尺度约束。

### 3.3 最有利与最不利组合

- 最有利（最小加速需求）：$\alpha=2.26\times10^{-4}$、$C_0=1\ \mathrm{mg\,L^{-1}}$、$D_f=2$、
  $H=10\ \mathrm{mm}$；$T_{\mathrm{eff}}\approx9.97\times10^6\ \mathrm{s}$、$Y_{\max}\approx0.3023$，
  相对最快二维时间仍需约 **$1.60\times10^3$ 倍**加速，$f_{\mathrm{fast,min}}\approx0.331$。
- 最高峰值：$\alpha=1$、$C_0=50\ \mathrm{mg\,L^{-1}}$、$D_f=2$、$H=10\ \mathrm{mm}$；
  $T_{\mathrm{eff}}\approx2.46\times10^4\ \mathrm{s}$、$Y_{\max}\approx0.6422$、
  $f_{\mathrm{fast,min}}\approx0.1557$。

## 4. 解释与边界

- 在本模型和本参数网格内，**0.10 下游半段回收率目标本身不是瓶颈**：只要停留时间落在
  $10^3$–$10^7\ \mathrm{s}$ 的最优窗口内，所有组合都能超过 0.29。真正的约束是：该窗口比区域尺度
  二维 Darcy 断层阀的物理输运时间快 3–9 个数量级，且需要至少约 16%–34% 的流体走快速路径
  （多数组合约 25%–34%）。因此 I6 的“最小通道化下界”在本轮扫描中没有被反例推翻，反而在更宽
  参数空间上表现为**时间尺度差距恒久存在、所需快速流比例不低**。
- 这里的最优时间是在每个参数组合上**自由搜索**得到的最佳窗口，并非天然断层阀的预测停留时间；
  不能据此声称天然系统一定存在这些最佳窗口。
- “快速流比例”沿用 Phase 17 的理想两群体线性混合近似：忽略慢速背景的有限贡献、快速与慢速流体的
  混合/再悬浮/破碎以及二维非均质流场；因此它是筛选性下界，不是完整二维颗粒输运结果。
- $\alpha$ 仍是 Phase 14 的 DLVO/CCC 代理情景，不是 Ag₂S 热液实验测定；$G$、$r_0$、固定 $H$ 等为
  示例参数。
- 证伪仍待完成：若包含再悬浮、破碎、大截留高度和真实二维裂隙流的模型在自然时间尺度下无需通道化
  即可给出 $>0.10$ 下游回收率，则 I6 论断被推翻或需缩窄适用域。

## 5. 下一步最小步骤

1. ~~**无量纲塌缩与解析标度**~~（**第二轮已完成**）：定义 $t_B$、$v_0$、$\Pi_H=H/(v_0t_B)$ 与
   $\tau=t/t_B$，得到按 $D_f$ 分族的峰值主曲线；详见 [SCALING.md](SCALING.md)。
2. ~~**扩展路径长度与剪切/流速**~~（**第三轮已完成**）：扫描 $G=0.1$–$10^4\ \mathrm{s^{-1}}$，
   加入 $\Gamma=G\mu r_0^3/(k_BT)$ 与长度—开度判据 $L^*/b=Gt_{\mathrm{opt}}^*$；详见
   [SHEAR_LENGTH.md](SHEAR_LENGTH.md)。
3. ~~**向二维/再悬浮模型升级**~~（**第四轮降阶试点已完成**）：在 Phase 6 二维 Darcy 开放断层流场
   上沿 11 条流线耦合聚集—沉降与准稳态再悬浮/永久埋藏，直接检验 I6 核心证伪条件并对比天然脉系几何。
   结果：无再悬浮时下游半段产率数值为零（$\le2.8\times10^{-11}$，即使 $H$ 放大到 10 m），I6 成立；
   允许可逆再悬浮/缓慢永久埋藏时，$D_f=2$ 可在全部孔隙度下达到约 0.195–0.199、$D_f=3$ 在短输运
   时间端达到约 0.195，**核心证伪条件在极低 $f_{\mathrm{perm}}$ 参数域被满足**（H=1 mm 需
   $f_{\mathrm{perm}}\sim10^{-11}$–$10^{-10}$，相当于再悬浮秒级/永久埋藏万年以上，或 $H$ 远大于脉宽）。
   因此 I6 应表述为条件性下界；详见
   [round4_2d_resuspension/ROUND4_2D_RESUSPENSION.md](round4_2d_resuspension/ROUND4_2D_RESUSPENSION.md)。

## 6. 文件与复现

```bash
# 在仓库根目录下运行
cd i6_channelization_bound
python run_pilot_i6.py
python plot_pilot_i6.py
python scaling_i6.py
python plot_scaling_i6.py
python run_shear_i6.py
python analyze_shear_i6.py
python plot_shear_i6.py
```

- `run_pilot_i6.py`：108 组合扫描、超时保护、验证汇总；
- `plot_pilot_i6.py`：生成 `figures/pilot_i6_summary.png` / `.pdf`；
- `scaling_i6.py`、`plot_scaling_i6.py`：无量纲主曲线、峰值修正与 `figures/i6_dimensionless_collapse.*`；
- `SCALING.md`：第二轮无量纲塌缩与解析标度报告；
- `run_shear_i6.py`、`analyze_shear_i6.py`、`plot_shear_i6.py`：第三轮剪切/路径长度扫描、分析与
  `figures/i6_shear_length.*`；
- `SHEAR_LENGTH.md`：第三轮剪切率与路径长度扩展报告；
- `results/pilot_i6_shear_peaks.csv`、`pilot_i6_shear_fits.json`、`pilot_i6_shear_by_G.csv`、
  `results/shear_combos/`：第三轮峰值、拟合与原始曲线；
- `results/pilot_i6_summary.csv`、`pilot_i6_summary.json`：25 点网格的逐组合汇总与总览；
- `results/pilot_i6_scaling_refined.csv`、`pilot_i6_scaling_fits.json`：连续峰值、无量纲数与拟合参数；
- `results/pilot_i6_peak_validation.csv`：5 组加密复核；
- `results/pilot_i6_open_pass_scan.csv`：2720 个模型点；
- `results/pilot_i6_by_alpha.csv`、`pilot_i6_by_Df.csv`：分组汇总；
- `results/combos/`：每个组合的原始扫描曲线（`combo_000.csv`–`combo_107.csv`）；
- `round4_2d_resuspension/`：第四轮二维 Darcy + 流线输运/再悬浮与天然脉系对比报告、脚本、图件和结果。

注：复现时若 `results/combos/` 已存在，脚本会校验并复用；删除该目录可从头重算。
