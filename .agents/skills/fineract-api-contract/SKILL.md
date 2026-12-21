---
name: fineract-api-contract
description: 联查 Angular 工作台与 Fineract 核心服务，定位字段、状态、权限和中文报错的差异。用于方案评审、跨仓改动、联调样本和故障定位。
metadata:
  title: 双仓接口契约与联调
  example: 调额被拒时只看到通用错误，沿接口响应追到中文提示，指出改哪一仓、怎样复验。
---

# 双仓接口契约与联调

先锁定验收项、两仓版本和实际服务版本。利用[业务蓝图](../../../fineract/.agents/teams/blueprint.yaml)和[工作台子域](../../../fineract-backoffice-ui/.agents/teams/domain.yaml)找出负责写入业务数据的一方。建立一行可追踪的契约，依次记录用户动作、请求、业务判定、响应、重新查询和展示。分别标记已有能力、需要改动的范围和待验证的假设。

## 沿同一笔操作核对两端

| 动作 | 工作台入口与请求 | 核心服务与回读 |
|---|---|---|
| 调整批准总额 | [贷款详情](../../../fineract-backoffice-ui/src/app/features/loans/loan-view.component.ts) 的 `onReviseApprovedAmount`，`PUT /loans/{loanId}/approved-amount`，请求含 `amount`、`locale` | [贷款资源](../../../fineract/fineract-provider/src/main/java/org/apache/fineract/portfolio/loanaccount/api/LoansApiResource.java) → `LoanApprovedAmountModificationCommandHandler` → `LoanApprovedAmountWritePlatformServiceImpl`。复查批准总额、已放本金及历史 |
| 调整可放金额 | 同一页面的 `putLoansLoanIdAvailableDisbursementAmount`，路径尾段为 `available-disbursement-amount` | 在 [金额校验器](../../../fineract/fineract-provider/src/main/java/org/apache/fineract/portfolio/loanaccount/serialization/LoanApprovedAmountValidatorImpl.java) 对照两个方法。可放金额变化也可能影响批准总额，分别回读 |
| 还款 | `POST /loans/{loanId}/transactions?command=repayment`，核实金额字段、日期和格式 | 从 [交易资源](../../../fineract/fineract-provider/src/main/java/org/apache/fineract/portfolio/loanaccount/api/LoanTransactionsApiResource.java) 找实现。按交易编号核对分配明细、余额和还款计划 |

路径以版本化 API 为基准。核对环境的实际代理前缀、租户与业务日期。核对客户端提交的值及单位，追踪服务端校验、权限与持久化。遇到复核中的命令，单列待审批状态，等生效后再核对最终数据。

## 如何定位差异

- 页面发错字段或单位时核对请求体、[适配层约定](../../../fineract-backoffice-ui/DOCS/ADAPTERS.md)和生成客户端。新增调用走现有适配层，不手改 `src/app/api/`。核心服务已经支持的命令直接复用。
- 拒绝提示过于笼统时，将脱敏响应内层业务码与[错误拦截器](../../../fineract-backoffice-ui/src/app/core/interceptors/error.interceptor.ts)、[中文词条](../../../fineract-backoffice-ui/src/assets/i18n/zh.json)逐项比对。验证柜员收到一条准确提示，保留业务原因和原值。规则本身与需求不符时回到规则依据确认。
- 命令返回成功但页面仍显示旧值时，比较同一租户下的独立查询、工作台刷新请求和最终渲染，确定差异首次出现的位置。写入结果未知时先查记录，避免重复执行。

## 交接

按验收编号记录动作、请求摘要、业务判定、响应、回读、界面与版本。标注约定样本、模拟结果、真实环境和未核实项。系统设计采用跨端约定，开发节点随对应设计和代码交接实现差异及自测。历史任务若单列《评审结论》《接口样本》或《工作台改动与版本》，按当前任务要求独立交付。只在有相应授权时改动或执行写入。
