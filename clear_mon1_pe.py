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

# Swap Mon 1 and Wed 5 for 3-1
set_c("月", "1", "３年１組", "総(３年１組担任)")
set_c("水", "5", "３年１組", "体(生徒指導主任)")

# Swap Mon 1 and Wed 5 for 3-2
set_c("月", "1", "３年２組", "外(太田)")
set_c("水", "5", "３年２組", "体(生徒指導主任)")

with open("全校時間割一覧.md", "w") as f:
    f.writelines(lines)
