import re

with open("全校時間割一覧.md", "r") as f:
    lines = f.readlines()

targets = [("月", "2"), ("火", "4"), ("水", "2"), ("木", "2"), ("金", "3")]

for day, period in targets:
    for line in lines[4:]:
        if line.startswith(f"| {day} | {period} |"):
            print(f"{day} {period}:")
            # Check for Akitaya or 生徒指導主任
            parts = line.split("|")
            for c_i, pt in enumerate(parts[3:14]):
                if "秋田谷" in pt or "生徒指導主任" in pt:
                    classes = ["１年１組", "２年１組", "２年２組", "３年１組", "３年２組", 
                               "４年１組", "４年２組", "５年１組", "５年２組", "６年１組", "６年２組"]
                    print(f"  Busy in {classes[c_i]}: {pt.strip()}")
