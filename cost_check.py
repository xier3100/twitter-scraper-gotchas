#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Twitter Scraper 成本速算器

用途：跑 Actor 之前，先算清楚要花多少钱。
用法：
    python cost_check.py                 # 交互模式
    python cost_check.py --tier starter --items 1000
    python cost_check.py --tier free --items 10

说明：价格为 2026-12 公开信息，使用前请以 Apify Store 页面为准。
"""
import argparse

# 公开定价（2026-12），单位：美元 / 1000 items
PLANS = {
    "free": {"monthly": 0.0, "per_1k": 40.0, "run_limit": 5, "item_cap": 10, "api": False},
    "starter": {"monthly": 19.0, "per_1k": 0.40, "run_limit": None, "item_cap": None, "api": True},
    "scale": {"monthly": 199.0, "per_1k": 0.25, "run_limit": None, "item_cap": None, "api": True},
    "business": {"monthly": 999.0, "per_1k": 0.10, "run_limit": None, "item_cap": None, "api": True},
}


def calc(tier, items):
    plan = PLANS[tier]
    cost = items / 1000 * plan["per_1k"]
    lines = [
        f"档位: {tier}",
        f"请求条数: {items}",
        f"单价: ${plan['per_1k']:.2f} / 1000 items",
        f"本次调用费用: ${cost:.4f}",
    ]
    if plan["item_cap"] and items > plan["item_cap"]:
        lines.append(f"警告: 免费层每次最多 {plan['item_cap']} 条，你设的 {items} 条会被截断")
    if not plan["api"]:
        lines.append("警告: 免费层不能用 API，只能在网页控制台运行")
    if plan["run_limit"]:
        lines.append(f"提示: 免费层每月最多 {plan['run_limit']} 次运行")
    if tier != "free":
        lines.append(f"提示: 月费 ${plan['monthly']:.0f} 另计，与调用费分开")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="Twitter Scraper 成本速算器")
    ap.add_argument("--tier", choices=PLANS.keys(), help="账户档位")
    ap.add_argument("--items", type=int, help="预计获取的条数")
    args = ap.parse_args()

    tier, items = args.tier, args.items
    if not tier:
        print("可用档位: free / starter / scale / business")
        tier = input("输入档位: ").strip().lower()
        if tier not in PLANS:
            print("无效档位")
            return
    if items is None:
        raw = input("预计获取条数: ").strip()
        try:
            items = int(raw)
        except ValueError:
            print("条数必须是数字")
            return

    print()
    print(calc(tier, items))
    print()
    print("注意：按 Dataset items 收费，占位数据也算钱。")
    print("      结果出来后建议用清洗脚本过滤 noResults 项。")


if __name__ == "__main__":
    main()
