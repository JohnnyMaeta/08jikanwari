import re

with open("全校時間割一覧.md", "r") as f:
    lines = f.readlines()

classes = ["１年１組", "２年１組", "２年２組", "３年１組", "３年２組", 
           "４年１組", "４年２組", "５年１組", "５年２組", "６年１組", "６年２組"]

def set_c(day, period, cls, val):
    idx = classes.index(cls) + 3
    for i, line in enumerate(lines):
        if line.startswith(f"| {day} | {period} |"):
            parts = line.split("|")
            if len(parts) > idx:
                parts[idx] = f" {val} "
                lines[i] = "|".join(parts)

set_c("水", "5", "３年２組", "合外(外国語専科１)[T2:太田]")

with open("全校時間割一覧.md", "w") as f:
    f.writelines(lines)
