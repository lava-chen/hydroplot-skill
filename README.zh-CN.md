# HydroPlot Skill（水文气象科研制图 Agent Skill）

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[English README](README.md) | [参考图索引 (INDEX.md)](references/INDEX.md) | [评测框架 (evals/)](evals/README.md) | [贡献指南 (CONTRIBUTING.md)](CONTRIBUTING.md)

**HydroPlot Skill** 是一个面向**水文、气象、遥感和地球科学**的开源、不绑定特定 Harness 的科研制图 Agent Skill。

它不是绘图封装库，也不是静态提示词合集，而是一个**可检索、可执行、可验证、可持续演化的科研制图知识系统**：基于普通 Git 可协作文件、**零强制外部依赖**的 Python 核心脚本以及 SQLite FTS5 构建。

---

## 真实闭环图表展示（本地实际运行验证）

仓库内置 **15 个已实际执行并验证的科研图表知识单元**（12 个 MIT 自主合成水文基准模板 + 3 个 *Earth System Science Data* CC BY 4.0 真实论文参考图与参数化复现），以及完整端到端示例 [`examples/multi_product_precip_evaluation/`](examples/multi_product_precip_evaluation/)：自动执行能力感知检索，组合 `density-scatter-001` 与 `taylor-diagram-001` 处理含缺失值（NaN）和零降水的配对观测数据，输出 300 DPI 出版级图表并运行 `scripts/check_figure.py` 验证。

| 多源降水密度散点图 (`density-scatter-001`) | 归一化泰勒图 (`taylor-diagram-001`) |
|---|---|
| ![密度散点图](references/recipes/density-scatter-001/preview.png) | ![泰勒图](references/recipes/taylor-diagram-001/preview.png) |

| 极端降水时空演化多面板图 (`extreme-precip-001`) | 流域地形高程与站点分布图 (`basin-stations-001`) |
|---|---|
| ![极端降水图](references/recipes/extreme-precip-001/preview.png) | ![流域站点图](references/recipes/basin-stations-001/preview.png) |

完整 15 个知识单元与 9 份专业领域指南见 [`references/INDEX.md`](references/INDEX.md)。

---

## 核心设计理念

结合 [Agent Skills 官方规范](https://agentskills.io)、**SkillsBench** (`arXiv:2602.12670`)、**ChartMimic** (`arXiv:2406.09961`) 与 **MatPlotAgent** (`arXiv:2402.11453`) 的实证结论：

1. **渐进式披露（Progressive Disclosure）**：标准精简 Frontmatter（`L0`）→ 高度聚焦的 `SKILL.md` 流程（`L1`）→ 按需检索 Top-K 参考图、参数化代码与领域指南（`L2`–`L3`）。
2. **极致轻量化**：核心脚本（`search.py`, `validate.py`, `build_index.py`, `add.py`, `check_figure.py`）**仅依赖 Python 3.10+ 标准库即可运行**（零强制外部依赖），仅在执行绘图 recipe 时按需使用 `matplotlib`/`numpy`/`scipy`。
3. **能力感知检索**：融合中英文同义词扩展、SQLite FTS5/BM25（内置纯 Python BM25 降级）、结构化字段匹配、所需能力覆盖率与不兼容限制冲突检测。
4. **可执行经验**：提供参数化可复用科研绘图函数，内置精确水文统计公式（如 KGE'09、Taylor 居中 RMSD 恒等式、零降水干日比例分离）与色觉障碍友好色板。
5. **两阶段验证（L4）**：明确区分程序自动检查（`scripts/check_figure.py`）与必须进行的直接视觉+科学正确性检查，严禁以“图好看”代替科研正确。

---

## 安装与使用

### 作为 Agent Skill 安装

不绑定特定 Harness，克隆或软链接到任意支持 Agent Skills 规范的目录即可：

```bash
git clone https://github.com/lava-chen/hydroplot-skill.git
ln -s /path/to/hydroplot-skill ~/.agents/skills/hydroplot-skill
```

### 直接运行核心工具（零外部依赖）

```bash
# 1. 能力感知检索（支持中英文）
python3 scripts/search.py \
  --query "多源降水产品精度验证" \
  --purpose model-evaluation \
  --data paired-observations \
  --capability kernel-density-estimation \
  --top-k 5 \
  --format json

# 2. 校验知识库元数据、分类词表、路径、许可与 SKILL.md
python3 scripts/validate.py

# 3. 生成确定性参考图索引 references/INDEX.md
python3 scripts/build_index.py

# 4. 对输出图表执行程序自动检查
python3 scripts/check_figure.py references/recipes/density-scatter-001/preview.png
```

---

## 实测检索评测结果

通过 `python3 evals/runners/run_retrieval_eval.py` 在 15 单元知识库留出测试集（`evals/retrieval/test_queries.json`，`K=3`）上的真实消融结果：

| 检索模式 | Recall@3 | Precision@3 | MRR@3 | nDCG@3 | Top-1 能力覆盖 | 不兼容候选率 | 无关查询拒答 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `keyword` | 0.621 | 0.424 | 0.818 | 0.731 | 0.900 | 0.030 | 1.000 |
| `bm25` | 0.697 | 0.530 | 0.849 | 0.768 | 0.909 | 0.000 | 1.000 |
| `bm25_struct` | 0.773 | 0.455 | 0.909 | 0.848 | 1.000 | 0.000 | 1.000 |
| `bm25_struct_syn` | 0.727 | 0.455 | 0.909 | 0.819 | 1.000 | 0.091 | 1.000 |
| `capability_aware` | **0.803** | **0.485** | **0.955** | **0.886** | **1.000** | 0.030 | **1.000** |

原始数据见 [`evals/results/retrieval_benchmark.json`](evals/results/retrieval_benchmark.json) 与 [`evals/results/retrieval_summary.md`](evals/results/retrieval_summary.md)。

---

## 已知限制与后续方向

- **首批参考图来源**：当前 12 个已验证单元采用 MIT 授权的自主合成基准数据，确保公开仓库 100% 合法可再分发。后续可通过 `scripts/add.py` 持续导入真实开放获取（CC-BY）或仅保留链接的论文图表（例如从 Zotero 文献库提取坐标轴并复现），**无需修改 `SKILL.md` 或检索器代码**。
- **端到端 LLM 消融实验（`S00`–`S05`）**：已完成任务集、科学硬门槛 Rubric 和执行清单校验（`evals/results/plotting_eval_manifest.json`）；因当前环境未配置外部 LLM API 凭据，真实模型端到端消融对比尚未运行，绝不虚构结果。
- **地图投影**：为保持零强制依赖，空间图默认采用纬度余弦纵横比校正；大洲尺度制图建议启用可选的 Cartopy 等面积投影。

---

## 开源许可

- 本项目原创代码、脚本、样式、指南与合成复现代码采用 **MIT License**（见 [`LICENSE`](LICENSE)）。
- `references/catalog/` 中引用的第三方论文图表与数据保留其原始许可（详见各条目的 `source.license`）。
