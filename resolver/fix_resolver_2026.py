#!/usr/bin/env python3
import argparse
import json
import math
from collections import Counter
from pathlib import Path


def resolve_path(value, base):
    path = Path(value).expanduser()
    if not path.is_absolute():
        path = base / path
    return path.resolve()


def main():
    script_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="生成 2026 SMUPC Resolver 事件流")
    parser.add_argument("--config", default=str(script_dir / "args_2026.json"), help="配置文件路径")
    parser.add_argument("--input", help="原始 event feed 路径，覆盖配置文件")
    parser.add_argument("--output", help="输出 event feed 路径，覆盖配置文件")
    args = parser.parse_args()

    config_path = Path(args.config).expanduser().resolve()
    with config_path.open(encoding="utf-8") as f:
        config = json.load(f)

    config_dir = config_path.parent
    raw_event_feed_path = (
        resolve_path(args.input, Path.cwd())
        if args.input
        else resolve_path(config["raw-event-feed"], config_dir)
    )
    new_event_feed_path = (
        resolve_path(args.output, Path.cwd())
        if args.output
        else resolve_path(config["new-event-feed"], config_dir)
    )
    skip = set(config.get("skip", []))

    with raw_event_feed_path.open(encoding="utf-8") as f:
        raw_event_feed = [json.loads(line) for line in f if line.strip()]

    language_ids = {row["id"] for row in raw_event_feed if row.get("type") == "languages"}
    language_aliases = {"cc": "cpp", "py": "python3"}

    new_event_feed = []
    unofficial = []
    official_teams_count = {}
    submissions_dict = {}
    judgements_dict = {}
    invalid_language_ids = set()

    for row in raw_event_feed:
        row_type = row.get("type")
        if row_type == "state":
            state_data = row["data"]
            if state_data.get("finalized") and not state_data.get("end_of_updates"):
                state_data["end_of_updates"] = state_data["finalized"]
            new_event_feed.append(row)
            continue

        if row_type in ["judgement-types", "languages", "contest", "problems"]:
            new_event_feed.append(row)
            continue

        if row_type == "teams":
            data = row["data"]
            display_name = data.get("display_name") or data.get("name") or data["id"]
            if display_name in skip:
                continue

            if "（打星）" in display_name:
                data["group_ids"] = ["observers"]
                unofficial.append(row["id"])
            else:
                data["group_ids"] = ["participants"]
                official_teams_count[row["id"]] = {"solved": 0, "penalty": 0}

            data["photo"] = []
            data.pop("logo", None)
            new_event_feed.append(row)
            continue

        if row_type == "groups":
            continue

        if row_type == "organizations":
            row["data"]["logo"] = []
            new_event_feed.append(row)
            continue

        if row_type == "judgements":
            judgements_dict[row["data"]["submission_id"]] = row["data"]["judgement_type_id"]
            new_event_feed.append(row)
            continue

        if row_type == "submissions":
            language_id = row["data"].get("language_id")
            if language_id not in language_ids:
                mapped_language_id = language_aliases.get(language_id)
                if mapped_language_id in language_ids:
                    row["data"]["language_id"] = mapped_language_id
                else:
                    invalid_language_ids.add(language_id)
            new_event_feed.append(row)
            hh, mm, ss = row["data"]["contest_time"].split(":")
            ss = ss.split(".")[0]
            timestamp = int(hh) * 3600 + int(mm) * 60 + int(ss)
            key = f"{row['data']['team_id']},{row['data']['problem_id']}"
            submissions_dict.setdefault(key, []).append({
                "submission_id": row["id"],
                "timestamp": timestamp,
            })
            continue

    if invalid_language_ids:
        raise ValueError("以下提交语言未在 languages 中声明：" + "、".join(sorted(map(str, invalid_language_ids))))

    for submission_key, submission_values in submissions_dict.items():
        team_id, _ = submission_key.split(",")
        if team_id not in official_teams_count:
            continue

        for submission in sorted(submission_values, key=lambda item: item["timestamp"]):
            judgement = judgements_dict[submission["submission_id"]]
            if judgement == "AC":
                official_teams_count[team_id]["solved"] += 1
                official_teams_count[team_id]["penalty"] += submission["timestamp"]
                break
            if judgement in ["CE", "SE", "IGN", "IGNORE", "UNKNOWN"]:
                continue
            official_teams_count[team_id]["penalty"] += 20 * 60

    ranked_official = sorted(
        official_teams_count.items(),
        key=lambda item: (-item[1]["solved"], item[1]["penalty"]),
    )
    passing_count = sum(1 for _, data in ranked_official if data["solved"] > 0)
    gold_count = math.ceil(passing_count * 0.10)
    silver_count = gold_count * 2
    bronze_count = gold_count * 3

    gold_medalist = []
    silver_medalist = []
    bronze_medalist = []
    honorable_mention = []

    for team_id, rank_data in ranked_official:
        if rank_data["solved"] > 0 and len(gold_medalist) < gold_count:
            gold_medalist.append(team_id)
        elif rank_data["solved"] > 0 and len(silver_medalist) < silver_count:
            silver_medalist.append(team_id)
        elif rank_data["solved"] > 0 and len(bronze_medalist) < bronze_count:
            bronze_medalist.append(team_id)
        else:
            honorable_mention.append(team_id)

    new_event_feed.extend([
        {
            "type": "groups",
            "id": "participants",
            "data": {"id": "participants", "name": "正式队伍"},
            "token": "t20",
        },
        {
            "type": "groups",
            "id": "observers",
            "data": {"id": "observers", "name": "打星队伍"},
            "token": "t21",
        },
    ])

    awards = [
        ("gold-medal", gold_medalist, "Gold Medalist", "cdB01"),
        ("silver-medal", silver_medalist, "Silver Medalist", "cdB02"),
        ("bronze-medal", bronze_medalist, "Bronze Medalist", "cdB03"),
        ("honorable-mention", honorable_mention, "Honorable Mention", "cdB04"),
        ("unofficial", unofficial, "Unofficial Award", "cdB05"),
    ]
    for award_id, team_ids, citation, token in awards:
        new_event_feed.append({
            "type": "awards",
            "id": award_id,
            "data": {
                "id": award_id,
                "team_ids": team_ids,
                "citation": citation,
                "parameters": {},
            },
            "token": token,
        })

    Path(new_event_feed_path).parent.mkdir(parents=True, exist_ok=True)
    with open(new_event_feed_path, "w", encoding="utf-8") as f:
        for row in new_event_feed:
            f.write(json.dumps(row, ensure_ascii=False))
            f.write("\n")

    room_counts = Counter()
    for row in new_event_feed:
        if row.get("type") == "teams":
            account = row["data"].get("display_name", "")
            if account.startswith("26smupc-"):
                room_counts[account.split("-")[1]] += 1

    print(f"已生成：{new_event_feed_path}")
    print(f"正式队伍：{len(official_teams_count)}，打星队伍：{len(unofficial)}")
    print(f"正式通过人数：{passing_count}")
    print(f"金牌：{len(gold_medalist)}，银牌：{len(silver_medalist)}，铜牌：{len(bronze_medalist)}")
    organization_count = sum(1 for row in new_event_feed if row.get("type") == "organizations")
    print(f"组织：{organization_count}")
    if room_counts:
        print("考场人数：" + "，".join(f"{room}={room_counts[room]}" for room in sorted(room_counts)))


if __name__ == "__main__":
    main()
