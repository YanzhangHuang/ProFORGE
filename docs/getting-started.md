# 首次使用与工具配置

[English](getting-started.en.md) · **中文** · [返回 README](../README.zh.md)

应用默认打开 README 中的 1PGA 工程，也可以从项目菜单的「新建 / 打开」进入示例。点击**结果**查看第二次运行的结构比较，或在编辑节点打开 **Protein Studio** 查看保存的编辑。浏览示例无需模型权重或 API Key。

## 重新运行 1PGA 工程

### 1. 安装计算依赖

在仓库根目录执行：

```bash
uv sync --locked --extra providers
```

完成后重启后端。这个依赖组包含模型 SDK 和 PyTorch 等计算库；本地模型权重需要另行准备。

### 2. 配置 Biohub

Biohub 凭据只需配置**一次**，ESMFold2、ESM3 与 ESMC 自动共用：

- **通过 `.env` / 环境变量**：复制 [`.env.example`](../.env.example) 为 `.env`，填写 `ESM_API_KEY=...` 后启动后端（或在终端 `export ESM_API_KEY=...`）。
- **通过界面配置**：点击左上角项目名称 → **模块管理** → **共享服务与环境设置** → **Biohub 服务**，填写 **Biohub 凭据** 后点击**保存设置**。默认服务地址为 `https://biohub.ai`（`BIOHUB_SERVICE_URL`）。

解析优先级统一为 **应用内保存值 > 环境变量 > 默认值**；已保存的凭据在读取时脱敏，不会回传明文到浏览器。

示例中的 ESM3 和 ESMFold2 使用 Biohub。本地 ProteinMPNN 的 Python、源码和权重路径见下方「使用本地工具」。

| 工具 | 所属模块 | 用途 |
|---|---|---|
| ESMFold2 · Biohub | 结构预测 | 从完整序列预测三维结构 |
| ESM3 · Biohub | ESM3 工具 | 根据已有轨道的值与空缺补全或生成蛋白质 |
| ESMC · Biohub | 序列表征 | 计算序列表征 |

共享设置与模块设置用于服务连接和模型部署；候选数量、采样步骤等计算参数在节点内设置。

### 3. 保存、运行和查看

点击顶栏**保存**创建自己的副本。副本保留画布和编辑输入，从未运行状态开始。配置好工具后点击**运行**。

## 使用本地工具

在节点工具下拉框选择本地实现。可在**共享服务与环境设置 → 本地运行环境（默认）**（或 `.env` 中的 `PROFORGE_PYTHON`、`PROFORGE_DEVICE`）配置默认 Python 路径与计算设备；各模块留空时自动继承，填写则单独覆盖。

| 工具 | 需要配置的路径（及对应 `.env` 变量） | 上游源码 / 权重来源 |
|---|---|---|
| ESMFold2 | 模型目录（`ESMFOLD2_MODEL_PATH`，含 `ccd.pkl`）、语言模型目录（`ESMFOLD2_LANGUAGE_MODEL_PATH`） | [EvolutionaryScale / Biohub ESM](https://github.com/evolutionaryscale/esm) |
| ESM3 | 模型目录（`ESM3_MODEL_PATH`） | Hugging Face / Biohub `esm3-sm-open-v1` |
| ESMC | 模型目录（`ESMC_MODEL_PATH`）；使用后端 Python 环境 | Hugging Face `esmc-300m` / `esmc-600m` |
| ProteinMPNN | 源码目录（`PROTEINMPNN_SOURCE`）、权重目录（`PROTEINMPNN_WEIGHTS`） | [dauparas/ProteinMPNN](https://github.com/dauparas/ProteinMPNN) |
| SimpleFold | 模型目录（`SIMPLEFOLD_MODEL_PATH`）、ESM2 源码目录（`SIMPLEFOLD_ESM2_SOURCE`）、ESM2 权重文件（`SIMPLEFOLD_ESM2_CHECKPOINT`）、CCD 文件（`SIMPLEFOLD_CCD_PATH`） | [apple/ml-simplefold](https://github.com/apple/ml-simplefold) |
| 可溶性评价（SoluProt / Protein-Sol） | Protein-Sol 源码目录（`PROTEIN_SOL_SOURCE`）、`bash`/`perl`，或 SoluProt 源码/Python/USEARCH/TMHMM/模型/数据库（`SOLUPROT_*`） | [Protein-Sol](https://protein-sol.manchester.ac.uk/cgi-bin/utilities/download_sequence_code.php) · [SoluProt](https://loschmidt.chemi.muni.cz/soluprot/) |

例如，`PROFORGE_PYTHON` 可填写本项目 `.venv/bin/python` 的绝对路径，`PROFORGE_DEVICE` 按硬件填写 `cpu`、`cuda` 或 `mps`。各工具的详细资源要求见 [ESMFold2](../modules/folding/TOOL.md)、[ESM3](../modules/esm3/TOOL.md)、[ESMC](../modules/esmc/TOOL.md)、[ProteinMPNN](../modules/proteinmpnn/TOOL.md)、[SimpleFold](../modules/simplefold/TOOL.md) 与 [可溶性评价](../modules/solubility/TOOL.md)。

## 编辑与组织自己的流程

- **项目：**点击左上角项目名称，通过**新建 / 打开**管理项目。项目文件和计算结果保存在启动时设置的数据目录中；使用同一目录启动即可继续工作。
- **画布：**通过**添加节点**选择任务，拖动端口圆点接线，在节点内选择工具、展开参数。
- **Studio：**从**编辑蛋白质**节点打开 Protein Studio。五条轨道独立编辑，三维视图与轨道选区联动。完成后点击**完成并返回画布**，再保存项目。操作细节见 [Protein Studio](../modules/sequence_edit/FORMAT.md)。
- **结果：**在结果面板选择运行记录和节点，可查看、下载 ZIP，或将结果用于节点及其他项目。

## 功能与数据格式

| 功能 | 说明 |
|---|---|
| 序列导入 | [FASTA、批量序列与空缺](../modules/sequence_io/FORMAT.md) |
| 三维结构导入 | [PDB、mmCIF、链与残基选择](../modules/structure_io/FORMAT.md) |
| 蛋白质编辑 | [Protein Studio 与五条轨道](../modules/sequence_edit/FORMAT.md) |
| 生成与骨架设计 | [ESM3、ProteinMPNN 的输入输出与序列提取](../modules/generation/FORMAT.md) |
| 结构预测 | [预测结果与置信度](../modules/folding/FORMAT.md) |
| 结构比较 | [叠合、TM-score 与 RMSD](../modules/structure_comparison/FORMAT.md) |
| 评价 | [结构置信度](../modules/structure_confidence/FORMAT.md)、[可溶性](../modules/solubility/FORMAT.md)、[序列与骨架适配性](../modules/sequence_backbone_evaluation/FORMAT.md) |
| 表征 | [ESMC 输出](../modules/esmc/FORMAT.md) |
| 筛选与整理 | [指标分析](../modules/metric_analysis/FORMAT.md)、[候选集合](../modules/collection/FORMAT.md)、[筛选](../modules/filtering/FORMAT.md) |
| 格式转换 | [三维结构转换](../modules/structure_conversion/FORMAT.md) |
