import json
import os
import shutil
import random
path = "args.json"

def main():
    # 读取配置与 event feed 时指定 UTF-8
    with open(path, 'r', encoding='utf-8') as f:
        args = json.load(f)

    raw_event_feed_path = args["raw-event-feed"]
    new_event_feed_path = args["new-event-feed"]
    gold_count = args["awards"]["Gold Medalist"]
    silver_count = args["awards"]["Silver Medalist"]
    bronze_count = args["awards"]["Bronze Medalist"]
    university = args["university"]
    raw_org_path = args["raw_org_path"]
    new_org_path = args["new_org_path"]
    team_photo_path = args["team_photo_path"]
    random_photo_path = args["random_photo_path"]
    new_team_photo_path = args["new_team_photo_path"]
    contest_photo = args["contest_photo"]
    raw_contest_photo = args["raw_contest_photo"]
    skip = args["skip"]

    os.makedirs(os.path.dirname(contest_photo), exist_ok=True)
    shutil.copy(raw_contest_photo, contest_photo)
    
    team_photo_list = os.listdir(team_photo_path)
    random_photo_list = os.listdir(random_photo_path)
    team_photo_dict = {}
    for team_photo in team_photo_list:
        team_photo_dict[team_photo.split(".")[0]] = team_photo

    org_photo_list = os.listdir(raw_org_path)
    for org_photo in org_photo_list:
        new_path = os.path.join(new_org_path, org_photo.split(".")[0])
        os.makedirs(new_path, exist_ok=True)
        shutil.copy(
            os.path.join(raw_org_path, org_photo),
            os.path.join(new_path, "logo."+org_photo.split(".")[-1])
        )


    with open(raw_event_feed_path, 'r', encoding='utf-8') as f:
        raw_event_feed = [json.loads(line) for line in f if line.strip()]

    new_event_feed = []
    hhh = set()
    unofficial = []
    unofficial_str = "（打星）"
    official_teams_count = {}

    submissions_dict = {}
    judgements_dict = {}

    for row in raw_event_feed:
        if row["type"] in ["judgement-types", "state", "languages", "contest", "problems"]:
            new_event_feed.append(row)
            continue
        if row["type"] == "teams":
            display_name = row["data"]["display_name"]
            if display_name in skip:
                continue
            if unofficial_str in display_name:
                row["data"]["group_ids"] = ["observers"]
                unofficial.append(row["id"])
            else:
                row["data"]["group_ids"] = ["participants"]
                official_teams_count[row["id"]] = {
                    "solved": 0,
                    "penalty": 0,
                }
            # org
            row["data"]["organization_id"] = "smu"
            for university_name, students in university.items():
                if display_name in students:
                    row["data"]["organization_id"] = university_name
                    break
            # photo
            photo_path = os.path.join(new_team_photo_path, row["id"])
            os.makedirs(photo_path, exist_ok=True)
            if display_name in team_photo_dict.keys():
                shutil.copy(
                    os.path.join(team_photo_path, team_photo_dict[display_name]),
                    os.path.join(photo_path, "photo."+team_photo_dict[display_name].split(".")[-1])
                )
            else:
                photo_name = random.choice(random_photo_list)
                shutil.copy(
                    os.path.join(random_photo_path, photo_name),
                    os.path.join(photo_path, "photo."+photo_name.split(".")[-1])
                )

            row["data"]["photo"] = []
            row["data"]["logo"] = []
            new_event_feed.append(row)
            continue
        if row["type"] in ["groups", "organizations"]:
            continue
        if row["type"] == "judgements": # 评测结果，不要修改
            judgements_dict[row["data"]["submission_id"]] = row["data"]["judgement_type_id"]
            new_event_feed.append(row)
            continue
        if row["type"] == "submissions": # 提交记录，不要修改
            new_event_feed.append(row)
            hh, mm, ss = row["data"]["contest_time"].split(":")
            ss = ss.split(".")[0]
            timestamp = int(hh) * 3600 + int(mm) * 60 + int(ss)
            submissions_dict.setdefault(f"{row['data']['team_id']},{row['data']['problem_id']}", []).append({
                "submission_id": row["id"],
                "timestamp": timestamp,
            })
            continue
        hhh.add(row["type"])


    for submission_key, submission_value in submissions_dict.items():
        team_id, problem_id = submission_key.split(",")
        if team_id not in official_teams_count.keys():
            continue
        ac, penatly = 0, 0
        # sort 返回 None，需要使用 sorted 获取新列表
        submission_values = sorted(submission_value, key=lambda x: x["timestamp"])
        for submission in submission_values:
            if judgements_dict[submission["submission_id"]] == "AC":
                ac = 1
                penatly += submission["timestamp"]
                break
            if judgements_dict[submission["submission_id"]] in ["CE", "SE", "IGN", "UNKNOWN"]:
                continue
            penatly += 20 * 60
        if ac == 0:
            continue
        official_teams_count[team_id]["solved"] += 1
        official_teams_count[team_id]["penalty"] += penatly

    official_teams_count = sorted(official_teams_count.items(), key = lambda x: (-x[1]["solved"], x[1]["penalty"]))

    # groups
    new_event_feed.append({
        "type": "groups",
        "id": "participants",
        "data": {
            "id": "participants",
            "name": "正式队伍"
        },
        "token": "t20"
    })
    new_event_feed.append({
        "type": "groups",
        "id": "observers",
        "data": {
            "id": "observers",
            "name": "打星队伍"
        },
        "token": "t21"
    })
    # organizations
    new_event_feed.append({
        "type": "organizations",
        "id": "smu",
        "data": {
            "id": "smu",
            "name": "西南民族大学",
            "formal_name": "西南民族大学",
            "logo": [] # 64x64
        },
        "token": "t21"
    })
    new_event_feed.append({
        "type": "organizations",
        "id": "abtu",
        "data": {
            "id": "abtu",
            "name": "阿坝师范学院",
            "formal_name": "阿坝师范学院",
            "logo": [] # 64x64
        },
        "token": "t22"
    })
    new_event_feed.append({
        "type": "organizations",
        "id": "cnu",
        "data": {
            "id": "cnu",
            "name": "成都东软学院",
            "formal_name": "成都东软学院",
            "logo": [] # 64x64
        },
        "token": "t23"
    })
    gold_medalist = []
    silver_medalist = []
    bronze_medalist = []
    honorable_mention = []
    
    for team_id, rank_data in official_teams_count:
        if gold_count > 0:
            gold_medalist.append(team_id)
            gold_count -= 1
            continue
        if silver_count > 0:
            silver_medalist.append(team_id)
            silver_count -= 1
            continue
        if bronze_count > 0:
            bronze_medalist.append(team_id)
            bronze_count -= 1
            continue
        honorable_mention.append(team_id)


    new_event_feed.append({
        "type": "awards",
        "id": "gold-medal",
        "data": {
            "id": "gold-medal",
            "team_ids": gold_medalist,
            "citation": "Gold Medalist",
            "parameters": {}
        },
        "token": "cdB01"
    })
    new_event_feed.append({
        "type": "awards",
        "id": "silver-medal",
        "data": {
            "id": "silver-medal",
            "team_ids": silver_medalist,
            "citation": "Silver Medalist",
            "parameters": {}
        },
        "token": "cdB02"
    })
    new_event_feed.append({
        "type": "awards",
        "id": "bronze-medal",
        "data": {
            "id": "bronze-medal",
            "team_ids": bronze_medalist,
            "citation": "Bronze Medalist",
            "parameters": {}
        },
        "token": "cdB03"
    })
    new_event_feed.append({
        "type": "awards",
        "id": "honorable-mention",
        "data": {
            "id": "honorable-mention",
            "team_ids": honorable_mention,
            "citation": "Honorable Mention",
            "parameters": {}
        },
        "token": "cdB04"
    })
    new_event_feed.append({
        "type": "awards",
        "id": "unofficial",
        "data": {
            "id": "unofficial",
            "team_ids": unofficial,
            "citation": "Unofficial Award",
            "parameters": {}
        },
        "token": "cdB05"
    })

    # 按 UTF-8 写回 ndjson，保留中文
    os.makedirs(os.path.dirname(new_event_feed_path), exist_ok=True)
    with open(new_event_feed_path, 'w', encoding='utf-8') as f:
        for row in new_event_feed:
            f.write(json.dumps(row, ensure_ascii=False))
            f.write("\n")

if __name__ == "__main__":
    main()