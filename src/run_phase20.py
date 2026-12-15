"""Phase 20: isotope-geochemistry + sedimentology + ore-deposit research
opportunity portfolio tailored to the user's stated specialty.

Reads the saved Crossref screen (literature/phase20_crossref_screen.json) and
saved closest-work metadata (literature/phase20_closest_works.json). No new
measurements or systematic review; screening is metadata-level only.
"""
from __future__ import annotations

import csv
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "results"
LIT = ROOT / "literature"
RES.mkdir(exist_ok=True)

screen = json.loads((LIT / "phase20_crossref_screen.json").read_text(encoding="utf-8"))
closest = json.loads((LIT / "phase20_closest_works.json").read_text(encoding="utf-8"))
closest22_path = LIT / "phase22_closest_works.json"
if closest22_path.exists():
    for k, v in json.loads(closest22_path.read_text(encoding="utf-8")).items():
        closest.setdefault(k, v)
phase19 = json.loads((LIT / "phase19_openalex_screen.json").read_text(encoding="utf-8"))
saved_sources = []
for fn in ["fulltext_evidence_excerpts.json", "web_evidence_excerpts.json"]:
    saved_sources.extend(json.loads((LIT / fn).read_text(encoding="utf-8")))

doi_meta = {}
for r in screen:
    if r.get("doi"):
        doi_meta.setdefault(r["doi"].lower(), {
            "doi": r["doi"], "title": r["title"], "year": r["year"], "venue": r["venue"],
            "meta_source": "phase20_crossref_screen",
        })
for r in phase19:
    if r.get("doi"):
        doi_meta.setdefault(r["doi"].lower(), {
            "doi": r["doi"], "title": r["title"], "year": r["year"], "venue": r["venue"],
            "meta_source": "phase19_openalex_screen",
        })
for k, m in closest.items():
    doi_meta[k] = {
        "doi": m.get("doi", k), "title": m["title"], "year": m["year"], "venue": m.get("venue", ""),
        "meta_source": "phase20_closest_works_crossref",
    }
for s in saved_sources:
    if s.get("doi"):
        doi_meta.setdefault(s["doi"].lower(), {
            "doi": s["doi"], "title": s["title"], "year": s["year"], "venue": s.get("source_type", ""),
            "meta_source": "saved_verified_excerpts",
        })


def resolve_dois(dois):
    out = []
    for d in dois:
        key = d.lower()
        if key not in doi_meta:
            raise KeyError(f"DOI not in saved Phase20 metadata: {d}")
        out.append(doi_meta[key])
    return out


P = [
    {
        "idea_id": "T1",
        "short_name": "沉积容矿胶体硫化物沉降",
        "working_title": "Colloidal sulfide fallout in sediment-hosted base-metal systems: texture, isotope and process-model test",
        "paper_type": "process model + sedimentology/mineralogy/in-situ isotope case study",
        "one_sentence_thesis": ("在 SEDEX、MVT、Kupferschiefer 型等沉积容矿贱金属（含 Ag）体系中，纳米硫化物絮体在卤水/氧化还原锋面聚集并沉降，"
                                "可能同时解释纹层/浸染状矿石结构、金属分带和硫—金属同位素特征；这可作为独立于“纯溶解沉淀/后期交代”的新成因路径。"),
        "core_hypothesis": ("Ag2S、ZnS、PbS、Cu 硫化物纳米颗粒在卤水混合、氧化还原锋面或有机质界面聚集形成絮体；"
                            "其沉降与成岩改造产生纹层状/斑杂状矿石，并在原位 S（以及 Zn/Pb/Ag）同位素和微量元素上留下不同于经典晶体生长的微区信号。"),
        "why_novel_standalone": ("沉积容矿矿床文献多聚焦溶解态金属—硫混合与交代重结晶（如 Maoping MVT 流体混合、SEDEX 沉积扇模型），"
                                 "尚无把“胶体聚集—沉降—成岩”写成定量沉积相/同位素判别框架的独立论文；可只选一个矿床/矿区完成。"),
        "closest_dois": ["10.1016/j.oregeorev.2014.10.001", "10.1016/j.oregeorev.2015.09.018", "10.1016/j.oregeorev.2024.106110"],
        "distinction_from_closest": ("Sedimentary fans 2015 提出 SEDEX 沉积扇动力学但未涉及纳米颗粒聚集；"
                                     "Nahand-Ivand 2016 为层状铜矿硫化物矿物化学；Maoping 2024 强调流体混合，未检验胶体絮体路径。"
                                     "Crossref 快速筛选（4 组检索、24 条）未见直接同题论文。"),
        "planned_figures": ("图 1 沉积相/结构演化模式：纳米颗粒→絮体→纹层/浸染矿石；"
                            "图 2 纹层/结核/基质的高分辨 TEM/FIB-SEM/EDS 与 LA-ICP-MS 元素剖面；"
                            "图 3 氧化还原锋面两侧原位 S（及可获得的 Zn/Pb/Ag）同位素剖面；"
                            "图 4 聚集—沉降反应输运模型与矿床尺度分带/品位对比。"),
        "methods_and_data": ("钻孔/露头沉积相与成岩序列编录；薄片/阴极发光；FIB-SEM/TEM；LA-ICP-MS 元素填图；"
                             "SIMS 原位 S 同位素；可选 Zn/Pb/Ag 同位素；有机质/碳酸盐岩围岩分析；"
                             "一维/二维聚集—沉降—埋藏成岩模型。需要获取一个 SEDEX/MVT/Kupferschiefer 型矿区的岩芯/样品。"),
        "minimal_publishable_unit": "一个典型沉积容矿矿床/矿区的结构—同位素证据 + 一个可检验的胶体沉降模型即可成文。",
        "falsification_test": ("若矿石硫化物完全为粗晶自形/交代结构，未见纳米颗粒/絮体残余，且原位同位素与微量元素可由纯溶解沉淀+后期重结晶解释，"
                               "则胶体沉降不是必要条件，假说失败。"),
        "risks": "中：天然样品获取和原生结构保存性是主风险；后期重结晶可能抹除絮体证据。",
        "connection": "把 AGGREGATE 的胶体聚集/沉降思想扩展到沉积容矿体系；与 Phase 12/18 的 Ag2S 结构证据和 G1 缺口头对接口。",
        "target_venue_type": "矿床学/地球科学综合期刊（Geology、Economic Geology、Communications Earth & Environment、Ore Geology Reviews 类型；仅为目标类型）",
        "effort": "中—高（样品+分析 12–24 个月）",
        "fit_to_profile": 5,
        "scores": {"novelty": 4, "impact": 5, "feasibility": 3, "standalone": 5},
        "tier": "near_term_pilot",
        "first_next_step": "选取一个有公开岩芯/薄片的 SEDEX 或 MVT 矿床，先做 FIB-SEM/TEM 筛查纳米颗粒/絮体残余；若完全不见则换矿床或调整问题。",
    },
    {
        "idea_id": "T2",
        "short_name": "非经典硫化物生长同位素分馏",
        "working_title": "Nonclassical sulfide growth and in-situ isotope fractionation: testing nanoparticle-attachment versus classical crystal growth",
        "paper_type": "experimental isotope geochemistry + in-situ micro-analysis of natural sulfides",
        "one_sentence_thesis": ("硫化物通过纳米颗粒附聚/定向附着（framboid、胶状黄铁矿、Ag2S 絮体）生长时，是否产生不同于经典离子—晶体生长的 S/Fe/Ag 同位素分馏？"
                                "这可以把“非经典生长”变成可独立识别的同位素工具。"),
        "core_hypothesis": ("颗粒附着/定向附着路径在聚集体界面产生动力学或非平衡同位素效应，形成与生长路径相关的核—边部同位素梯度；"
                            "在实验和天然 framboid→自形黄铁矿/Ag2S 絮体→晶体剖面中可测，且不能用已知平衡分馏或经典晶体生长动力学解释。"),
        "why_novel_standalone": ("非经典结晶在矿物学/沉积学中已是热点，但硫化物同位素分馏是否记录该路径尚缺系统实验；"
                                 "可独立作为方法/机理论文，连接同位素地球化学、矿物学与沉积成岩/矿床学。"),
        "closest_dois": ["10.1073/pnas.2402116121", "10.1126/science.aaa6760", "10.1021/bk-2021-1383.ch007", "10.2138/am-2015-5003"],
        "distinction_from_closest": ("PNAS 2024 用黄铁矿 S 同位素大波动示踪 bonanza 金成矿，但不是“颗粒附着 vs 经典生长”机制实验；"
                                     "Science 2015 与 ACS 2021 综述非经典结晶及同位素示踪（主要在碳酸盐/无定形前驱体），未系统测试硫化物聚合路径；"
                                     "Am Mineral 2015 计算平衡 S 同位素分馏，未涉及非平衡聚集。Crossref 4 组检索未见直接同题研究。"),
        "planned_figures": ("图 1 合成实验：经典离子生长 vs 纳米颗粒附着/定向附着黄铁矿与 Ag2S 的 TEM 结构；"
                            "图 2 两种路径的 bulk S（及 Fe/Ag）同位素对比与时间序列；"
                            "图 3 天然 framboid 核—边部 NanoSIMS/SIMS 同位素剖面与结构对应；"
                            "图 4 同位素—结构判别图与动力学模型。"),
        "methods_and_data": ("低温/水热合成黄铁矿与 Ag2S（可控过饱和度、硫源、pH、剪切）；TEM/HRTEM/EBSD；"
                             "EA-IRMS/MC-ICP-MS 及 SIMS/NanoSIMS 原位同位素；天然沉积成岩 framboid 与热液 Ag2S 样品剖面。"),
        "minimal_publishable_unit": "实验标定 + 天然剖面验证即可独立成文；若只做实验也可作为机理论文（但需明确地质意义）。",
        "falsification_test": ("若两条生长路径的同位素差异低于分析精度，或可完全由已知平衡/经典动力学分馏解释，"
                               "或天然剖面无法保存原生信号，则“同位素识别非经典生长”不成立。"),
        "risks": "高：S/Fe/Ag 同位素分析精度、合成路径控制和天然样品后期改造。",
        "connection": "与 Phase 19 I4 互补：I4 偏 Ag2S 矿床指纹，T2 偏沉积/成岩硫化物非经典生长机制。",
        "target_venue_type": "地球化学/矿物学/地球科学综合期刊（Geochimica et Cosmochimica Acta、EPSL、Geology、Geochemical Perspectives Letters 类型；仅为目标类型）",
        "effort": "中—高（实验+分析 18–24 个月）",
        "fit_to_profile": 5,
        "scores": {"novelty": 5, "impact": 5, "feasibility": 3, "standalone": 5},
        "tier": "high_risk_high_reward",
        "first_next_step": "先合成经典 vs 颗粒附着黄铁矿/Ag2S，检验 bulk 与微区 S 同位素差异是否超出分析精度。",
    },
    {
        "idea_id": "T3",
        "short_name": "颗粒附着碳酸盐团簇同位素",
        "working_title": "Clumped-isotope and trace-element biases of particle-attachment carbonate growth in sedimentary archives",
        "paper_type": "experimental carbonate geochemistry + natural archive test",
        "one_sentence_thesis": ("通过无定形碳酸钙/颗粒附着形成的方解石，可能继承不同于经典离子生长的 Δ47/Δ48、δ18O/δ13C 与微量元素特征，"
                                "既可能偏差古温度/古环境重建，也可作为“非经典生长”的新诊断标志。"),
        "core_hypothesis": ("颗粒附着/无定形前驱体路径在已知温度下产生特征性团簇同位素不平衡和微量元素分带，与经典过饱和生长不同；"
                            "在洞穴石笋、钙华、微生物岩、海相泥晶/胶结物中可识别，并与结构/生长速率相关。"),
        "why_novel_standalone": ("沉积学/碳酸盐年代学已有颗粒附着与 Δ47 研究，但把二者系统连成“生长路径诊断+古温度偏差评估”的独立论文尚缺；"
                                 "完全落在同位素地球化学+沉积学+矿物学交汇处，样品和实验可实现。"),
        "closest_dois": ["10.1126/science.aaa6760", "10.1016/j.quascirev.2022.107833", "10.1029/2021gc010200", "10.1016/j.gca.2018.07.038"],
        "distinction_from_closest": ("Science 2015 建立颗粒附着结晶框架但未测团簇同位素；QSR 2022 讨论石笋结晶路径与气候指标捕获但非 Δ47 路径偏差；"
                                     "G3 2022 是动力学团簇同位素模型（CaCO3-DIC-H2O），未针对颗粒附着；GCA 2019 是棘皮动物“vital effects”。"
                                     "Crossref 4 组检索未见直接同题研究。"),
        "planned_figures": ("图 1 已知温压/饱和度下经典生长 vs ACC→颗粒附着方解石的 Δ47、δ18O/δ13C 与微量元素对比；"
                            "图 2 石笋/钙华/微生物岩/泥晶剖面结构—同位素—微量元素共变；"
                            "图 3 Δ47 偏差与生长路径/前驱体比例模型；"
                            "图 4 对古温度/古环境重建的偏差校正图版与判别阈值。"),
        "methods_and_data": ("受控合成（ACC→方解石，经典过饱和生长，不同温度/pH/Mg/Ca/有机质）；"
                             "团簇同位素质谱（Δ47/Δ48）、IRMS δ18O/δ13C、LA-ICP-MS、SEM/EBSD；"
                             "天然石笋、钙华、微生物岩与海相泥晶/胶结物剖面。"),
        "minimal_publishable_unit": "合成实验证明路径效应 + 一个天然沉积档案应用/校正案例。",
        "falsification_test": ("若两条路径在已知温度下给出相同 Δ47/微量元素关系（差异低于分析精度），或天然样品路径信号被成岩作用完全掩盖，"
                               "则颗粒附着不是可识别偏差来源。"),
        "risks": "中：需要团簇同位素质谱机时；天然样品成岩改造需筛选。",
        "connection": "把“物以类聚”的颗粒聚集思想从金属矿石扩展到碳酸盐沉积；与用户沉积学+同位素方向高度匹配。",
        "target_venue_type": "沉积学/地球化学/综合地球科学期刊（Geology、Sedimentology、EPSL、Geochemical Perspectives Letters、Communications Earth & Environment 类型；仅为目标类型）",
        "effort": "中（实验+天然分析 12–18 个月）",
        "fit_to_profile": 5,
        "scores": {"novelty": 4, "impact": 5, "feasibility": 4, "standalone": 5},
        "tier": "near_term_pilot",
        "first_next_step": "在 25–50 °C 合成经典方解石与 ACC→颗粒附着方解石，先比较 Δ47 与微量元素差异。",
    },
    {
        "idea_id": "T4",
        "short_name": "Ag2S 成岩 Ag 同位素",
        "working_title": "Silver isotope systematics of silver sulfide nanoparticle diagenesis in organic-rich sediments",
        "paper_type": "laboratory diagenesis experiment + natural sediment transect",
        "one_sentence_thesis": ("水体/孔隙水中形成的 Ag2S 纳米颗粒在有机质、硫化和埋藏成岩过程中如何聚集、转化并分馏 Ag 同位素？"
                                "这可能为沉积物中“胶体 Ag”保存和沉积容矿 Ag 富集提供新的同位素判据。"),
        "core_hypothesis": ("Ag2S 纳米颗粒的硫化—聚集—有机质络合—成岩重结晶路径产生可测且与结构相关的 Ag 同位素分馏；"
                            "原生絮体、成岩石英/碳酸盐包裹体及后期脉状 acanthite 具有不同 δ109Ag/结构组合。"),
        "why_novel_standalone": ("Ag 同位素已在 Ore Minerals 综述和自然银氧化还原研究中出现，但尚无“Ag2S 纳米颗粒成岩转化”的实验标定与沉积剖面；"
                                 "实验+沉积岩芯+矿床对比可独立成文，跨越同位素地球化学、沉积学、矿床学。"),
        "closest_dois": ["10.1029/2020gc009097", "10.1016/j.gca.2018.01.011", "10.1016/j.scitotenv.2020.139989", "10.1021/es504395m"],
        "distinction_from_closest": ("2020 G3 综述矿石 Ag 同位素（未涉及 Ag2S 纳米颗粒聚集/成岩）；GCA 2018 是自然银氧化还原分馏；"
                                     "Sci Total Environ 2020 与 ES&T 2015 研究工程 AgNP 硫化/水—沉积物转化（环境科学），未测 Ag 同位素或联系矿床。"
                                     "Crossref 快速筛选未发现直接同题论文。"),
        "planned_figures": ("图 1 合成 Ag2S 纳米颗粒在不同硫化物/有机质/成岩条件下形态、物相与 Ag 同位素演化；"
                            "图 2 富有机质沉积岩芯（黑页岩/磷酸盐岩/碳酸盐岩）Ag 相态、TEM 与 δ109Ag 剖面；"
                            "图 3 成岩/埋藏同位素箱式模型；"
                            "图 4 与热液 acanthite/自然银 δ109Ag 对比及“胶体 vs 溶解”判别图。"),
        "methods_and_data": ("Ag2S 纳米颗粒硫化/聚集/成岩模拟实验；XRD/TEM/XAS；MC-ICP-MS Ag 同位素；"
                             "天然富有机质沉积岩芯序列提取与微区分析；与已知矿床 Ag 同位素数据对比。"),
        "minimal_publishable_unit": "实验标定 + 一个沉积地球化学剖面（或矿床对比）即可成文。",
        "falsification_test": ("若成岩过程 Ag 同位素变化低于分析精度，或信号被碎屑/后期热液 Ag 完全主导，"
                               "或 δ109Ag 与结构/地球化学指标无系统关系，则该方法不成立。"),
        "risks": "高：沉积物 Ag 含量低、分析前处理复杂、后期叠加强。",
        "connection": "直接结合 Phase 19 I4 的 Ag 同位素思路与沉积学/成岩场景。",
        "target_venue_type": "地球化学/矿床/沉积地球科学期刊（GCA、Chemical Geology、EPSL、Geology、Economic Geology 类型；仅为目标类型）",
        "effort": "高（实验+分析 18–30 个月）",
        "fit_to_profile": 5,
        "scores": {"novelty": 4, "impact": 4, "feasibility": 2, "standalone": 5},
        "tier": "high_risk_high_reward",
        "first_next_step": "先做实验：Ag2S 纳米颗粒在硫化物/有机质存在下聚集—转化前后 δ109Ag 是否可分。",
    },
    {
        "idea_id": "T5",
        "short_name": "REE 黏土岩纳米聚集同位素",
        "working_title": "Isotope and trace-element fingerprints of rare-earth nanoparticle aggregation in claystone-hosted REE deposits",
        "paper_type": "mineralogy/geochemistry + isotope/trace-element fingerprint + depositional model",
        "one_sentence_thesis": ("黏土岩型稀土矿床中已发现 REE 纳米颗粒聚集导致富集（2026 Am Mineral）；"
                                "用同位素/微量元素—黏土矿物—纳米结构联合指纹，可把“胶体聚集成因”与吸附/风化壳成因区分开，形成独立的矿床-沉积学论文。"),
        "core_hypothesis": ("REE 纳米颗粒聚集形成的黏土岩型 REE 富集具有特定的微量元素组合（如 Y/Ho、Ce 异常、重稀土配分）、"
                            "Nd/Sr 同位素与纳米—黏土矿物共生关系，可与单纯离子吸附/风化淋滤区分；并预测富集层位在沉积—成岩序列中的规律位置。"),
        "why_novel_standalone": ("2026 Am Mineral 论文报道了 REE 纳米颗粒聚集现象，但尚未建立同位素/微量元素判据与沉积成矿模型；"
                                 "可独立作为黏土岩型 REE 的成因与找矿指标论文，契合矿物学+矿床学+沉积学+同位素。"),
        "closest_dois": ["10.2138/am-2025-10140", "10.1126/sciadv.adh8183", "10.1016/j.oregeorev.2026.107580", "10.1180/clm.2026.10030"],
        "distinction_from_closest": ("Am Mineral 2026 报告晚二叠世黏土岩 REE 纳米颗粒聚集，但未用同位素/微量元素系统检验成因；"
                                     "Sci Adv 2023 为火山口湖相伊利石黏土岩热液 Li 富集；Ore Geol Rev 2026 为离子吸附型 REE 分散机制；Clay Minerals 2026 综述层状硅酸盐中 REE。"
                                     "快速筛选未发现直接同题“同位素指纹+REE 纳米聚集”研究。"),
        "planned_figures": ("图 1 黏土岩型 REE 矿床剖面沉积相—黏土矿物—REE 品位/纳米颗粒分布；"
                            "图 2 TEM/FIB-SEM/EDS 与 LA-ICP-MS 元素填图；"
                            "图 3 Nd/Sr（或可获得的 Li/Mg）同位素与微量元素判别图；"
                            "图 4 纳米颗粒聚集—黏土吸附—成岩富集模型与找矿指标。"),
        "methods_and_data": ("典型黏土岩型 REE 矿床钻孔/剖面样品；XRD/黏土矿物分析；TEM/FIB-SEM/EDS；"
                             "LA-ICP-MS 微量元素填图；Nd/Sr 同位素（必要时）与 Ce 异常/Y-Ho 等指标；沉积相与成岩序列分析。"),
        "minimal_publishable_unit": "一个典型矿床的矿物学—同位素/微量元素数据 + 成因判别模型。",
        "falsification_test": ("若 REE 分布与纳米颗粒聚集无空间关联，或同位素/微量元素完全可由继承源岩/吸附—风化解释，"
                               "或纳米颗粒仅为后期成岩假象，则胶体聚集判据不成立。"),
        "risks": "中：样品代表性、稀土纳米颗粒保存与同位素分析难度。",
        "connection": "把粒子聚集（“物以类聚”）扩展到关键金属沉积矿床；与 Phase 19 REE 线索衔接。",
        "target_venue_type": "矿床学/地球化学/沉积学综合期刊（Economic Geology、Mineralium Deposita、Chemical Geology、Communications Earth & Environment 类型；仅为目标类型）",
        "effort": "中（样品+分析 12–18 个月）",
        "fit_to_profile": 5,
        "scores": {"novelty": 4, "impact": 4, "feasibility": 4, "standalone": 4},
        "tier": "near_term_pilot",
        "first_next_step": "获取典型黏土岩型 REE 矿床样品，先确认纳米颗粒聚集与 REE 品位的空间对应，再做同位素/微量元素判别。",
    },
    {
        "idea_id": "T6",
        "short_name": "热泉/湖泊沉积胶体脉冲档案",
        "working_title": "Lacustrine and geothermal sinter archives of colloidal metal pulses: sedimentology, isotopes and process test",
        "paper_type": "sedimentology/stratigraphy + isotope geochemistry + active-analogue comparison",
        "one_sentence_thesis": ("热泉硅华和热液湖沉积序列可能保存胶体金属脉冲的纹层/富集层；"
                                "高分辨沉积学+同位素地球化学可以把这些层位变成记录热液—火山脉冲的“胶体金属档案”。"),
        "core_hypothesis": ("硅华/热液湖沉积中的金属富集层由纳米颗粒絮体沉降形成，而非单纯溶解沉淀或碎屑输入；"
                            "它们与热液/火山脉冲、气候或水位变化耦合，并具有可识别的矿物—粒径—同位素特征。"),
        "why_novel_standalone": ("硅华地球化学和现代热泉沉积已有金属分配研究，但尚无用高分辨沉积学+同位素识别“胶体金属脉冲层”的独立论文；"
                                 "样品可来自现代/第四纪热泉湖或硅华剖面，符合沉积学+同位素+矿床勘查。"),
        "closest_dois": ["10.1016/j.apgeochem.2017.03.008", "10.1016/j.chemgeo.2005.07.014", "10.1038/s41598-019-46320-7", "10.1016/s0375-6505(01)00004-9"],
        "distinction_from_closest": ("Siliceous sinter 2017 研究金属/准金属在硅华中的分配；Champagne 2005 为浅海热液喷口沉积物地球化学；"
                                     "Sci Rep 2019 是地震闪蒸形成硅纳米颗粒；Geothermics 2001 研究硅华微生物与痕量金属。"
                                     "均未提出“胶体金属脉冲层”高分辨档案与同位素识别框架。"),
        "planned_figures": ("图 1 热液湖/硅华剖面沉积相与高分辨纹层对比；"
                            "图 2 LA-ICP-MS/TEM/XRD 金属—硅—黏土矿物层位分布；"
                            "图 3 C/N/S/O（及可选 Hg/Ag）同位素与元素剖面；"
                            "图 4 现代热泉/湖泊颗粒捕获与沉积过程对比、脉冲成因模型。"),
        "methods_and_data": ("热液湖/硅华岩芯或露头剖面高分辨编录；薄片/CL/SEM/TEM/XRD；LA-ICP-MS 元素扫面；"
                             "C/N/O/S 同位素与有机质/碳酸盐分析；放射性年代（210Pb/14C/U-Th，视时间尺度）；现代热液系统水体悬浮颗粒对照。"),
        "minimal_publishable_unit": "一个热液湖或硅华剖面 + 高分辨沉积/地球化学证据 + 现代过程或模型解释。",
        "falsification_test": ("若金属层位与碎屑输入或溶解沉淀完全对应，没有纳米颗粒/絮体或同位素证据支持胶体脉冲，"
                               "或层位不能与热液/火山活动关联，则档案解释不成立。"),
        "risks": "中：需要获取合适岩芯/露头与现代类比；后期蚀变可能破坏信号。",
        "connection": "把颗粒沉降/聚集动力学（Phase 13/15）用到地表沉积记录；结合用户沉积学与同位素方向。",
        "target_venue_type": "沉积学/地球化学/综合期刊（Geology、Sedimentology、Chemical Geology、Communications Earth & Environment 类型；仅为目标类型）",
        "effort": "中—高（野外/岩芯+分析 12–24 个月）",
        "fit_to_profile": 5,
        "scores": {"novelty": 4, "impact": 4, "feasibility": 3, "standalone": 4},
        "tier": "near_term_pilot",
        "first_next_step": "先在一个可获取的热液湖/硅华剖面做高分辨 LA-ICP-MS 与 SEM 筛查，确认金属富集层是否含纳米颗粒/絮体证据。",
    },
    {
        "idea_id": "T7",
        "short_name": "颗粒穿梭金属同位素",
        "working_title": "Metal isotope tracers of particulate versus dissolved metal shuttling to euxinic sediments",
        "paper_type": "modern analogue isotope geochemistry + ancient black-shale application + box model",
        "one_sentence_thesis": ("在缺氧/硫化水体中，金属硫化物纳米颗粒/絮体可能作为“颗粒穿梭”把 Ag、Zn、Cd 等金属带入沉积物；"
                                "金属同位素体系可检验颗粒态与溶解态输送的相对贡献，连接沉积氧化还原、矿床富集与同位素地球化学。"),
        "core_hypothesis": ("颗粒穿梭（硫化物絮体/锰铁氧化物）与溶解态硫化物沉淀在 Zn/Cd/Ag（及 Cu/Fe）同位素上产生可区分信号，并随氧化还原界面位置和有机质通量系统变化；"
                            "现代硫化盆地和古代黑色页岩剖面中可测。"),
        "why_novel_standalone": ("现代硫化盆地颗粒穿梭已有 Fe/Mn/Mo 同位素与微量元素研究，但 Ag/Zn/Cd 等成矿金属在颗粒态 vs 溶解态输送的同位素判别尚缺；"
                                 "可用现代沉积物+古代黑色页岩+模型独立成文。"),
        "closest_dois": ["10.1016/j.chemgeo.2013.07.006", "10.2475/02.2015.01", "10.1016/j.gca.2019.12.016", "10.1016/j.earscirev.2026.105559", "10.1016/j.gca.2019.04.007"],
        "distinction_from_closest": ("Chem Geol 2013 研究现代硫化盆地 Mn-Fe 穿梭与 Mo 循环；AJS 2015 研究还原沉积物中痕量金属自生富集控制；"
                                     "GCA 2020 用 Se 同位素研究黑色页岩；Earth-Sci Rev 2026 综述硫化物矿床金属同位素；GCA 2019 为 Lake Cadagno Fe 同位素。"
                                     "快速筛选未见“Ag/Zn/Cd 同位素判别颗粒穿梭 vs 溶解硫化物沉淀”直接论文。"),
        "planned_figures": ("图 1 现代硫化盆地水柱—沉积物界面颗粒/孔隙水/沉积物剖面；"
                            "图 2 顺序提取 + LA-ICP-MS + Zn/Cd/Ag 同位素剖面；"
                            "图 3 氧化还原界面与颗粒穿梭通量模型；"
                            "图 4 古代黑色页岩/沉积容矿矿床应用与判别图。"),
        "methods_and_data": ("现代缺氧盆地（或热液湖/峡湾）沉积物陷阱、孔隙水与沉积物；古代黑色页岩/富金属页岩岩芯；"
                             "顺序提取、TEM/SEM、LA-ICP-MS；MC-ICP-MS Zn/Cd/Ag 同位素（至少一个体系）；氧化还原界面/有机质通量数据；箱式/反应输运模型。"),
        "minimal_publishable_unit": "现代类比剖面 + 一个同位素体系证明颗粒穿梭信号 + 古代剖面或模型应用。",
        "falsification_test": ("若颗粒态与溶解态端元同位素不可区分，或沉积物信号被碎屑/成岩改造完全主导，"
                               "或金属收支无需颗粒穿梭即可解释，则判别框架失败。"),
        "risks": "高：多同位素分析、现代样品获取与低含量金属挑战。",
        "connection": "将“胶体/颗粒聚集”机制连接到沉积氧化还原地球化学和矿床金属来源；直接契合用户同位素+沉积学方向。",
        "target_venue_type": "地球化学/沉积学/综合期刊（Geochimica et Cosmochimica Acta、Chemical Geology、EPSL、Geology、Communications Earth & Environment 类型；仅为目标类型）",
        "effort": "高（现代+古代样品+同位素 18–30 个月）",
        "fit_to_profile": 5,
        "scores": {"novelty": 4, "impact": 5, "feasibility": 2, "standalone": 5},
        "tier": "high_risk_high_reward",
        "first_next_step": "先选择一个现代缺氧盆地和一对 Zn 或 Cd 同位素端元，做颗粒/溶解相预实验确认可分性。",
    },
    {
        "idea_id": "T8",
        "short_name": "黑色页岩微生物vs胶体银富集",
        "working_title": "Microbial templating versus colloidal silver sulfide aggregation in Burgess Shale-type black shales: a coupled textural-isotope test",
        "paper_type": "sedimentology + mineralogy + in-situ/bulk isotope geochemistry case study",
        "one_sentence_thesis": ("Burgess Shale 型黑色页岩中纳米—微米级 Ag 颗粒（与有机质/粪化石相关）究竟来自微生物模板/生物富集，"
                                "还是水柱中 Ag2S 纳米颗粒的胶体聚集与沉降？用结构—Ag/S/C/N 同位素—沉积相联合判别可给出独立答案。"),
        "core_hypothesis": ("两种路径给出不同可检验预测：微生物模板路径预测 Ag 颗粒与微生物席/粪化石/化石表面强空间关联，并伴随微生物硫酸盐还原的 S 同位素与有机 C/N 信号；"
                            "胶体聚集路径预测 Ag 颗粒/絮体跨纹层分布、与化石组织无专属性，并具有与聚集/混合相关的 Ag 同位素与粒径特征；"
                            "不同微相可能两者贡献比例不同。"),
        "why_novel_standalone": ("Kimmig & Pratt 2022 依据结构/产状提出微生物介导的银富集，但缺少 Ag 同位素与“非生物胶体聚集 vs 微生物模板”的定量判别；"
                                 "Chai 2024 证明热液 Ag2S 纳米颗粒聚集但非黑色页岩。该方向可独立成为沉积学+矿床学+同位素地球化学论文。"),
        "closest_dois": ["10.1139/cjes-2021-0035", "10.4095/296333", "10.1038/s41467-024-54726-9", "10.1029/2020gc009097", "10.1016/j.gca.2019.12.016"],
        "distinction_from_closest": ("Kimmig & Pratt 2022 提出微生物介导 Ag 富集但未测 Ag 同位素或定量比较非生物胶体聚集；"
                                     "Hess River 2015 报道中寒武世黑色页岩贱金属富集（区域背景）；Chai 2024 是热液矿床 Ag2S 聚集体而非黑色页岩；"
                                     "Ag 同位素 2020 综述矿石 Ag 同位素但未涉及 Burgess Shale/微生物 vs 胶体；Se 同位素 2020 提供黑色页岩氧化还原同位素框架但非 Ag。"
                                     "Phase 22 Crossref 6 组检索、36 条记录未见直接同题论文。"),
        "planned_figures": ("图 1 剖面的沉积相/纹层/化石层与 Ag 品位—矿物学柱状图；"
                            "图 2 粪化石、微生物席、基质与纹层的 FIB-SEM/TEM/EDS 及 LA-ICP-MS Ag 颗粒空间分布；"
                            "图 3 原位 S 同位素（及有机 C/N、Ag 同位素）跨微环境对比；"
                            "图 4 微生物模板 vs 非生物胶体聚集的判别图/端元模型与统计空间关联检验。"),
        "methods_and_data": ("Burgess Shale 型银富集剖面/样品（如 Mackenzie Mountains 或同类剖面）；"
                             "沉积相与微相编录；薄片/CL；FIB-SEM/TEM/EDS；LA-ICP-MS 元素填图；"
                             "SIMS 原位 S 同位素；Ag 同位素（MC-ICP-MS，低含量/前处理挑战）；有机 C/N 同位素；空间统计与端元混合模型。"),
        "minimal_publishable_unit": "一个 Burgess Shale 型剖面 + 至少两个微环境的配对结构与同位素数据 + 判别框架即可独立成文。",
        "falsification_test": ("若 Ag 相全部为后期热液/成岩叠加且无原生纳米颗粒证据，或微生物模板与非生物胶体聚集无法在同位素/结构上区分（如 Ag 同位素变化低于分析精度、空间关联模糊），"
                               "或 Ag 主要赋存于碎屑/火山颗粒而非自生纳米相，则核心判别失败。"),
        "risks": "高：样品可及性、Ag 含量低且不均一、Ag 同位素前处理与分析难度；建议先做结构/空间统计筛查。",
        "connection": "直接连接 AGGREGATE 的 Ag2S 纳米颗粒聚集机制（Phase 12/13/18）与沉积学/同位素方向；符合 Phase 20 T1/T4/T7 的黑色页岩—金属富集主线。",
        "target_venue_type": "矿床学/沉积学/地球化学综合期刊（Geology、Economic Geology、Chemical Geology、Communications Earth & Environment 类型；仅为目标类型）",
        "effort": "中—高（样品+分析 18–24 个月）",
        "fit_to_profile": 5,
        "scores": {"novelty": 5, "impact": 5, "feasibility": 3, "standalone": 5},
        "tier": "high_risk_high_reward",
        "first_next_step": "先获取一个 Burgess Shale 型富 Ag 剖面样品做 FIB-SEM/TEM 与空间关联统计，确认 Ag 纳米颗粒为自生且跨微相分布后再做同位素。",
    },
]

for p in P:
    p["closest_prior_work"] = resolve_dois(p["closest_dois"])
    p["closest_prior_work_text"] = " ; ".join(
        f"{w['year']} {w['title']} ({w['doi']})" for w in p["closest_prior_work"])
    sc = dict(p["scores"])
    sc["fit_to_profile"] = p["fit_to_profile"]
    p["scores_all"] = sc
    p["internal_heuristic_score_mean"] = round(sum(sc.values()) / len(sc), 2)
    p["standalone_paper_candidate"] = True
    assert p["minimal_publishable_unit"] and p["falsification_test"] and p["first_next_step"]

csv_rows = []
for p in P:
    sc = p["scores"]
    csv_rows.append({
        "idea_id": p["idea_id"],
        "short_name": p["short_name"],
        "working_title": p["working_title"],
        "paper_type": p["paper_type"],
        "tier": p["tier"],
        "fit_to_profile_1to5": p["fit_to_profile"],
        "standalone_paper_candidate": "yes",
        "one_sentence_thesis": p["one_sentence_thesis"],
        "core_hypothesis": p["core_hypothesis"],
        "why_novel_standalone": p["why_novel_standalone"],
        "closest_prior_work": p["closest_prior_work_text"],
        "distinction_from_closest": p["distinction_from_closest"],
        "planned_figures": p["planned_figures"],
        "methods_and_data": p["methods_and_data"],
        "minimal_publishable_unit": p["minimal_publishable_unit"],
        "falsification_test": p["falsification_test"],
        "risks": p["risks"],
        "connection_to_project": p["connection"],
        "target_venue_type": p["target_venue_type"],
        "effort": p["effort"],
        "score_novelty": sc["novelty"],
        "score_impact": sc["impact"],
        "score_feasibility": sc["feasibility"],
        "score_standalone": sc["standalone"],
        "score_mean_internal_heuristic": p["internal_heuristic_score_mean"],
        "first_next_step": p["first_next_step"],
    })
with (RES / "phase20_opportunity_portfolio.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
    w.writeheader()
    w.writerows(csv_rows)

queries_per_idea = {}
for r in screen:
    queries_per_idea.setdefault(r["idea_id"], set()).add(r["query"])
summary = {
    "user_profile": "矿物学岩石学矿床学；方向：同位素地球化学和沉积学",
    "n_ideas": len(P),
    "idea_ids": [p["idea_id"] for p in P],
    "n_crossref_records": len(screen),
    "n_queries": sum(len(v) for v in queries_per_idea.values()),
    "queries_per_idea": {k: len(v) for k, v in sorted(queries_per_idea.items())},
    "screen_scope_note": ("Rapid Crossref metadata screen on 2026-12-16 (OpenAlex search returned HTTP 429); "
                          "not a systematic review, no guarantee of novelty or journal acceptance."),
    "internal_score_note": ("1-5 heuristic scores include fit_to_profile; internal prioritization only, not peer review."),
    "tiers": {t: [p["idea_id"] for p in P if p["tier"] == t] for t in sorted(set(p["tier"] for p in P))},
    "crosswalk_from_phase19_fit": {
        "strong_fit": ["I4 Ag isotope fingerprint (isotope geochemistry + ore deposits)",
                       "I1 Colloidal chronometry (mineralogy/ore deposits; isotope calibration optional)",
                       "I3 Porosity paradox (sedimentology/floc physics + mineralogy)"],
        "partial_fit": ["I8 Silica-armored colloids (experimental ore geochemistry)",
                        "I2 Self-clogging valves (ore deposits + sediment banding)",
                        "I7 Aperture chromatography (sedimentology/transport + ore)"],
        "less_aligned": ["I5 Boiling-bubble flotation (experimental high-P/T)",
                         "I6 Minimum-channelization bound (theory/geophysics)"],
    },
    "backlog_candidates_not_yet_screened": [
        "U1: Ag isotope systematics of phosphorite-hosted silver/REE enrichment",
        "U2: Trace-element and isotope record of hydrothermal nanoparticle fallout in marine ferromanganese crusts",
        "U3: Sulfur isotope heterogeneity of diagenetic pyrite across particle-attachment vs classical growth (if T2 refined)",
        "U4: Carbonate-hosted MVT replacement textures and clumped-isotope resetting",
    ],
    "new_candidate_screened_phase22": {
        "idea_id": "T8",
        "name": "Microbial templating versus colloidal silver sulfide aggregation in Burgess Shale-type black shales",
        "decision": "accepted into portfolio (fits user specialty; rapid screen found no direct isotope-texture discrimination study)",
        "screen_records": 36,
        "screen_queries": 6,
        "closest_dois_resolved": 6,
        "screen_files": ["literature/phase22_t8_screen.json", "literature/phase22_t8_screen.csv", "literature/phase22_closest_works.json"],
    },
    "next_step": ("Each future automation run should include the user's specialty (mineralogy/petrology/ore deposits; isotope "
                  "geochemistry and sedimentology), screen one new candidate or advance one T1-T7 pilot step, and save any new "
                  "literature metadata; local commits only."),
    "portfolio": P,
}
(RES / "phase20_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"wrote {len(P)} tailored ideas; Crossref records={len(screen)}; queries={summary['n_queries']}")
for p in P:
    print(p["idea_id"], p["short_name"], p["tier"], "fit", p["fit_to_profile"], "mean", p["internal_heuristic_score_mean"])
