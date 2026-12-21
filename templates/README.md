# 交付材料模板

每项材料保存在对应的项目技能中，工作流和人员使用同一版本。三类代码交接清单随可获取的实际源码一同交付。

| 节点 | 模板 | 完成要求 |
|---|---|---|
| 需求澄清 | [PRD（产品需求文档）](../.agents/skills/fineract-credit-rules/assets/prd.md) | 需求背景、需求目标、需求范围、用户角色、业务流程、功能需求、业务规则、异常场景、非功能需求、验收标准、需求确认。 |
| 系统设计 | [系统设计文档](../.agents/skills/fineract-system-design/assets/system-design.md) | PRD 基线、业务流程与系统边界、组件和数据流、接口契约及样例、权限与异常、非功能设计、版本兼容、并行分工与评审记录。 |
| 后端开发 | [软件设计文档](../.agents/skills/fineract-software-design/assets/software-design.md) | 模块调用关系、业务规则和边界、数据模型、读写与异常处理、权限、适用的事务与兼容策略、自测点。 |
| 后端开发 | [后端代码](../.agents/skills/fineract-software-design/assets/backend-code.md) | 后端实现和相关测试源码、固定版本、构建及自测方法和结果、联调配置、接口样本与适用的迁移步骤。 |
| 前端开发 | [UX 设计](../.agents/skills/fineract-ux-design/assets/ux-design.md) | 角色与操作流程、关键页面原型或标注、字段与交互规则、状态反馈、中文文案、异常恢复及可访问性。 |
| 前端开发 | [前端代码](../.agents/skills/fineract-ux-design/assets/frontend-code.md) | 界面、交互、接口接入、词条及测试源码，附交付版本、构建与自测结果、关键状态证据和服务端依赖。 |
| 测试开发 | [测试设计文档](../.agents/skills/fineract-test-development/assets/test-design.md) | 验收编号与用例对应表、风险范围、数据和操作、预期及断言依据、回归策略、自动化与人工划分。 |
| 测试开发 | [测试用例代码](../.agents/skills/fineract-test-development/assets/test-code.md) | 接口或端到端测试源码、数据准备与清理、断言、版本和执行命令、试跑范围、结果与未覆盖项。 |
| 联调与回归 | [测试报告](../.agents/skills/fineract-regression/assets/test-report.md) | 转测范围、前后端实装与测试版本、逐项实测证据、结果统计、缺陷及复验记录、风险、联调结论和交验建议。 |
| 业务验收 | [UAT 验收报告](../.agents/skills/fineract-uat/assets/uat-report.md) | PRD 及测试报告基线、UAT 版本与差异、分行业务场景、实际操作和结果、遗留事项、业务意见与验收决定。 |

[查看通用任务流与节点指引](../workflows/retail-credit.json)
