# 演示环境

工作区初始化只准备代码和协作资产。下面的命令从转型仓运行。每个环境使用独立数据库，仅使用已获准的虚构数据。

| 环境 | 工作台 | 使用条件 |
|---|---|---|
| macOS 本机 | [8080](http://127.0.0.1:8080/) | 已配置本机运行包与数据库 |
| SIT | [18081](http://127.0.0.1:18081/) | 已建立授权转发，功能联调与回归 |
| UAT | [18082](http://127.0.0.1:18082/) | 已建立授权转发，分行验收 |

## 本机

在已准备好运行包的演示机使用 `./local start`、`./local status`、`./local stop`，也可双击根目录的启动或停止命令。登录时使用默认的同源服务地址和对应演示租户。凭据通过团队授权渠道单独取得。

本机启动器使用 macOS 用户会话、Homebrew PostgreSQL 17、Python 3、Node 和已安装的 Java 25。实际文件放在 Git 忽略的 `.local/` 下。包括 runtime/jre、runtime/apache-fineract-bin-1.16.1、runtime/backoffice/browser、data/postgres、data/pg.password、run 和 logs。全新工作区不会自动获得这些文件。已有本机实例的 PostgreSQL 端口为 55439，API 端口为 18443。切勿以另一份数据库覆盖已有数据。

在前端仓按自身指南准备 Node 26 及依赖后，可从转型仓运行下列构建。仅在准备替换本机静态包时执行。

```sh
root="$PWD"
(cd ../fineract-backoffice-ui && npm run build -- --configuration production --output-path="$root/.local/runtime/backoffice")
```

`python3 scripts/measure.py 30` 仅采样本机服务，不含浏览器。使用 `scripts/demo.py` 和 [登录及贷款流程检查](../tests/loan-revision/check-flow.mjs) 时通过进程环境提供 FINERACT_DEMO_USER 和 FINERACT_DEMO_PASSWORD。测试入口依赖前端仓 Playwright 及 Chrome。初始示例使用英文界面，执行前确认语言和样本状态。不要在共享样本上执行写入模式。试验补丁尚未应用，使用 `git -C ../fineract-backoffice-ui apply --check "$PWD/tests/loan-revision/loan-zh.patch"` 核对适用性。

## SIT 与 UAT

[Compose 配置](sg/compose.yaml) 描述两套隔离容器。构建输入为 `environments/sg/build/fineract.jar` 和同目录的 `web/` 浏览器产物，均不进入 Git。核对版本后在 `environments/sg` 下使用 `docker build -t fineract-teams:1.16.1-zh build` 准备镜像。只在已授权的目标机器按部署计划操作，保留两个数据卷。种子脚本只适用于首次空库初始化。

通过本机 SSH 配置中的 hw-sg-1 别名使用连接及断开命令。两个入口只在当前电脑上生效。连接隧道不更新远程代码，交验前核对实际部署版本和数据状态。
