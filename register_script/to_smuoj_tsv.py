#!/usr/bin/env python3
import argparse
import json

DEFAULT_GROUP = "2026newbie"

# 专业白名单，如有新专业请手动添加
MAJORS = [
    "计算机科学与技术",
    "软件工程",
    "物联网工程",
    "人工智能",
    "网络空间安全",
    "信息与计算科学",
]

# 常见简称 -> 全称，可按需增删
ABBREVIATIONS = {
    "软工": "软件工程",
    "计科": "计算机科学与技术",
    "网安": "网络空间安全",
    "物联": "物联网工程",
    "信计": "信息与计算科学",
}


def normalize_school(raw):
    """返回 ('专业 班级', None) 或 (None, 错误原因)"""
    compact = "".join(raw.replace("\u3000", " ").split())
    if compact.endswith("班"):
        compact = compact[:-1]
    for cand in sorted(MAJORS + list(ABBREVIATIONS), key=len, reverse=True):
        if compact.startswith(cand):
            major = ABBREVIATIONS.get(cand, cand)
            class_no = compact[len(cand):]
            break
    else:
        return None, f"无法识别专业: {raw!r}"
    if not class_no:
        return None, f"缺少班级号: {raw!r}"
    if not class_no.isdigit() or len(class_no) != 4:
        return None, f"班级号应为4位数字: {raw!r}"
    return f"{major} {class_no}", None


def main():
    parser = argparse.ArgumentParser(description="将用户数据转换为 SMUOJ 导入用 TSV（TAB 分隔），班级不规范或字段缺失的行会被过滤")
    parser.add_argument("input", help="输入文件，每行 TAB 分隔：邮箱 用户名 密码 显示名 学号 班级")
    parser.add_argument("output", help="输出 TSV 文件")
    parser.add_argument("--group", default=DEFAULT_GROUP, help="用户 group，默认 %(default)s")
    args = parser.parse_args()

    rows, rejected = [], []
    with open(args.input, encoding="utf-8") as f:
        for lineno, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if not line.strip():
                continue
            cols = [c.strip() for c in line.split("\t")]
            if len(cols) < 6:
                rejected.append((lineno, line, "列数不足6列"))
                continue
            email, username, password, display, student_id, school = cols[:6]
            if not email or not username or not password:
                rejected.append((lineno, line, "邮箱/用户名/密码不能为空"))
                continue
            normalized, err = normalize_school(school)
            if err:
                rejected.append((lineno, line, err))
                continue
            info = {"group": args.group, "studentId": student_id, "school": normalized}
            rows.append(f"{email}\t{username}\t{password}\t{display}\t{json.dumps(info, ensure_ascii=False, separators=(',', ':'))}")

    with open(args.output, "w", encoding="utf-8") as f:
        f.write("\n".join(rows) + ("\n" if rows else ""))

    if rejected:
        reject_path = args.output + ".rejected.txt"
        with open(reject_path, "w", encoding="utf-8") as f:
            for lineno, line, reason in rejected:
                f.write(f"{lineno}\t{reason}\t{line}\n")

    print(f"共写入 {len(rows)} 条用户记录到 {args.output}")
    if rejected:
        print(f"过滤掉 {len(rejected)} 条问题记录，见 {args.output}.rejected.txt")


if __name__ == "__main__":
    main()
