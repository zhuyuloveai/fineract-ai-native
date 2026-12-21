---
name: fineract-software-design
description: 细化 Fineract Java 服务的软件设计，按系统契约定位和实现业务逻辑、数据访问与测试，交接后端代码。用于服务内部设计、实现或既有实现复用核对。
metadata:
  title: 软件设计与后端实现
  example: 客户检索新增机构范围过滤，明确数据访问边界、分页行为、拒绝路径和可复现的服务测试。
---

# 软件设计与后端实现

先对齐 PRD、系统设计与[后端开发规范](../../../fineract/CONTRIBUTING.md)。只要求设计时交付[软件设计](assets/software-design.md)，明确哪些行为仍是预期。实施时再按[代码交接清单](assets/backend-code.md)组织可取得的源码与验证证据。

## 从真实入口追踪

从[业务域](../../../fineract/.agents/teams/blueprint.yaml)找到资源入口和已有测试。例如客户业务从 [ClientsApiResource](../../../fineract/fineract-provider/src/main/java/org/apache/fineract/portfolio/client/api/ClientsApiResource.java) 追到对应读服务或写命令。按相邻实现核实真实调用关系，记录模块、类、方法与数据变化，避免从类名推测规则。

- 查询类检查机构范围、权限、过滤与排序的先后、分页总数、空结果及敏感字段。后端负责访问控制，页面隐藏只能证明呈现。
- 写命令区分校验、待复核与生效。按风险说明事务起止、重复请求、并发更新、金额精度、业务日期、失败后的持久状态和事件。涉及数据迁移时说明旧版本兼容与恢复限制。
- 接口行为变更先标注受影响的使用方和验收项。与系统约定冲突时提出修订依据，同步契约后再据此判断实现是否正确。

## 实现与自测

在实际负责模块实现并补充定向单元或组件测试。用边界和反例证明判定起作用，写入后从独立查询验证预期与不变项。按对应模块运行构建与检查，涉及真实后端按[集成测试说明](../../../fineract/integration-tests/README.md)选用隔离样本。记录真实命令、版本、状态与失败位置。未执行项写明原因。

将设计决策映射到固定版本的源码及相关测试，复用已有实现时定位原代码和适用范围。交付变更前使用[变更自检](../fineract-self-check/SKILL.md)。保留使用方需要的接口样本和联调条件。
