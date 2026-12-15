"""Phase 19: standalone-paper research opportunity portfolio.

Reads the rapid OpenAlex novelty screen (literature/phase19_openalex_screen.json)
and saved verified sources; builds a portfolio of eight candidate standalone
papers with hypotheses, novelty boundaries, required data, planned figures,
falsification tests and transparent internal heuristic scores.

No claim of absolute novelty or journal acceptance is made. Screening is
metadata/abstract-level only and not a systematic review.
"""
from __future__ import annotations

import csv
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "results"
LIT = ROOT / "literature"
RES.mkdir(exist_ok=True)

screen = json.loads((LIT / "phase19_openalex_screen.json").read_text(encoding="utf-8"))
saved_sources = []
for fn in ["fulltext_evidence_excerpts.json", "web_evidence_excerpts.json"]:
    saved_sources.extend(json.loads((LIT / fn).read_text(encoding="utf-8")))

doi_meta = {}
for r in screen:
    if r.get("doi"):
        doi_meta.setdefault(r["doi"].lower(), {
            "title": r["title"], "year": r["year"], "venue": r["venue"], "doi": r["doi"],
            "source": "phase19_openalex_screen",
        })
for s in saved_sources:
    if s.get("doi"):
        doi_meta.setdefault(s["doi"].lower(), {
            "title": s["title"], "year": s["year"], "venue": s.get("source_type", "saved_verified_source"),
            "doi": s["doi"], "source": "saved_verified_excerpts",
        })


def resolve_dois(dois):
    out = []
    for d in dois:
        key = d.lower()
        if key not in doi_meta:
            raise KeyError(f"DOI not in saved screen/sources: {d}")
        m = doi_meta[key]
        out.append({
            "doi": m["doi"],
            "title": m["title"],
            "year": m["year"],
            "venue": m["venue"],
            "meta_source": m["source"],
        })
    return out


P = [
    {
        "idea_id": "I1",
        "short_name": "胶体聚集时钟",
        "working_title": "Colloidal chronometry: inverting nanoparticle aggregation textures to time hydrothermal ore-forming pulses",
        "paper_type": "method/theory + natural demonstration (analytical/experimental calibration)",
        "one_sentence_thesis": ("天然 Ag2S/electrum 纳米颗粒的粒径分布、聚集比例与枝晶结构，可能记录成矿脉冲的持续时间；"
                                "用聚集—沉降—生长正演和反演可把 TEM/SEM 结构转化为秒—年尺度的“胶体时钟”。"),
        "core_hypothesis": ("Poshan 型 Ag2S（~5–25 nm 颗粒 → 胶体聚集体 → ~1 μm 微粒 → 枝晶/辉银矿）的聚集状态受动力学控制；"
                            "在独立约束的 α(T,I,silica)、C0 与 Df 下，聚集结构可反演出成矿脉冲持续时间；快速聚集对应短脉冲，"
                            "强稳定化对应长脉冲，二者在粒径分布轨迹上可区分。"),
        "why_novel_standalone": ("把“成矿持续时间”问题从传统同位素年代学/扩散年代学转到胶体聚集结构，形成独立的测速计方法论文；"
                                 "不依赖 AGGREGATE 整套输运模型成立，可单独应用于多个浅成低温/造山型矿床。"),
        "closest_dois": ["10.1038/s41467-024-54726-9", "10.3390/min2030228", "10.5194/gchron-2-425-2020"],
        "distinction_from_closest": ("Chai 2024 与 Saunders 2012 提供天然纳米颗粒/聚集结构描述但未反演时间；"
                                     "常规高精度 U-Pb/Re-Os 年代学分辨率通常达不到单个成矿脉冲的秒—年尺度；未检索到胶体聚集时钟的直接同题研究。"),
        "novelty_screen_note": ("2026-12-16 OpenAlex 快速筛选（4 组检索、21 条记录）未发现直接同题论文；"
                                "检索词 top 结果多为无关的纳米毒理/材料或常规年代学文献。仅元数据/摘要筛选，不是系统综述。"),
        "planned_figures": ("图 1 合成“聚集年龄”图谱：不同 α、C0、Df 下粒径分布/中位半径/>1 μm 分数随时间的演化；"
                            "图 2 反演流程与可识别性（时间—α—C0—Df 简并）；"
                            "图 3 应用 Poshan/El Hilo/Sleeper 天然 TEM 统计得到持续时间包络并与独立温压/年龄交叉检验；"
                            "图 4 后沉积熟化/溶解混杂的判别指标与失败模式。"),
        "methods_and_data": ("天然样品 TEM/SEM/EDS 图像定量；流体包裹体温压盐度；相稳定性；"
                             "胶体聚集动力学/α 实验标定（Phase 18 P1/P2）；贝叶斯/MCMC 反演与合成盲测；"
                             "把现有 Phase 13/15 正演模型作为起点并加入非稳态脉冲边界。"),
        "minimal_publishable_unit": ("方法框架 + 合成可识别性分析 + 一个天然矿床（Poshan 或 El Hilo）的盲测/交叉验证；"
                                     "不需要等待整套成矿模型链被验证。"),
        "falsification_test": ("若天然粒径分布主要被后沉积 Ostwald 熟化/重结晶改造，或即使加入独立温压与流体化学约束，"
                               "时间、α、C0、Df 仍严重不可识别，或反演持续时间与独立年代学/流体包裹体约束冲突，则“胶体时钟”失败或只能降级为半定量指标。"),
        "risks": "高：天然样品保存性、α/Df 实验标定、多参数简并；需要与具备高温胶体实验的实验室合作。",
        "connection": "直接使用 Phase 12 天然颗粒观测、Phase 13/15 动力学与 Phase 18 P1/P2 协议。",
        "target_venue_type": "广谱地球科学/地球化学综合期刊（如 Geology、EPSL、Communications Earth & Environment 类型；仅为目标类型，非接收承诺）",
        "effort": "中等—高（建模 3–6 个月；实验/分析合作 12 个月以上）",
        "scores": {"novelty": 5, "impact": 5, "feasibility": 3, "standalone": 5},
        "tier": "high_risk_high_reward",
        "first_next_step": "先用现有 Phase 13/15 正演做时间—α—C0—Df 可识别性（合成数据反演），确认是否存在可恢复参数组合。",
    },
    {
        "idea_id": "I2",
        "short_name": "自堵塞胶体断层阀",
        "working_title": "Self-clogging colloidal fault valves: deposition-permeability feedback as an ore-shoot and banding generator",
        "paper_type": "theory/model + analogue microfluidic experiment + natural texture test",
        "one_sentence_thesis": ("胶体沉积会局部堵塞裂隙并改变渗透率、剪切与阀开启，从而把均匀流体自组织成局部 ore shoot 与脉状条带；"
                                "这种“自堵塞断层阀”反馈可能是 bonanza 定位的独立机制。"),
        "core_hypothesis": ("在团聚—沉降—堵塞—渗透率反馈耦合模型中存在阈值：低于阈值时分散封堵、高于阈值时发生 runaway 局部堵塞，"
                            "产生 ore shoot/条带；可由无量纲反馈参数（颗粒通量×截留效率×开度变化 vs 阀重开/侵蚀）预测。"
                            "现有 Phase 6、Bhuyan 2026 等模型把渗透率当外生给定，忽略此反馈。"),
        "why_novel_standalone": ("把胶体堵塞（水文/环境胶体文献已有）与热液断层阀/矿脉条带结合，是独立的新机制论文；"
                                 "可用理论+微流控+天然条带单独成篇，不依赖具体银成矿参数。"),
        "closest_dois": ["10.1038/s41467-025-57199-6", "10.1029/2019jb017309", "10.1002/2017gl076216"],
        "distinction_from_closest": ("Nat Commun 2025 是裂隙中二氧化硅化学沉淀导致的压力振荡，不是纳米颗粒胶体堵塞；"
                                     "JGR 2019/GRL 2018 讨论断层密封/渗透率旋回，不含颗粒聚集—沉积反馈；OpenAlex 18 条记录中未检索到“胶体堵塞型断层阀 ore shoot”直接研究。"),
        "novelty_screen_note": "2026-12-16 OpenAlex 快速筛选（3 组检索、18 条记录）；仅元数据/摘要筛选，存在未被检索到的相近工作风险。",
        "planned_figures": ("图 1 无量纲稳定性相图（分散封堵—周期条带—runaway ore shoot）；"
                            "图 2 一维/二维裂隙开度与渗透率演化、颗粒沉积空间分布；"
                            "图 3 预测条带间距/品位尖峰 vs 天然脉条带统计；"
                            "图 4 微流控裂隙堵塞实验的压力—流量时间序列与模型对比。"),
        "methods_and_data": ("在 Phase 6 阀模型上加入开度—渗透率（立方律/Kozeny–Carman）与颗粒沉积/侵蚀项；"
                             "一维解析/二维数值稳定性分析；微流控裂隙池（Ag2S 或模型胶体 + 压差监测）；"
                             "天然条带脉 CL/显微结构/品位剖面统计。"),
        "minimal_publishable_unit": "耦合模型 + 稳定性相图 + 一个微流控或天然条带对比案例即可构成独立论文。",
        "falsification_test": ("若胶体堵塞反馈只会封死入口、抑制下游聚焦而不产生 ore shoot/条带，或实验在自然浓度/通量范围内测不到渗透率反馈，"
                               "或预测条带间距与天然条带系统不符，则机制被否定或需降级为局部封堵效应。"),
        "risks": "中：模型可立即起步；微流控实验和天然条带定量需要额外工作。",
        "connection": "直接扩展 Phase 6 断层阀与 Phase 15/17 输运，响应 Phase 18 G6（固定截留汇假设）。",
        "target_venue_type": "广谱地球物理/地球科学综合期刊（GRL、JGR Solid Earth、Communications Earth & Environment、Geology 类型；仅为目标类型）",
        "effort": "中（建模 2–4 个月；实验 6–12 个月）",
        "scores": {"novelty": 5, "impact": 5, "feasibility": 4, "standalone": 5},
        "tier": "near_term_pilot",
        "first_next_step": "建立一维开度—渗透率—胶体沉积耦合模型，扫描反馈参数确认是否出现局域化/条带分岔。",
    },
    {
        "idea_id": "I3",
        "short_name": "分形絮体孔隙悖论",
        "working_title": "The porosity paradox: fractal floc architecture controls maximum downstream focusing of hydrothermal ore colloids",
        "paper_type": "theory/model + laboratory floc/aggregate settling experiment",
        "one_sentence_thesis": ("多孔分形絮体沉降更慢，但在开放期流动下可把下游聚焦峰值从紧实球的 0.36620 提高到 Df=2 的 0.44565；"
                                "絮体结构因此是非单调控制成矿聚焦距离的关键变量（“孔隙悖论”）。"),
        "core_hypothesis": ("存在 hydrodynamic window（T_eff、Df、Pe）使较慢沉降的多孔絮体既避免入口早沉、又能在下游窗口沉积；"
                            "因此 Df–聚焦产率关系非单调，Df 与沉降速度/粒径分布存在可测诊断关系。"),
        "why_novel_standalone": ("从 Phase 15 反直觉结果出发，升级为自洽分形质量—半径 + 破碎的群体平衡理论，并用实验测 Df/沉降验证；"
                                 "是独立流体—成矿交叉论文，不依赖整套 AGGREGATE 链。"),
        "closest_dois": ["10.1029/2008wr006990", "10.1038/s41598-021-93302-9", "10.3389/feart.2023.1264953"],
        "distinction_from_closest": ("近邻工作集中在河口/沉积物/水处理絮体形态与沉降，没有热液成矿颗粒聚焦/valve window 应用；"
                                     "Phase 15 自身只把 Df 作为有效密度代理，尚未做自洽质量—半径/破碎，因此独立论文需补足这一点。"),
        "novelty_screen_note": "2026-12-16 OpenAlex 快速筛选（3 组检索、18 条记录）未发现“分形絮体 × 热液成矿聚焦”直接同题工作。",
        "planned_figures": ("图 1 Df–T_eff 聚焦产率热图与最优 Df 轨迹；"
                            "图 2 自洽 fractal aggregation-fragmentation 模型结果（质量网格不再按紧实球）；"
                            "图 3 Ag2S/模型絮体合成、Df 与沉降速度实验测量；"
                            "图 4 天然脉中聚集体粒径/孔隙代理与模型预测对比。"),
        "methods_and_data": ("升级 Phase 15 为 m ∝ r^Df 的自洽群体平衡 + 破碎/再悬浮；"
                             "合成 Ag2S 絮体（不同盐度/剪切/硅）测 Df、密度、沉降速度；"
                             "解析/数值相图；天然样品图像分析。"),
        "minimal_publishable_unit": "自洽模型 + 相图 + 实验沉降/Df 验证即可成独立论文。",
        "falsification_test": ("若自洽分形模型（含破碎/再悬浮）中加入真实 Df 2–2.5 后非单调优势消失，"
                               "或实验测量的 Ag2S 絮体 Df/沉降不落在模型窗口，或天然输运指标没有粒径—密度分选，则核心悖论不成立。"),
        "risks": "中：数值实现可行；实验絮体表征需要胶体/图像分析条件。",
        "connection": "直接扩展 Phase 15 的 Df 代理，回应 Phase 18 G2/G6。",
        "target_venue_type": "广谱地球科学/流体交叉期刊（Communications Earth & Environment、GRL、Geology、JGR 类型；仅为目标类型）",
        "effort": "中（模型 3–6 个月；实验 6–12 个月）",
        "scores": {"novelty": 4, "impact": 4, "feasibility": 4, "standalone": 4},
        "tier": "near_term_pilot",
        "first_next_step": "把 Phase 15 的沉降代理升级为 m ∝ r^Df 的自洽 mass-grid 模型，确认非单调窗口是否保留。",
    },
    {
        "idea_id": "I4",
        "short_name": "Ag 同位素胶体指纹",
        "working_title": "Silver isotope and trace-element fingerprints of colloidal silver sulfide ore genesis",
        "paper_type": "experimental isotope geochemistry + micro-analytical natural transects",
        "one_sentence_thesis": ("纳米 Ag2S 聚集 vs 溶解态直接沉淀可能在 Ag 同位素与微量元素微区分布上留下不同指纹；"
                                "这将为“胶体成矿”提供独立于结构的同位素判据。"),
        "core_hypothesis": ("受动力学/表面控制的纳米颗粒成核—聚集及后续附聚会造成可分辨的 Ag 同位素分馏和（或）Se/Sb/Te 等微量元素微区不均一，"
                            "其信号不同于直接溶解沉淀的 acanthite；分馏幅度随 T、配体（HS⁻/Cl⁻）、氧化还原和聚集速率系统变化。"),
        "why_novel_standalone": ("把新兴 Ag 同位素体系用于胶体成矿假说检验，是独立分析地球化学论文；可回答“矿床中多少 Ag 经胶体路径”，"
                                 "不依赖输运模型。"),
        "closest_dois": ["10.1029/2020gc009097", "10.1016/j.gca.2018.01.011", "10.1073/pnas.2402116121"],
        "distinction_from_closest": ("现有 Ag 同位素研究关注矿石/自然银的氧化还原/超基因/物源分馏，未针对 Ag2S 纳米颗粒聚集；"
                                     "Chai 2024 给出胶体结构但无同位素数据；PNAS 2024 用黄铁矿 S 同位素示踪 bonanza 形成，不是 Ag 同位素或 Ag2S 聚集。"),
        "novelty_screen_note": ("2026-12-16 OpenAlex 快速筛选（4 组检索、24 条记录）未发现 Ag2S 纳米颗粒聚集 Ag 同位素分馏直接研究；"
                                "另有未检索到的 Ag 同位素实验/理论工作风险。"),
        "planned_figures": ("图 1 合成 Ag2S 聚集路径 vs 直接沉淀路径的 Ag 同位素与微量元素对比；"
                            "图 2 DFT/动力学理论预测的温压—配体分馏趋势；"
                            "图 3 Poshan/El Hilo 单颗粒至 acanthite 微区 SIMS/LA-MC-ICP-MS 剖面；"
                            "图 4 混合/后期改造判别图（δ109Ag vs 聚集结构指标）。"),
        "methods_and_data": ("受控合成 Ag2S NPs（不同成核/聚集速率与 T=25–130 °C）、MC-ICP-MS 溶液法测 Ag 同位素；"
                             "SIMS/LA-MC-ICP-MS 天然样品微区剖面；微量元素（Se、Sb、Te、Cu 等）联测；与 TEM/HRTEM 结构对应。"),
        "minimal_publishable_unit": "实验标定 + 一个天然矿床微区剖面展示可分辨信号，即可独立成文。",
        "falsification_test": ("若聚集路径与直接沉淀路径的 Ag 同位素分馏小于分析不确定度，或天然样品信号被后期氧化还原/重结晶完全改造，"
                               "或无法建立结构—同位素对应，则胶体同位素指纹不可行。"),
        "risks": "高：Ag 同位素分析/标样与天然微区分析难度高；信号可能被后期改造掩盖。",
        "connection": "使用 Phase 12/18 中 Poshan/El Hilo 结构证据，并以 Phase 18 G1/G2 为验证配套。",
        "target_venue_type": "广谱地球化学/分析地球科学综合期刊（Geochemical Perspectives Letters、Geology、EPSL、Communications Earth & Environment 类型；仅为目标类型）",
        "effort": "高（实验+分析 18–24 个月）",
        "scores": {"novelty": 5, "impact": 5, "feasibility": 2, "standalone": 5},
        "tier": "high_risk_high_reward",
        "first_next_step": "先做实验室可行性预实验：比较快速聚集 vs 慢速沉淀 Ag2S 的 Ag 同位素是否超出外部精度可分辨。",
    },
    {
        "idea_id": "I5",
        "short_name": "沸腾气泡浮选",
        "working_title": "Boiling-bubble flotation of silver sulfide nanoparticles: an unrecognized concentration step in epithermal bonanzas",
        "paper_type": "high-P/T experimental visualization + natural texture test + bubble capture model",
        "one_sentence_thesis": ("沸腾卤水中的上升蒸汽泡可能通过气泡界面捕获/浮选 Ag2S 纳米颗粒并聚集成局部 bonanza；"
                                "这是一条区别于布朗聚集和被动沉降的“沸腾气泡浮选”富集路径。"),
        "core_hypothesis": ("在 El Hilo 型沸腾卤水条件（273–397 °C、13.9–18.7 wt% NaCl equiv；并考虑硅胶/盐度）下，"
                            "Ag2S/electrum 纳米颗粒可附着于气泡并在沸腾/泡沫带富集，产生与沸腾结构相关的局部高品位和粒径分选；"
                            "其贡献可用气泡碰撞—附着效率与颗粒通量定量检验。"),
        "why_novel_standalone": ("把矿物浮选工程物理跨界引入热液成矿；如果实验证实，将改写“沸腾只是造成过饱和/团聚”的单一解释；"
                                 "实验+天然结构+模型可独立成文，不依赖 AGGREGATE 模型链。"),
        "closest_dois": ["10.1038/s41598-023-41756-4", "10.1073/pnas.2100689118", "10.1130/g39492.1", "10.1021/la2016534"],
        "distinction_from_closest": ("El Hilo 2023 提出沸腾导致纳米材料形成与 orthokinetic 团聚，但未定量气泡捕获/浮选；"
                                     "El Hilo 2023 与 McLeish 2021 侧沸腾/地震泵送导致絮凝；"
                                     "Langmuir 2011 等为工程纳米颗粒浮选捕收剂，不是天然热液成矿体系。"),
        "novelty_screen_note": ("2026-12-16 OpenAlex 快速筛选（4 组检索、24 条记录）未发现“热液沸腾气泡浮选 Ag2S 成矿”直接同题研究；"
                                "高温高压可视实验可行性是主要风险。"),
        "planned_figures": ("图 1 高温高压可视池中沸腾/减压下 Ag2S 颗粒-气泡附着与富集观测；"
                            "图 2 气泡碰撞/附着效率、盐度/硅/表面电位调控实验相图；"
                            "图 3 气泡浮选模型与被动沉降/布朗团聚的富集因子对比；"
                            "图 4 El Hilo/Poshan 天然沸腾脉/角砾岩中纳米颗粒沿气泡孔壁/脉壁的微区分布。"),
        "methods_and_data": ("高温高压光学/蓝宝石窗可视池（130 °C 起步，逐步到 273–397 °C）或低温模拟体系；"
                             "原位成像/浊度/UV-vis/SAXS；Ag2S NPs 表面电荷与接触角/界面亲和性；"
                             "天然样品 TEM/CL/流体包裹体与气泡孔结构统计；Stokes/气泡碰撞模型。"),
        "minimal_publishable_unit": "一个可控沸腾实验证明气泡捕获/富集 + 天然结构对应 + 定量模型即可独立成文。",
        "falsification_test": ("若 Ag2S  NPs 在自然 pH/盐度/硅条件下亲水且表面电荷强烈排斥、测不到气泡附着，"
                               "或气泡捕获通量不足以产生观测局部品位，或天然样品无气泡界面/沸腾结构关联，则机制不成立。"),
        "risks": "高：高温高压可视实验设备与安全要求高；天然样品“气泡界面”识别可能受后期改造影响。",
        "connection": "基于 Phase 12/18 的 El Hilo 沸腾证据，回应 Phase 18 G7；可与 I4 同位素、I1 胶体时钟共享天然样品。",
        "target_venue_type": "广谱地球科学/综合期刊（Nature Communications、Science Advances、Geology、EPSL 类型；仅为目标类型）",
        "effort": "高（实验装置/安全 18–30 个月）",
        "scores": {"novelty": 5, "impact": 5, "feasibility": 2, "standalone": 5},
        "tier": "high_risk_high_reward",
        "first_next_step": "在 100–130 °C 低温模拟池做 Ag2S 颗粒与气泡附着/浮选的原理验证，再决定是否申请高温高压装置。",
    },
    {
        "idea_id": "I6",
        "short_name": "最小通道化下界",
        "working_title": "A minimum-channelization bound for fault-valve colloidal ore genesis",
        "paper_type": "dimensionless theory + systematic model sweep + field-testable inequalities",
        "one_sentence_thesis": ("用无量纲数和系统参数扫描证明：在自然 Ag2S 胶体参数范围内，区域 2-D Darcy 断层阀的时间尺度比胶体聚焦窗口慢 4–8 个数量级，"
                                "必须存在通道化快速路径或局域沉积触发；并给出可观测的最小快速流比例/加速下界。"),
        "core_hypothesis": ("无量纲不等式（聚集 Damköhler、沉降 Péclet、阀周期比、通道化加速比）可把“能否由断层阀聚焦胶体成矿”分成可行/不可行相区；"
                            "当前 Ag 基准的 Phase 17 时间比 2.128×10⁻⁸–5.785×10⁻⁵、朴素加速 1.729×10⁴–4.700×10⁷、目标 0.10 需快速流比例 0.22445–0.33395；"
                            "该下界在 C0、α、Df、H、路径长度系统扫描下是否稳健，是论文的核心新结果。"),
        "why_novel_standalone": ("现有胶体成矿文献多为概念模型或单案例，缺少对“区域尺度断层阀直接放大”的解析/系统否定性约束；"
                                 "把它写成一般性 no-go/minimum-channelization 定理+相图+野外判据，是独立理论论文。"),
        "closest_dois": ["10.1073/pnas.2100689118", "10.1038/s41467-025-57740-7", "10.1007/s00126-022-01142-y"],
        "distinction_from_closest": ("McLeish 2021 提出胶体输运/絮凝概念但未做 Darcy 时间尺度下界；"
                                     "Au2025 只给流体上升速率上界 <0.1 或 <0.01 m/s，未与断层阀颗粒聚焦耦合；"
                                     "2022 Mineralium Deposita 讨论断层快速脆性—流体—金属反馈但非胶体颗粒聚焦约束。"),
        "novelty_screen_note": ("2026-12-16 OpenAlex 快速筛选（3 组检索、18 条记录）未发现“fault-valve 胶体聚焦时间尺度下界”直接同题论文；"
                                "需要把单点结果推广到一般参数空间并给出严格假设边界。"),
        "planned_figures": ("图 1 无量纲相图（可行/边界/不可行）与解析标度律；"
                            "图 2 跨 C0、α、Df、H、T2D 的 Monte Carlo/系统扫描下界；"
                            "图 3 最小通道化比例/加速因子与可观测断层带参数的对应；"
                            "图 4 天然矿床数据落点与可证伪预测清单。"),
        "methods_and_data": ("无量纲化推导；复用/扩展 Phase 6/13/15/16/17 结果做系统扫描；"
                             "考虑 2-D Darcy 时间分布、开放窗口、非均一旅行时间与部分通道化两群体界；"
                             "敏感性/稳健性分析；不需要新湿实验。"),
        "minimal_publishable_unit": "解析标度 + 系统参数扫描 + 明确野外可测判据即可独立成文。",
        "falsification_test": ("若完整 2-D 颗粒输运（含再悬浮、破碎、有效大截留高度、真实裂隙流）在自然时间尺度下无需通道化即可给出 >0.10 下游回收率，"
                               "或参数扫描发现无普遍下界，则 no-go 论断被推翻或需缩窄适用域。"),
        "risks": "中：模型可立即做；风险是审稿人质疑目前只基于 1-D 栓塞流/简化沉降，需在文中明确边界并做更真实模型检验。",
        "connection": "直接汇总 Phase 6/13/15/16/17/18，是把项目负结果升级为一般性论文的最佳近端选项。",
        "target_venue_type": "广谱地球科学/地球物理综合期刊（Geology、GRL、Communications Earth & Environment、JGR Solid Earth 类型；仅为目标类型）",
        "effort": "低—中（计算 2–4 个月）",
        "scores": {"novelty": 4, "impact": 4, "feasibility": 5, "standalone": 4},
        "tier": "near_term_pilot",
        "first_next_step": "对 C0、α、Df、H、路径长度、阀周期做系统扫描并推导解析标度，检验下界是否跨参数稳健。",
    },
    {
        "idea_id": "I7",
        "short_name": "裂隙开度色谱分选",
        "working_title": "Aperture chromatography: size-exclusion sorting of colloidal Ag, Au and gangue in fracture networks",
        "paper_type": "fracture-scale transport theory + microfluidic analogue + natural transects",
        "one_sentence_thesis": ("变开度裂隙和裂隙交汇处对 Ag2S（~5–25 nm）、聚集体（~1 μm）与 electrum 团簇（~100 nm）产生尺寸排阻/流体动力学色谱分选，"
                                "可能造成 Ag/Au/脉石的空间分带与矿脉条带成分差异。"),
        "core_hypothesis": ("开度分布与颗粒聚集状态共同决定尺寸依赖的延迟/分选；预测脉内 Ag/Au 比、聚集体粒径与条带位置存在系统共变，"
                            "该分选可在微流控裂隙模型和天然脉剖面中检验，不能用源区流体化学单独解释。"),
        "why_novel_standalone": ("把环境/核废料胶体在裂隙中的尺寸排阻物理移植到热液成矿与 Au–Ag 分异，是独立交叉论文；"
                                 "有清晰物理基础但尚无矿床应用，且可用微流控+天然剖面独立验证。"),
        "closest_dois": ["10.1029/1998wr900059", "10.1029/2000wr900048", "10.13182/nt01-a3173"],
        "distinction_from_closest": ("1999/2000 WRR 与 2001 核技术文献建立单裂隙多分散胶体/尺寸排阻/流体动力学色谱模型，但对象是环境/放射性胶体，"
                                     "未涉及热液矿石矿物聚集、Ag/Au 分异或 bonanza 脉；OpenAlex 18 条记录中未见矿床应用。"),
        "novelty_screen_note": "2026-12-16 OpenAlex 快速筛选（3 组检索、18 条记录）未发现“裂隙尺寸排阻分选热液贵金属”直接同题研究。",
        "planned_figures": ("图 1 尺寸排阻/色谱分选的标度分析（粒径、开度、流速、Peclet）；"
                            "图 2 含聚集/沉降的裂隙网络输运模拟预测 Ag/Au/粒径空间分带；"
                            "图 3 微流控变开度裂隙中荧光/明场颗粒分选实验；"
                            "图 4 天然脉横剖面 SEM/EDS/CL/品位与 Au/Ag 比、聚集体粒径对比。"),
        "methods_and_data": ("变开度单裂隙/裂隙网络 2-D 输运模型（加入聚集/沉降/尺寸排阻）；"
                             "微流控裂隙芯片 + 粒径分选实验；天然矿脉横剖面微区分析与图像统计。"),
        "minimal_publishable_unit": "量纲/模型预测 + 微流控验证 + 一个天然剖面即可独立成文；若尺寸效应太弱可在早期终止。",
        "falsification_test": ("若在 realistic 开度/流速下 5–100 nm 颗粒的尺寸排阻长度尺度远大于成矿距离（效应可忽略），"
                               "或微流控/天然剖面看不到与预测相符的粒径—Ag/Au 分带，则机制不成立。"),
        "risks": "中：理论/计算可先做标度筛查；微流控和天然样品需合作/样品。",
        "connection": "扩展 Phase 13/15 固定 1-D 输运为裂隙开度尺度，回应 Phase 18 G4/G6/G8；可与 I2 共用裂隙模型。",
        "target_venue_type": "广谱地球科学/水文地质综合期刊（Water Resources Research、GRL、Geology、Communications Earth & Environment 类型；仅为目标类型）",
        "effort": "中（建模 3–6 个月；微流控/分析 6–12 个月）",
        "scores": {"novelty": 4, "impact": 4, "feasibility": 4, "standalone": 4},
        "tier": "near_term_pilot",
        "first_next_step": "先做尺度分析：计算尺寸排阻/色谱效应在 5–100 nm、裂隙开度与自然流速下是否可达显著分选。",
    },
    {
        "idea_id": "I8",
        "short_name": "硅装甲银硫胶体",
        "working_title": "Silica-armored silver sulfide colloids: a high-salinity stabilization mechanism for hydrothermal silver transport",
        "paper_type": "hydrothermal experimental geochemistry + colloid characterization",
        "one_sentence_thesis": ("胶体硅（0–1.5 wt%）可能在 130–300 °C 高盐热液中稳定 Ag2S 纳米颗粒（“硅装甲”），"
                                "决定胶体银能否在自然盐度下长距离迁移并改变聚焦窗口。"),
        "core_hypothesis": ("胶体硅通过空间位阻/表面电荷/硅壳包覆提高 Ag2S 的有效 CCC 或降低 α，从而在 0.92–3.94 mol/kg 自然盐度下抑制早期失稳；"
                            "存在硅浓度阈值和温度窗口；若不存在，则 Ag2S 在自然盐度下将快速聚集。"),
        "why_novel_standalone": ("直接填补 Phase 18 最大实验缺口 G1/G3；是独立实验地球化学论文，可为整个胶体银迁移模型提供关键标定参数和机理解释。"),
        "closest_dois": ["10.1016/j.oregeorev.2019.103142", "10.2475/09.2019.01", "10.1038/s41467-024-54726-9"],
        "distinction_from_closest": ("Liu 2019 研究 Na2S 中胶体金 + 0.5–1.5 wt% 胶体硅稳定至 300 °C（Au 类比），非 Ag2S；"
                                     "Barton 2019 为 DLVO 综述/模型上限；Chai 2024 为天然 Ag2S 结构观测，无高温高盐稳定性实验；未检索到 Ag2S 硅稳定化直接实验。"),
        "novelty_screen_note": "2026-12-16 OpenAlex 快速筛选（3 组检索、18 条记录）未发现 Ag2S 高盐高温胶体硅稳定化直接实验研究。",
        "planned_figures": ("图 1 不同 T（130/300 °C）、盐度、硅浓度下 Ag2S 的 ζ 电位/CCC/α 相图；"
                            "图 2 时间分辨粒径/聚集体形貌与硅—Ag2S 相互作用（TEM/EDS/SAXS）；"
                            "图 3 “硅装甲”稳定化因子与自然盐度/流体包裹体硅浓度对照；"
                            "图 4 将实测 α 代入 Phase 14/17 输运后的聚焦窗口变化。"),
        "methods_and_data": ("高温高压间歇反应器 + 原位/淬火粒径分析（DLS/SAXS/TEM）、ζ 电位、UV-vis/浊度；"
                             "T=130 与 300 °C，离子强度 0.01–4 mol/kg（覆盖 0.2 M、0.9196、2.762–3.936 mol/kg），硅 0–1.5 wt%；"
                             "必要的对照：无硅、硅单独、AuNP 类比。"),
        "minimal_publishable_unit": "一套系统的高温高盐 Ag2S + 硅稳定性实验 + 机制解释 + 模型含义即可独立成文。",
        "falsification_test": ("若在自然盐度/温度与 0–1.5 wt% 硅范围内测不到对 Ag2S 的稳定化（或反而加速聚集），"
                               "或有效 CCC 移动低于实验不确定度，则硅装甲机制被否定；若只在非自然高硅下有效，也需降级。"),
        "risks": "中—高：高温高压胶体实验的密封、原位表征与 Ag2S 合成一致性；但科学问题非常聚焦。",
        "connection": "直接执行 Phase 18 P1/P3 的物理实验部分，为 Phase 14/17 提供标定数据。",
        "target_venue_type": "广谱地球化学/实验地球科学期刊（Geochemical Perspectives Letters、Geochimica et Cosmochimica Acta、Communications Earth & Environment、Economic Geology 类型；仅为目标类型）",
        "effort": "中—高（实验 12–24 个月）",
        "scores": {"novelty": 4, "impact": 4, "feasibility": 2, "standalone": 4},
        "tier": "high_risk_high_reward",
        "first_next_step": "先在 130 °C、0.92 mol/kg 做 Ag2S ± 0.5–1.5 wt% 胶体硅的短时稳定性预实验，确认是否值得扩展温盐矩阵。",
    },
]

# Resolve closest works metadata and compute transparent internal score
for p in P:
    p["closest_prior_work"] = resolve_dois(p["closest_dois"])
    p["closest_prior_work_text"] = " ; ".join(
        f"{w['year']} {w['title']} ({w['doi']})" for w in p["closest_prior_work"])
    s = p["scores"]
    p["internal_heuristic_score_mean"] = round(sum(s.values()) / len(s), 2)
    p["standalone_paper_candidate"] = True
    assert p["minimal_publishable_unit"] and p["falsification_test"] and p["first_next_step"]

# CSV fields (flatten)
csv_rows = []
for p in P:
    s = p["scores"]
    csv_rows.append({
        "idea_id": p["idea_id"],
        "short_name": p["short_name"],
        "working_title": p["working_title"],
        "paper_type": p["paper_type"],
        "tier": p["tier"],
        "standalone_paper_candidate": "yes",
        "one_sentence_thesis": p["one_sentence_thesis"],
        "core_hypothesis": p["core_hypothesis"],
        "why_novel_standalone": p["why_novel_standalone"],
        "closest_prior_work": p["closest_prior_work_text"],
        "distinction_from_closest": p["distinction_from_closest"],
        "novelty_screen_note": p["novelty_screen_note"],
        "planned_figures": p["planned_figures"],
        "methods_and_data": p["methods_and_data"],
        "minimal_publishable_unit": p["minimal_publishable_unit"],
        "falsification_test": p["falsification_test"],
        "risks": p["risks"],
        "connection_to_project": p["connection"],
        "target_venue_type": p["target_venue_type"],
        "effort": p["effort"],
        "score_novelty": s["novelty"],
        "score_impact": s["impact"],
        "score_feasibility": s["feasibility"],
        "score_standalone": s["standalone"],
        "score_mean_internal_heuristic": p["internal_heuristic_score_mean"],
        "first_next_step": p["first_next_step"],
    })
with (RES / "phase19_opportunity_portfolio.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
    w.writeheader()
    w.writerows(csv_rows)

# Screening summary stats
queries_per_idea = {}
for r in screen:
    queries_per_idea.setdefault(r["idea_id"], set()).add(r["query"])
summary = {
    "n_ideas": len(P),
    "idea_ids": [p["idea_id"] for p in P],
    "n_openalex_records": len(screen),
    "n_queries": sum(len(v) for v in queries_per_idea.values()),
    "queries_per_idea": {k: len(v) for k, v in sorted(queries_per_idea.items())},
    "screen_scope_note": ("Rapid OpenAlex metadata/abstract screen on 2026-12-16; not a systematic review; "
                          "no guarantee that ideas are unstudied or publishable at any particular venue."),
    "internal_score_note": ("1-5 heuristic scores are project-internal prioritization only, not peer-review "
                            "or journal-level judgments."),
    "tiers": {t: [p["idea_id"] for p in P if p["tier"] == t] for t in sorted(set(p["tier"] for p in P))},
    "backlog_candidates_not_yet_screened": [
        "B1: Stochastic rare-event grade tails from multiplicative colloidal fault-valve pulses",
        "B2: Nanoparticle aggregation textures as paleo-salinity/pH recorder",
        "B3: Colloidal Au-Ag decoupling and spatial fractionation within bonanza veins",
        "B4: Machine-learning inversion of vein textures to deposition parameters",
    ],
    "next_step": ("Each future automation run should screen a new candidate or advance one existing candidate by one "
                  "falsifiable pilot step; pause/replace ideas that fail screening or identifiability tests."),
    "portfolio": P,
}
(RES / "phase19_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"wrote {len(P)} ideas; screen records={len(screen)}; queries={summary['n_queries']}")
for p in P:
    print(p["idea_id"], p["short_name"], p["tier"], p["internal_heuristic_score_mean"])
