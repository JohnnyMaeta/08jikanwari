from collections import defaultdict

# Let's write a script to formulate the full logic and check conflicts.
import re

with open("全校時間割一覧.md", "r") as f:
    lines = f.readlines()

classes = ["曜日", "校時", "１年１組", "２年１組", "２年２組", "３年１組", "３年２組", 
           "４年１組", "４年２組", "５年１組", "５年２組", "６年１組", "６年２組"]

def get_c(day, period, cls):
    for line in lines:
        if line.startswith(f"| {day} | {period} |"):
            idx = classes.index(cls)
            return line.split("|")[idx].strip()
    return ""

def set_c(day, period, cls, val):
    idx = classes.index(cls)
    for i, line in enumerate(lines):
        if line.startswith(f"| {day} | {period} |"):
            parts = line.split("|")
            parts[idx] = f" {val} "
            lines[i] = "|".join(parts)

# 1. 4-2 Math Tue fix
# Move 4-2 Tue 2 外 to Tue 3
# Move 4-2 Tue 3 総 to Wed 4
# Set 4-2 Tue 2 to 算(４年２組担任)[T2:板谷・太田]
set_c("火", "3", "４年２組", "外(太田)[T2:ALT]")
set_c("火", "2", "４年２組", "算(４年２組担任)[T2:板谷・太田]")

# 2. 4-2 Math Thu fix
# Move 4-1 Thu 3 図(太田) to Thu 2
# Move 4-1 Thu 2 道 to Thu 3
set_c("木", "2", "４年１組", "図(太田)")
set_c("木", "3", "４年１組", "道(４年１組担任)")
# Move 4-2 Thu 3 道 to Wed 4
set_c("木", "3", "４年２組", "算(４年２組担任)[T2:板谷・太田]")

# Wait, we need to overwrite the Wed 4 Math for 4-2! 
# We had 4-2 Wed 4 Math which we moved. Wed 4 becomes 総 (from Tue 3) or 道 (from Thu 3)?
# Let's put 総(４年２組担任) on Wed 4. Where does 道 go?
# Let's just put something that isn't Math.
# What existed on Tue 3: 総. Thu 3: 道. Wed 4: 算.
# We need to fill Tue 3, Thu 3, Wed 4 with (外, 算, 総, 道).
# We used 外 on Tue 3. We used 算 on Thu 3.
# So we have 道 left over to go to Wed 4.
set_c("水", "4", "４年２組", "道(４年２組担任)")

with open("全校時間割一覧.md", "w") as f:
    f.writelines(lines)
