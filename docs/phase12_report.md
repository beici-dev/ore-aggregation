# Phase 12 报告：全文/网络核验参数提取与 Au vs Ag 目标体系筛选

> 状态：全文本参数提取与目标体系决策（2026-12-16，v0.7.0 发布后的后续工作）。来源为 6 个新下载的开放获取全文/作者稿与已在 `literature/web_evidence_excerpts.json` 中的 3 个来源；共整理 52 条可核查参数行，逐字引文校验 0 条不匹配。仍不是实验标定，也不是系统综述。

## 1. 新增全文与参数表

新增阅读并保存摘录的开放获取来源（`literature/fulltext_evidence_excerpts.json`）：

1. **Nature Communications 2024**, DOI `10.1038/s41467-024-54726-9`（Poshan Ag₂S 纳米颗粒聚集；CC-BY 文章）。
2. **Nature Communications 2025**, DOI `10.1038/s41467-025-57740-7`（贵金属硫化物/硫盐纳米-微米包裹体与流化模型）。
3. **Scientific Reports 2023**, DOI `10.1038/s41598-023-41756-4`（El Hilo 沸腾卤水纳米材料堆积）。
4. **Minerals 2017**, DOI `10.3390/min7090163`（浅成低温 Au/electrum 纳米颗粒与聚集综述）。
5. **Minerals 2012**, DOI `10.3390/min2030228`（Sleeper 等 11 个矿床的纳米颗粒结构证据）。
6. **Pamies et al. 2014**, DOI `10.1007/s11051-014-2376-4`（金纳米颗粒盐致聚集实验；作者稿 PDF）。

并入此前的 Liu et al. 2019、Barton 2019、Bhuyan & Panigrahi 2026，共 9 个来源。参数表在 `results/phase12_parameter_table.csv`，字段包含来源、DOI、原文引句、类别、数值范围、单位、证据类型（直接观测/实验/模型/热力学估计等）、与模型的关系。摘要式说明：52 行中无引文不匹配。

## 2. 关键参数提取（数字均来自 `results/phase12_parameter_table.csv` / `phase12_summary.json`）

### 2.1 流体温度与盐度

- **Poshan Ag–Pb–Zn 矿床**：早白垩世矿化流体 263–347 °C、盐度 ≤5.1 wt% NaCl 当量；晚中新世（Ag₂S 纳米颗粒→高品位银矿）阶段低温，约 **130 °C**（绿泥石温度计）；辉银矿（acanthite）稳定在约 **<177 °C** 以下。
- **El Hilo / Natividad（Sci Rep 2023）**：沸腾流体均一温度 **273–397 °C**，盐度 **13.9–18.7 wt% NaCl 当量**（换算约 **2.76–3.94 mol/kg 水**，与密度无关的 molality 近似）。
- **Nature Communications 2025 的 El Hilo 样品**：流体包裹体均一温度 273–397 °C，盐度 14–19 wt% NaCl 当量（约 2.79–4.01 mol/kg 水）；矿体宽约 5 cm（2025 样品最高 2 wt% Au、31 wt% Ag；2023 矿段最高 0.2 wt% Au、3.1 wt% Ag）。
- **黑烟囱流体**：250–325 °C（Gartman 等，Phase 10 已提取）；浅成低温矿床通常 <350 °C（Saunders 2017）。
- **对模型的意义**：默认 250 °C 只覆盖部分体系；Poshan Ag₂S 阶段（~130 °C）需要更低温度的下一次模型更新。El Hilo 的 13.9–18.7 wt% NaCl 当量换算为约 2.76–3.94 mol/kg 水，远高于 Barton 的经典 DLVO 适用上限 0.2 M（约 1.17 wt% 当量），因此不能直接用当前 DLVO 筛选预测 El Hilo 沸腾高盐流体。

### 2.2 金属浓度、品位与富集反差

- **银**：Poshan 等银矿床流体银浓度从 ppb 到 **<30 ppm**（≈mg/L）；高品位矿石常 **>1000 g/t Ag**，局部达 wt% 级；Poshan 总资源 2533 t Ag（品位 243 g/t）。高品位矿脉厚 1–5 cm。按摘要：1000 g/t = 0.1 wt%。
- **金**：黑烟囱聚焦流总 Au 1.6–5.4 nM（$3.15\times10^{-4}$–$1.06\times10^{-3}$ mg/L），弥散流 26.7 nM（$5.26\times10^{-3}$ mg/L，Phase 10）；El Hilo 2025 估算流体在 10 wt% NaCl 当量条件下 Au 溶解度约 **0.1 ppm**、Ag₂S 约 **50 ppm**；但实验胶体金在含硅硫体系可达约 **95 ppm**（Liu 2019）。
- **对 $C_0$ 的含义**：模型 $C_0=10$ mg/L（LHS 1–100 mg/L）与银流体浓度范围（ppb–<30 ppm）**直接重叠**；若解释为金质量浓度，则只与高胶体金实验上界（95 ppm）相容，而比黑烟囱/典型 Au 溶解度（0.1 ppm 级）高 1–2 个数量级或更多。银矿体系对 $C_0$ 的解释更自然。

### 2.3 颗粒与聚集体尺寸

- **Poshan**：Ag₂S 纳米颗粒多数 **~5–25 nm**（HRTEM），伴随 **~1 µm** 的 Ag₂S 微米颗粒、枝晶和 acanthite 晶体；直接观察到纳米颗粒絮凝成胶体聚集体。
- **El Hilo**：acanthite 由 **~10–25 nm** 球形纳米颗粒聚集而成；electrum 纳米颗粒最大 **~30 nm**；pearceite-polybasite/electrum 单个颗粒 **~5–15 nm**，electrum 密排团簇可达 **100 nm**；electrum 包裹体可达 50 µm；electrum 的 Au/(Au+Ag) 比 0.3–0.7。
- **Au/Ag 体系的其他证据**：黑烟囱自然金 <50 nm–2 µm；Nature Comms 2025 的 PMIs 5 nm–40 µm，100 个 PMI 平均 61.3 wt% Ag、2.4 wt% Au；Sleeper 推断聚集单元约 100–1000 nm，fractal dendrites 从 <0.1 mm 到 >10 cm，electrum-rich bands 含 50–70 vol% electrum，记录到数百次金沉积事件。
- **对模型的意义**：Ag₂S 的 5–25 nm → ~1 µm 中间尺度与模型 5 nm 单体到微米分箱范围匹配；模型上限 1 mm 仍超出自然观测，>10 µm 的 Stokes 沉降需修正。低温和高盐下颗粒表面化学/稳定机制仍未知。

### 2.4 胶体稳定性与 DLVO 约束

- **Pamies et al. 2014（298 K、pH 7，NaNO₃）**：柠檬酸包覆 AuNP（DLS 直径约 13 nm，nominal 10 nm， hydrodynamic radius 6.5 nm）；临界聚沉浓度 CCC≈**0.075 M** 一价电解质；**>0.1 M** 快速絮凝，聚集体约为 nominal 尺寸 100 倍。说明在室温下金胶体在 0.075–0.1 M 附近已失稳。
- **Barton 2019**：经典 DLVO 上限 0.2 M NaCl；地质“稀”热液约 0.5 M NaCl 当量；Frondel 1938 高温金胶体仅在 0.075 M、150–250 °C 稳定；硅胶体可稳定金胶体；表面电位温压依赖未知。
- **Liu 2019**：Na₂S 体系金胶体自身在 150 °C 不稳定，但含 0.5–1.5 wt% 胶体硅时可稳定到 300 °C；350 °C 随硅颗粒聚集/沉积；胶体金浓度可达约 95 ppm。
- **对模型的意义**：实验胶体稳定性数据主要来自 Au（室温到 300 °C），且高盐（El Hilo 的 13.9–18.7 wt% NaCl≈2.76–3.94 mol/kg）远超经典 DLVO 和已有 CCC 范围；Ag₂S 在含硫热液中的 ζ 电位/CCC/聚集速率是最大的数据缺口。

### 2.5 断层阀与流速

- Bhuyan & Panigrahi (2026) 二维孔隙弹性模型：破裂间隔 58.3–147.6 yr，围岩渗透率 $10^{-22}$ m²、断层增强 $10^7$ 倍，并指出持续封闭可能使旋回停止。
- Nature Comms 2025：对流化包裹体，`<0.1 m/s`（摘要）/`<0.01 m/s`（小包裹体）的流体上升速率上界；天然断层阀周期/占空比和通道化路径长度仍无直接测量。

## 3. 目标体系筛选：Ag vs Au

`results/phase12_object_scorecard.csv` 用 7 个准则（权重合计 12）做透明评分：

| 准则（权重） | Ag 评分 | Au 评分 |
| --- | ---: | ---: |
| 天然纳米颗粒聚集直接证据（2） | 2 | 2 |
| 流体金属浓度与 $C_0=1$–100 mg/L 重叠（3） | 2 | 1 |
| 粒径与模型 5 nm–1 µm 匹配（1） | 2 | 2 |
| 热液温度/盐度与模型适用性（2） | 1 | 1 |
| 定量胶体/DLVO 实验数据（2） | **0** | 2 |
| 矿石品位富集反差（1） | 2 | 2 |
| 观测基准完整度（1） | 2 | 2 |
| **加权总分（满分 24）** | **18** | **19** |

**加权总分 Au 略高（19 vs 18），但 Au 的优势仅来自“已有定量胶体/DLVO 实验数据”，且其流体 Au 浓度与 $C_0$ 存在系统性不匹配。** 把“流体浓度与 $C_0$ 是否可直接对应”作为硬门槛，则 Ag 通过、Au 需要额外假设（高胶体远平衡流体或 $C_0$ 代表总颗粒/脉石负载）。因此建议：

- **首要天然目标体系：富 Ag 的 Au–Ag–S 浅成低温热液体系（acanthite/Ag₂S 纳米颗粒）**，以 Poshan 型低温阶段（~130 °C、Ag 流体 <30 ppm、5–25 nm Ag₂S NPs → ~1 µm 微米颗粒 → 枝晶 → acanthite、高品位 >1000 g/t 至 wt% 级）为第一基准。
- **共同/次目标：El Hilo 型沸腾 Au–Ag 体系**（273–397 °C、13.9–18.7 wt% NaCl 当量、acanthite/electrum 纳米颗粒 5–30 nm、团簇至 100 nm、局部极高品位），用于检验沸腾/高盐下的颗粒聚集与沉积触发。
- **Au 实验数据的角色**：Pamies 2014、Barton 2019、Liu 2019 只能作为 DLVO/胶体稳定性的**临时类比**，不能冒充 Ag₂S 标定；下一步实验应优先测 Ag₂S 纳米颗粒在含硫/含硅热液中的 ζ 电位、CCC 和聚集速率。

## 4. 证据缺口与下一步

1. 完成 Ag₂S 纳米颗粒在硫/硅体系、不同温度/pH/盐度下的实验（ζ 电位、粒径、聚集速率）。
2. 在高盐（2.76–3.94 mol/kg）与高温下扩展/替代经典 DLVO：考虑多价离子、配体、硅胶体稳定化、非 DLVO 力；当前 Phase 3/4 的高盐结果只作筛选。
3. 建立 ~130 °C（Poshan 型）与 273–397 °C（El Hilo 型）两套温度依赖参数；用 Phase 12 参数范围重新运行可行域与桥接界限。
4. 补充天然断层阀周期/占空比与通道长度/流速观测；当前 1168 yr 和 58.3–147.6 yr 都只是模型值。
5. 若仍无法获得实验条件，至少先按 Phase 12 的新参数范围重新标定 $C_0$、粒径与盐度，并明确哪些结论对 Ag 体系成立、哪些只对 Au 胶体实验成立。

## 5. 复现

```bash
python src/run_phase12.py
python src/plot_phase12.py
python -m pytest tests -q
```

结果：`results/phase12_parameter_table.csv`、`phase12_object_scorecard.csv`、`phase12_summary.json`；来源摘录：`literature/fulltext_evidence_excerpts.json`；图：`figures/phase12_evidence.png`。
