# ProFORGE

[English](README.md) · **中文**

用节点画布搭建蛋白质设计与分析流程。导入序列或三维结构，在 Protein Studio 中编辑，调用模型生成与折叠，再通过比较、评价和筛选推进下一轮设计。

![节点画布与结果查看器](docs/images/workbench-zh.jpg)

在画布中连接数据、编辑器和计算节点，按自己的研究任务调整步骤、分支、工具与参考对象。图中展示的是已搭建的 1PGA 流程。

![Protein Studio 的三维视图与五条编辑轨道](docs/images/protein-studio-zh.jpg)

Protein Studio 将三维视图与序列、三维坐标、二级结构、SASA、功能注释放在同一工作区，各轨道可以独立选择和编辑。

## 主要功能

| 功能 | 可以做什么 |
|---|---|
| **画布编排** | 拖放节点、连接端口、组织分支，用子流程进行逐项处理和多轮迭代。 |
| **Protein Studio** | 直接编辑五条轨道，插入、删除或清空残基位置，查看和调整已有三维坐标；保留修改标记，支持撤销、重做与恢复已删除位置。 |
| **生成与折叠** | 使用 ESM3 补全或生成蛋白质，使用 ProteinMPNN 进行骨架条件设计，通过 ESMFold2 或 SimpleFold 预测结构。 |
| **比较与评价** | 叠合候选与参考结构、计算 TM-score 等指标，评价可溶性和序列与骨架适配性；使用 ESMC 计算表征。 |
| **筛选与迭代** | 按已有指标设置条件、排序和数量上限，把选中结果交给后续节点或下一轮设计。 |
| **模块扩展** | 安装新的节点、工具实现、编辑器和结果查看器，在适用节点选择本地工具或 Biohub 服务。 |

支持项目保存与复制、历史结果查看、ZIP 导出和跨项目采用。界面可随时切换中文或英文，保留当前编辑状态。

## 一个典型流程

```mermaid
flowchart LR
    I[导入蛋白质] --> S[Studio 编辑]
    S --> G[生成序列]
    G --> F[预测结构]
    F --> C[比较与评价]
    I -->|参考| C
    C --> K[筛选]
    K --> S
```

例如：从 PDB 或 mmCIF 导入蛋白质，在 Studio 修改序列长度与条件，用 ESM3 生成候选，再经 ESMFold2 折叠、结构比较和筛选，随后使用 ProteinMPNN 开始下一轮设计。

## 快速开始

需要 **Python 3.12、uv、Node.js 22.15+ 和 npm**。以下命令适用于 macOS / Linux，在仓库根目录执行。

```bash
git clone https://github.com/YanzhangHuang/ProFORGE.git
cd ProFORGE
uv sync --locked --extra providers   # 仅需画布/编辑/比较而暂不装模型 SDK 时可用 `uv sync --locked`
npm ci --prefix webui
```

启动后端（数据目录默认为 `~/.local/share/proforge`，需要自定义时可设置 `PROTEIN_WORKBENCH_DATA_ROOT`）：

```bash
.venv/bin/protein-workbench-server --host 127.0.0.1 --port 8000
```

另开终端，在同一仓库启动前端：

```bash
npm --prefix webui run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

打开 **[http://127.0.0.1:5173](http://127.0.0.1:5173)**。

### 配置模型与 API Key

ProFORGE 不会自动下载模型权重。你可以在**应用内**（左上角项目菜单 → **模块管理** → **共享服务与环境设置** / 各模块设置）填写，也可以通过**环境变量或 `.env`**（复制 [`.env.example`](.env.example) 为 `.env` 后启动后端）配置。生效优先级统一为：**应用内保存值 > 环境变量（Shell > `.env`） > 默认值**。

- **最快跑通（Biohub API — ESMFold2、ESM3、ESMC）**：在 `.env` 中设置 `ESM_API_KEY`，或在界面**共享服务与环境设置 → Biohub 服务**中填写一次，三个模块自动共用同一凭据与服务地址。
- **本地模型与工具（ESMFold2、ESM3、ESMC、SimpleFold、ProteinMPNN、SoluProt / Protein-Sol）**：在**共享服务与环境设置 → 本地运行环境（默认）**（或 `.env` 中的 `PROFORGE_PYTHON`、`PROFORGE_DEVICE`）配置默认环境，再填写各模型路径；详细字段与权重来源见[首次使用与工具配置](docs/getting-started.md)。
- **零模型配置即可使用**：序列/结构导入、Protein Studio 编辑、TM-align 结构比较、指标分析、筛选与集合操作均无需 API Key 或本地权重。

1. 应用默认打开 README 截图中的 **1PGA 示例工程**。点击**结果**可查看已完成运行，打开 **Protein Studio** 可查看保存的编辑。
2. 点击**保存**创建自己的副本。如需重新运行原流程，请配置 Biohub 和本地 ProteinMPNN，然后点击**运行**。

界面右上角可切换语言。

## 扩展工作台

模块可以提供节点、工具实现、专用编辑器和结果查看器，通过公开接口接入载体。官方模块与外部模块使用同一套接入约定。

从[模块作者指南](docs/module-authoring.md)开始，或参考 [Python 模块样例](examples/external_module/)与 [TypeScript 界面样例](examples/typescript_module/)。

## 文档与开发

| 入口 | 内容 |
|---|---|
| [首次使用与工具配置](docs/getting-started.md) | Biohub、本地工具、保存项目及查看结果 |
| [Protein Studio](modules/sequence_edit/FORMAT.md) | 编辑操作、五条轨道与输入输出 |
| [功能与数据格式索引](docs/getting-started.md#功能与数据格式) | 生成、预测、比较、评价、筛选等模块说明 |
| [术语](GLOSSARY.md) · [需求](docs/requirements.md) · [架构](docs/architecture.md) | 项目概念、行为与职责 |
| [开发约定](AGENTS.md) | 仓库约定和文档入口 |

在干净的源码目录中执行以下命令，构建 Python 源码包和 wheel。`python -m build` 先生成 sdist，再从中构建 wheel，两者位于 `dist/`。wheel 提供后端、教学项目和模块界面。

```bash
uv sync --locked --extra dev
.venv/bin/python -m build --no-isolation
```

源码包也包含画布和 Studio 的前端源码。修改 Studio 后，先在 `modules/sequence_edit` 运行 `npm ci && npm run build` 更新模块入口，再打 Python 包。在 `webui` 运行 `npm ci && npm run build` 可将画布构建到 `webui/dist/`。本地模型配置见[使用本地工具](docs/getting-started.md#使用本地工具)，独占硬件资源的执行锁入口见[本地模型执行入口](docs/local-models.md)。

## 许可证

ProFORGE 自有代码采用 [MIT 许可证](LICENSE)。第三方组件和依赖遵循各自的许可证。
