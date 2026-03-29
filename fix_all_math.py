import re

with open("全校時間割一覧.md", "r") as f:
    lines = f.readlines()

classes = ["曜日", "校時", "１年１組", "２年１組", "２年２組", "３年１組", "３年２組", 
           "４年１組", "４年２組", "５年１組", "５年２組", "６年１組", "６年２組"]

def set_c(day, period, cls, val):
    idx = classes.index(cls)
    for i, line in enumerate(lines):
        if line.startswith(f"| {day} | {period} |"):
            parts = line.split("|")
            parts[idx] = f" {val} "
            lines[i] = "|".join(parts)

# 1-1 Fix
set_c("月", "2", "１年１組", "国(１年担任)[T2:笹]")
set_c("水", "2", "１年１組", "国(１年担任)[T2:笹]")
set_c("木", "2", "１年１組", "国(１年担任)[T2:笹]")
set_c("金", "2", "１年１組", "国(１年担任)[T2:笹]")
set_c("火", "1", "１年１組", "算(１年担任)")

# 2-2 Fix
set_c("月", "4", "２年２組", "国(２年２組担任)")

# 4-1 Fix
# Tue 5 算 -> Thu 3
# Thu 3 道 -> Tue 5
set_c("木", "3", "４年１組", "算(４年１組担任)[T2:秋田谷]")
set_c("火", "5", "４年１組", "道(４年１組担任)")

# Wed 5 算 -> Fri 1
# Fri 1 国 -> Wed 5
set_c("金", "1", "４年１組", "算(４年１組担任)[T2:秋田谷]")
set_c("水", "5", "４年１組", "国(４年１組担任)")

with open("全校時間割一覧.md", "w") as f:
    f.writelines(lines)
