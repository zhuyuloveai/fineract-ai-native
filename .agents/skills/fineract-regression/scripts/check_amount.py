"""Offline checks for approved-amount revisions on one partially disbursed loan."""
import argparse
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_fields(items):
    data = {}
    for key, value in items:
        require(key not in data, "JSON 含重复字段")
        data[key] = value
    return data


def amount(value):
    require(type(value) in (int, Decimal), "金额须为 JSON 数字")
    value = Decimal(value)
    require(value.is_finite() and value >= 0, "金额无效")
    return value


def snapshot(path):
    raw = json.loads(path.read_text(encoding="utf-8"), parse_float=Decimal,
                     object_pairs_hook=unique_fields)
    loan = raw["loan"]
    labels = (raw["environment"], raw["tenant"], loan["currency"]["code"])
    require(all(isinstance(v, str) and v.strip() for v in labels), "缺少环境、租户或币种")
    require(type(loan["id"]) is int and loan["id"] > 0, "贷款编号无效")
    return (labels, loan["id"]), amount(loan["approvedPrincipal"]), amount(loan["summary"]["principalDisbursed"])


def main():
    parser = argparse.ArgumentParser(description="离线比对同笔贷款的批准总额和已放本金")
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--target", metavar="AMOUNT")
    mode.add_argument("--unchanged", action="store_true")
    args = parser.parse_args()
    try:
        require(not args.before.samefile(args.after), "请提供两份独立的查询结果")
        ref, original, paid = snapshot(args.before)
        other, actual, new_paid = snapshot(args.after)
        require(ref == other, "环境、租户、币种或贷款编号不一致")
        expected = original if args.unchanged else amount(Decimal(args.target))
        require(args.unchanged or expected > 0, "目标批准总额须为正")
    except (KeyError, TypeError, OSError, InvalidOperation, json.JSONDecodeError, UnicodeError):
        parser.error("无法读取有效的贷款快照或目标金额，请核对输入格式和必填字段")
    except ValueError as error:
        parser.error(str(error))
    problems = []
    if expected != actual:
        problems.append("批准总额与预期不符")
    if paid != new_paid:
        problems.append("已放本金发生变化")
    if problems:
        print("，".join(problems))
        return 1
    print("批准总额和已放本金符合预期。交易、历史和命令结果需另行核对。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
