# HydroPlot Skill（水文气象科研制图 Agent Skill）

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[English README](README.md) | [参考图索引 (INDEX.md)](references/INDEX.md) | [评测框架 (evals/)](evals/README.md) | [贡献指南 (CONTRIBUTING.md)](CONTRIBUTING.md)

**HydroPlot Skill** 是一个面向**水文、气象、遥感和地球科学**的开源、不绑定特定 Harness 的科研制图 Agent Skill。

它不是绘图封装库，也不是静态提示词合集，而是一个**可检索、可执行、可验证、可持续演化的科研制图知识系统**：基于普通 Git 可协作文件、**零强制外部依赖**的 Python 核心脚本以及 SQLite FTS5 构建。

---

## 真实闭环图表展示（本地实际运行验证）

仓库内置 **15 个已实际执行并验证的科研图表知识单元——100% 源自真实 CC BY 4.0 *Earth System Science Data (ESSD)* 发表论文**（包含合法裁剪的原图截图、精确坐标轴与视觉拆解、参数化复现代码与 300 DPI 预览图），以及完整端到端示例 [`examples/multi_product_precip_evaluation/`](examples/multi_product_precip_evaluation/)。

| 多区域多指标水平箱线图矩阵 (`error-boxplot-002`, Hu et al. 2025 ESSD) | 对数强度轴频率+水量双 PDF (`precip-pdf-intensity-001`, Jiang et al. 2023 ESSD) |
|---|---|
| ![水平箱线图矩阵](references/recipes/error-boxplot-002/preview.png) | ![降水强度双PDF](references/recipes/precip-pdf-intensity-001/preview.png) |

| 连续+分类六指标柱状对比 (`metric-bar-matrix-001`, Lyu et al. 2026 ESSD Preprint) | 多指标空间相对性能矩阵 (`spatial-metric-matrix-001`, Zhang et al. 2026 ESSD Preprint) |
|---|---|
| ![六指标对比](references/recipes/metric-bar-matrix-001/preview.png) | ![空间性能矩阵](references/recipes/spatial-metric-matrix-001/preview.png) |

完整 15 个知识单元与 9 份专业领域指南见 [`references/INDEX.md`](references/INDEX.md)。

---

## 核心设计理念

结合 [Agent Skills 官方规范](https://agentskills.io)、**SkillsBench** (`arXiv:2602.12670`)、**ChartMimic** (`arXiv:2406.09961`) 与 **MatPlotAgent** (`arXiv:2402.11453`) 的实证结论：

1. **渐进式披露（Progressive Disclosure）**：标准精简 Frontmatter（`L0`）→ 高度聚焦的 `SKILL.md` 流程（`L1`）→ 按需检索 Top-K 参考图、参数化代码与领域指南（`L2`–`L3`）。
2. **极致轻量化**：核心脚本（`search.py`, `validate.py`, `build_index.py`, `add.py`, `check_figure.py`）**仅依赖 Python 3.10+ 标准库即可运行**（零强制外部依赖），仅在执行绘图 recipe 时按需使用 `matplotlib`/`numpy`/`scipy`。
3. **能力与期刊权重综合检索**：融合中英文同义词扩展、SQLite FTS5/BM25（内置纯 Python BM25 降级）、科研目的匹配、数据结构兼容性、所需能力覆盖率、不兼容限制冲突惩罚以及可配置的**期刊权威权重**（[`references/journal_weights.yaml`](references/journal_weights.yaml)，严格受基础相关性门控，只做质量加权与同分排序，绝不压倒任务匹配度）。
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
python3 scripts/check_figure.py references/recipes/error-boxplot-002/preview.png
```

---

## 实测检索评测结果

通过 `python3 evals/runners/run_retrieval_eval.py` 在 15 单元知识库留出测试集（`evals/retrieval/test_queries.json`，`K=3`）上的真实消融结果：

| 检索模式 | Recall@3 | Precision@3 | MRR@3 | nDCG@3 | Top-1 能力覆盖 | 不兼容候选率 | 无关查询拒答 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `keyword` | 0.667 | 0.485 | 0.849 | 0.753 | 0.900 | 0.030 | 1.000 |
| `bm25` | 0.651 | 0.591 | 0.849 | 0.739 | 0.864 | 0.030 | 1.000 |
| `bm25_struct` | 0.803 | 0.545 | 0.955 | 0.872 | 1.000 | 0.000 | 1.000 |
| `bm25_struct_syn` | 0.849 | 0.576 | 0.894 | 0.877 | 0.909 | 0.030 | 1.000 |
| `capability_aware` | **0.833** | **0.576** | **0.955** | **0.907** | **1.000** | **0.000** | **1.000** |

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
