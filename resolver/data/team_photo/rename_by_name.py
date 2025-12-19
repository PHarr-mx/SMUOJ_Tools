#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
将当前目录下的图片重命名为“姓名.原扩展名”。
示例：何宣学_202430809228.jpeg -> 何宣学.jpeg
如果目标文件已存在，会自动追加序号避免覆盖：姓名_1.ext、姓名_2.ext ...
"""

from pathlib import Path


def main() -> None:
    base_dir = Path(__file__).parent
    for path in base_dir.iterdir():
        if not path.is_file():
            continue
        name_part = path.stem.split("_")[0]  # 取下划线前的姓名
        new_name = f"{name_part}{path.suffix}"
        target = base_dir / new_name

        # 避免同名覆盖，必要时添加序号
        if target.exists() and target != path:
            idx = 1
            while True:
                candidate = base_dir / f"{name_part}_{idx}{path.suffix}"
                if not candidate.exists():
                    target = candidate
                    break
                idx += 1

        if target == path:
            continue

        print(f"{path.name} -> {target.name}")
        path.rename(target)


if __name__ == "__main__":
    main()

