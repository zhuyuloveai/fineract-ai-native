# 批准总额调整的离线核对

从相同环境与租户取得操作前、操作后的两份贷款详情查询结果，各自保留以下字段。环境名和租户别名取自实际查询上下文，使用一致的脱敏标识。不要保存鉴权信息、客户姓名或账号。示例数据只演示文件格式。

```json
{
  "environment": "SIT",
  "tenant": "demo",
  "loan": {
    "id": 2,
    "currency": {"code": "CNY"},
    "approvedPrincipal": 1000,
    "summary": {"principalDisbursed": 400}
  }
}
```

将两份文件存到仓库外，按实际路径替换下面的文件名。只选择与本次验收项相符的命令，在项目根执行。

```bash
# 预期批准总额变为 900，已放本金保持不变
python3 .agents/skills/fineract-regression/scripts/check_amount.py before.json after.json --target 900

# 预期被拒，核对批准总额和已放本金均未变化
python3 .agents/skills/fineract-regression/scripts/check_amount.py before.json refused.json --unchanged
```

返回码 0 表示两项金额符合预期，1 表示金额偏差，2 表示输入缺失、无效或不可比较。金额使用 JSON 数字，按十进制比较。缺少已放本金时保留为未核验，不代填零。

脚本只比较提供的字段，无法证明实际命令是否发出、被拒或已生效。结合请求结果、重新查询的时间、状态及变更历史作结论。调整剩余可放金额、放款、还款等动作另按各自规则核对。
