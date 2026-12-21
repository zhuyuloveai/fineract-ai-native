---
name: fineract-regression
description: 针对候选版本执行定向或全量回归，核对交易前后数据，区分模拟测试、SIT 联调和 UAT 验收，追踪失败项直到复验。
metadata:
  title: 业务回归与缺陷复验
  example: 复验部分放款后的调额，核对已放金额和拒绝后的原值，列明哪些还需要分行验收。
---

# 业务回归与缺陷复验

## 锁定范围与环境

从已确认 PRD 和测试设计提取本次承诺覆盖的验收编号与用例全集，历史任务沿用其验收用例。全量回归先列出全部适用场景和依赖，单点复验只覆盖原缺陷及相邻风险。对照[版本交付](../fineract-delivery/SKILL.md)确认实际候选、环境、租户、业务日期及测试身份。保留业务确认的预期，勿根据首次运行结果改写断言。

## 选取可复现的验证

下表展示已有场景的入口。按本次业务对象选择实际测试文件。核对执行数量与筛选范围，不能用其他场景的成功代替本次验收。

| 验证层 | 现有入口 | 能证明什么 |
|---|---|---|
| 工作台 | 按 [UI 指南](../../../fineract-backoffice-ui/AGENTS.md)执行受影响的单测和翻译检查。在 fineract-backoffice-ui 仓运行 `npx playwright test --project=mocked e2e/loan-servicing-gaps.spec.ts` | 请求体和模拟响应下的界面表现 |
| 核心服务 | 按[集成测试说明](../../../fineract/integration-tests/README.md)配置独立后端。在 fineract 仓运行 `./gradlew :integration-tests:test --tests org.apache.fineract.integrationtests.LoanModifyApprovedAmountTest`，按需补 `UserLoanPermissionTest` | 核心规则、命令与权限，结合[调额场景](../../../fineract/fineract-e2e-tests-runner/src/test/resources/features/LoanUpdateApprovedAmount.feature)核对分笔约束 |
| 端到端 | 按[浏览器测试手册](../../../fineract-backoffice-ui/DOCS/E2E_TESTING.md)核实目标，再在 fineract-backoffice-ui 仓运行 `npx playwright test --project=backend e2e/loan-approved-amount-revision.spec.ts`。还款另参照[还款状态用例](../../../fineract-backoffice-ui/e2e/loan-repayment-gating.spec.ts) | 浏览器与真实服务的交互。核实实际命中的服务，英文自动化用例之外单独验中文提示 |
| 业务验收 | 在指定 UAT 的独立样本上按原来单操作，重新打开原账户，确认金额、记录和柜员可解释的提示 | 分行可见的结果。区分实测事实和待签署意见 |

核心集成测试和真实后端浏览器用例会创建或改动数据。运行前核实测试目标和授权，隔离自动化夹具、共享演示贷款与验收样本。只要求设计或核对已有材料时不触发写入。超时或结果不明时先查交易、命令状态及历史，避免重放。

## 核对事实与复验

- 调整批准总额时按[金额核对说明](references/amount-check.md)运行离线脚本。成功样本核对目标总额和已放本金，拒绝样本同时核查业务码和未变化的原值。继续核查历史、交易和中文界面。
- 放款按交易明细与累计已放本金核对。还款按交易编号检查实际分配及计划变化，避免用还款总额直接推算本金减少额。
- 首轮保留所有可独立执行项的结果。失败分别查产品偏差、预期或夹具变化、环境问题。返工时保留原失败条件，先做定向复验，再在交付版本复跑成功、拒绝和受影响的相邻路径。

## 测试报告与去向

用[测试报告模板](assets/test-report.md)记录实际执行。按计划用例逐条对照预期、版本及证据，将失败、受阻和未执行分开。一个验收项下有多个必要用例时逐个核实。模拟验证与真实 SIT 分列。复验保留原失败证据，统计本轮按同一用例的最终结果计一次。

按当前任务声明的联调结论选择去向。通用流程将已定位的产品缺陷交相应前端或后端，测试设计、夹具或断言缺陷交测试开发。判定依据冲突、环境不符或证据不足时报告阻塞。历史流程沿用原结论选项及交付件名称，勿套用新版流转规则。准备业务验收时转用 [UAT 业务验收](../fineract-uat/SKILL.md)，不代签。
