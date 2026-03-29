import re

with open("全校時間割一覧.md", "r") as f:
    lines = f.readlines()

classes = ["１年１組", "２年１組", "２年２組", "３年１組", "３年２組", 
           "４年１組", "４年２組", "５年１組", "５年２組", "６年１組", "６年２組"]

def get_c(day, period, cls):
    idx = classes.index(cls) + 3
    for line in lines:
        if line.startswith(f"| {day} | {period} |"):
            parts = line.split("|")
            if len(parts) > idx:
                return parts[idx].strip()
    return ""

def set_c(day, period, cls, val):
    idx = classes.index(cls) + 3
    for i, line in enumerate(lines):
        if line.startswith(f"| {day} | {period} |"):
            parts = line.split("|")
            if len(parts) > idx:
                parts[idx] = f" {val} "
                lines[i] = "|".join(parts)

# --- REVERT 외 MISTAKES ---
# 1. 4-2 Tue 2/Tue 3
set_c("火", "2", "４年２組", "外(太田)[T2:ALT]")
# Put 4-2 Math on Tue 3 Instead!
set_c("火", "3", "４年２組", "算(４年２組担任)[T2:板谷・太田]")
# But wait, 2-2 had 図(板谷) on Tue 3. We move it to Tue 2!
set_c("火", "2", "２年２組", "図(板谷)")
set_c("火", "3", "２年２組", "音(２年２組担任)")

# 2. 3-2 Wed 5 to Mon 1 REVERT
set_c("水", "5", "３年２組", "外(太田)")
# Wait, Mon 1 3-2 is currently 外(太田). We will overwrite Mon 1 soon anyway.
# We also had 3-1 Wed 5 as 体 which we put there from Mon 1. Revert 3-1 Wed 5 to 総.
set_c("水", "5", "３年１組", "総(３年１組担任)")

# --- APPLY NEW BRILLIANT SWAP FOR MON 1 PE REMOVAL ---
# We want to clear Mon 1 (which currently has 3-1 総 and 3-2 外 because of my previous script, but functionally it was 体 and 体)
# We will put 3-1, 3-2 国 on Mon 1.
set_c("月", "1", "３年１組", "国(３年１組担任)")
set_c("月", "1", "３年２組", "国(３年２組担任)")

# We take 3-1, 3-2 算 (currently on Tue 2) and put them on Tue 4 (where 国 was)
set_c("火", "4", "３年１組", "算(３年１組担任)")
set_c("火", "4", "３年２組", "算(３年２組担任)")

# We put 3rd Grade Joint PE on Tue 2!
set_c("火", "2", "３年１組", "体(生徒指導主任)")
set_c("火", "2", "３年２組", "体(生徒指導主任)")

# But Tue 2 had 1-1 体. We move 1-1 体 to Wed 5!
set_c("水", "5", "１年１組", "体(１年担任)[T2:笹]")

# And 1-1 Wed 5 was 生. We move it to Tue 2!
set_c("火", "2", "１年１組", "生(１年担任)")

with open("全校時間割一覧.md", "w") as f:
    f.writelines(lines)
