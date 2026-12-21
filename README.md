# Fineract AI Native

零售信贷工作台的研发协作仓。把业务需求、系统设计、开发、测试和验收的协作材料放在这里。前后端保持独立 Git 历史和独立发布节奏。

## 建立工作区

准备一个单独的空目录，使用 Git、Python 3.10+ 和支持符号链接的文件系统。需要本私有仓及两个业务 fork 的读取权限。下面的命令从空工作区的父目录执行。

```sh
mkdir Fineract && cd Fineract
git clone https://github.com/zhuyuloveai/fineract-ai-native.git
cd fineract-ai-native
python3 scripts/workspace.py init
python3 scripts/workspace.py check
```

在 Teams 中选择三个仓库的共同父目录 **Fineract**。进入单个 Git 仓时，Teams 的目录扫描会止于该仓。

| 同级目录 | 用途 | 基线 |
|---|---|---|
| [fineract](https://github.com/zhuyuloveai/fineract) | Java 核心服务 | 1.16.1 |
| [fineract-backoffice-ui](https://github.com/zhuyuloveai/fineract-backoffice-ui) | Angular 中文工作台 | main 的中文支持提交 |
| fineract-ai-native | 项目规范、技能、工作流、测试及环境 | 本仓 main |

[workspace.yaml](workspace.yaml) 使用可由标准库直接解析的 JSON 格式，兼容 YAML 1.2。每个业务仓独立记录源 fork、Apache 上游、克隆引用和固定提交。初始化缺少的仓时浅克隆并停在指定提交，开始开发前在对应业务仓运行 `git switch -c codex/你的分支名`。已有仓不做拉取、切换或清理。实际版本偏离清单时退出码为 2，初始化或路径错误为 1。未提交的改动单独显示。

初始化会创建相对链接。工作区根的 AGENTS.md 和 .agents/skills 指向本仓，两份蓝图链接到业务仓，并在各自的 Git 本机排除文件中只排除该链接。本仓内同名的业务目录入口也仅为本地链接。遇到同名文件或不同远端时停止，先比较内容再处理。重复初始化不会覆盖这些文件。

## 同步和交付

在业务仓内通过 `git fetch upstream` 获取 Apache 上游，按该仓的分支流程合并或变基，再将选定版本推到个人 fork。需要完整历史时先检查是否为浅仓。若要更新演示基线，将通过联调的两个可获取提交和对应分支或标签更新到清单，在空工作区复验后提交本仓。业务改动只提交到对应业务仓。

1. 读 [项目规范](AGENTS.md) 和 [业务蓝图](blueprints/README.md)，按业务需求选择工作流。
2. 从 PRD 贯穿至 UAT 验收，使用 [10 份交付模板](templates/README.md) 和 [项目技能](.agents/skills/)。实际凭据、客户数据及运行原始记录留在本机。
3. [零售信贷需求交付](workflows/retail-credit.json) 为通用草案。[贷款调额第 2 版](workflows/loan-revision-v2.json) 为已发布模板的留档。模板文件的 Git 更新与 Teams 发布分别进行。
4. [历史需求回放](requirements/loan-revision/README.md) 展示验收项、实测范围和待核实项。[演示环境](environments/README.md) 说明如何使用本机、SIT 及 UAT。

## 只读检查

在转型仓运行以下命令。Teams 模板校验需已安装对应 CLI。

```sh
python3 scripts/workspace.py check
python3 .agents/skills/fineract-delivery/scripts/candidate.py
python3 tests/check_assets.py
icode-teams business workflow validate --file workflows/retail-credit.json --json
```
