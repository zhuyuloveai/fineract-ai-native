---
name: fineract-ux-design
description: 面向中文 Fineract 工作台设计用户流程、页面原型、状态反馈与可访问性，并落实到 Angular 前端及组件测试。适用于 UX 设计、页面实现和交互复核。
metadata:
  title: UX 设计与前端实现
  example: 客户详情页在无资料、无权和暂时失败时如何分别反馈？提供标注稿、界面代码定位与验证方法。
---

# UX 设计与前端实现

以 PRD 的经办角色和系统设计里的接口状态为输入。阅读[工作台规范](../../../fineract-backoffice-ui/AGENTS.md)、[组件约定](../../../fineract-backoffice-ui/STYLE.md)和对应[界面子域](../../../fineract-backoffice-ui/.agents/teams/domain.yaml)。设计阶段使用 [UX 设计模板](assets/ux-design.md)。有实现任务时交付实际源码及[代码交接清单](assets/frontend-code.md)。

## 从柜员操作设计状态

从实际入口走一遍查找、判断、输入、确认、提交和回查，按需取用。给出关键页面原型、线框图或现有界面标注，指明字段单位、动作可用条件、键盘焦点、提示位置及恢复操作。以 PRD 编号关联页面与接口。只改文案时可标注原控件及新旧文字。

区分加载中、空结果、业务拒绝、权限受限和网络失败。查询失败可提供重试，写入结果未知先查业务记录，避免诱导重复提交。涉及权限的界面遵守服务端约定，避免披露不可见对象。对照[客户加载失败用例](../../../fineract-backoffice-ui/e2e/client-load-error.spec.ts)检查临时提示消失后用户是否仍能理解下一步。

## 实现与核对

在已有功能目录和[自有组件](../../../fineract-backoffice-ui/src/app/ui/)中实现，按[适配层约定](../../../fineract-backoffice-ui/DOCS/ADAPTERS.md)接入接口。通过词条管理中英文，保留真实的业务语义。勿手改生成客户端。核对状态刷新、返回后重开、重复动作及读屏名称，按影响补组件测试。

在 fineract-backoffice-ui 仓按[检查清单](../../../fineract-backoffice-ui/DOCS/CI_CHECKS.md)选择构建、单测、lint、词条、可访问性与模拟浏览器验证。提供实际画面、断言或操作证据，注明模拟或真实服务。交付变更前做[变更自检](../fineract-self-check/SKILL.md)，复用时给出当前版本和原界面覆盖依据。
