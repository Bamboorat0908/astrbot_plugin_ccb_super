#!/usr/bin/env python3
"""ccb 日报导出脚本（可选）。

插件内的 `ccbtoday` 指令已经能直接输出同样的日报；本脚本用于「定时任务 /
crontab 落盘」场景：读取 ccb_log.json，生成一份纯文本日报。

示例：
    python3 scripts/ccb_daily_report.py --group 1077203318
    python3 scripts/ccb_daily_report.py --hours 24 --out /tmp/ccb_daily.txt
"""

import argparse
import json
import os
import time

DEFAULT_LOG = "data/plugin_data/astrbot_plugin_ccb_super/ccb_log.json"
DEFAULT_NICK = "data/plugin_data/astrbot_plugin_ccb_super/nick_cache.json"


def load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def build_report(logs, group_id, hours, nick_cache):
    since = time.time() - hours * 3600
    rows = [
        e for e in logs
        if isinstance(e, dict)
        and e.get("timestamp", 0) >= since
        and (not group_id or str(e.get("group", "")) == str(group_id))
    ]
    if not rows:
        return "今日暂无 ccb 记录喵～"

    def nick(uid):
        return str(nick_cache.get(str(uid)) or uid)

    def rank(key, top=3):
        stat = {}
        for e in rows:
            k = e.get(key)
            if k is None:
                continue
            stat[k] = stat.get(k, 0) + 1
        return sorted(stat.items(), key=lambda x: x[1], reverse=True)[:top]

    total_vol = sum(float(e.get("vol", 0) or 0) for e in rows)
    total_dur = sum(float(e.get("duration", 0) or 0) for e in rows)
    medals = ["🥇", "🥈", "🥉"]

    lines = [
        f"📊 ccb 日报（最近 {hours} 小时）",
        "━━━━━━━━━━━━━━━",
        f"🔞 共 {len(rows)} 次ccb",
        f"💦 累计注入 {total_vol:.2f}ml",
        f"⏱️ 总时长 {total_dur:.1f}min",
        "━━━━━━━━━━━━━━━",
    ]

    lines.append("🏆 发出最多")
    for i, (uid, cnt) in enumerate(rank("executor"), 1):
        lines.append(f"  {medals[i - 1]} {nick(uid)} — {cnt}次")

    lines.append("🎯 被ccb最多")
    for i, (uid, cnt) in enumerate(rank("target"), 1):
        lines.append(f"  {medals[i - 1]} {nick(uid)} — {cnt}次")

    vol_stat = {}
    for e in rows:
        t = e.get("target")
        if t is not None:
            vol_stat[t] = vol_stat.get(t, 0) + float(e.get("vol", 0) or 0)
    lines.append("💧 被注入最多")
    for i, (uid, vol) in enumerate(sorted(vol_stat.items(), key=lambda x: x[1], reverse=True)[:3], 1):
        lines.append(f"  {medals[i - 1]} {nick(uid)} — {vol:.2f}ml")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="导出 ccb 日报")
    parser.add_argument("--log", default=DEFAULT_LOG, help="ccb_log.json 路径")
    parser.add_argument("--nick-cache", default=DEFAULT_NICK, help="昵称缓存路径")
    parser.add_argument("--group", default="", help="群号，留空则统计全部群")
    parser.add_argument("--hours", type=int, default=24, help="统计最近多少小时")
    parser.add_argument("--out", default="", help="输出文件路径，留空只打印")
    args = parser.parse_args()

    if not os.path.exists(args.log):
        raise SystemExit(f"日志文件不存在: {args.log}（请先在插件配置中开启 is_log）")

    logs = load_json(args.log, [])
    nick_cache = load_json(args.nick_cache, {})
    report = build_report(logs, args.group, args.hours, nick_cache)
    print(report)

    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"\n✅ 已写入 {args.out}")


if __name__ == "__main__":
    main()
