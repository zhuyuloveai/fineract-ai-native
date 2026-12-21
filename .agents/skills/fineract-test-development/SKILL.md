---
name: fineract-test-development
description: 把 Fineract PRD 验收项转为测试设计与可执行的接口或 Playwright 自动化用例，编写断言、准备测试数据和试跑。适用于补覆盖和修复测试自身缺陷。
metadata:
  title: 测试设计与自动化开发
  example: 根据客户查询的 PRD 补齐空结果和权限用例，给出可独立运行的断言及未覆盖项。
---

# 测试设计与自动化开发

以同版 PRD 和系统设计为依据。使用[测试设计模板](assets/test-design.md)和[用例代码清单](assets/test-code.md)。只做设计时保留代码待办。开发阶段交付实际测试源码，模拟试跑与后续 SIT 报告分开。

## 发现覆盖空白

从 PRD 的验收编号全集出发，每项列出独立预期、用例编号、验证层及数据前提，再反查遗漏或重复。允许一项对应多个用例，人工项写明原因、操作人角色及判断证据。业务含义有歧义时按[规则澄清](../fineract-credit-rules/SKILL.md)标记待确认，不能拿当前实现输出当预期。

- 对查询分别覆盖可见数据、无结果、权限边界和错误恢复。页面隐藏不能证明服务端拒绝。
- 对状态变化覆盖允许和禁止的起点。金额场景按币种最小精度取边界两侧及等值。重复提交另列用例，分别核对最终值、交易明细、历史或事件，缺观察途径的项单列未验证。
- 区分失败类别。产品行为与已确认预期不符保留失败。夹具、过时的选择器或错误断言需有独立依据才修订。环境不具备条件标受阻。

## 选择实现和试跑入口

服务端规则优先沿用 [Fineract 集成测试](../../../fineract/integration-tests/README.md) 的数据构造与断言方式。浏览器流程按[工作台手册](../../../fineract-backoffice-ui/DOCS/E2E_TESTING.md)区分模拟与真实服务。参考[客户加载失败用例](../../../fineract-backoffice-ui/e2e/client-load-error.spec.ts)为界面变化写可观察的断言，避免只断言请求已发出。用例之间独立，按用例准备虚构数据，标明清理或留存办法。写入仅限获准的隔离目标。

在 fineract-backoffice-ui 仓可用 `npm run typecheck:e2e` 和 `npx playwright test --project=mocked e2e/client-load-error.spec.ts` 核对对应场景，其他场景换成实际文件。记录真实执行命令、筛选项、数据源与结果。审查断言能否在行为错误时失败，排除零用例、跳过和仅能编译。不能运行时给出阻塞证据及复现入口。交付变更前按[变更自检](../fineract-self-check/SKILL.md)检查。将用例版本和风险范围传给[业务回归](../fineract-regression/SKILL.md)。
