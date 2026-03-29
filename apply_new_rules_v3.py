import re

with open("全校時間割一覧.md", "r") as f:
    lines = f.readlines()

def update_cell(day, period, class_name, new_val):
    classes = ["曜日", "校時", "１年１組", "２年１組", "２年２組", "３年１組", "３年２組", 
               "４年１組", "４年２組", "５年１組", "５年２組", "６年１組", "６年２組"]
    idx = classes.index(class_name)
    
    for i, line in enumerate(lines):
        if line.startswith(f"| {day} | {period} |"):
            parts = line.split("|")
            parts[idx+1] = f" {new_val} "
            lines[i] = "|".join(parts)

# 6-1 moves PE to Tue 4 (from Tue 5)
update_cell("火", "4", "６年１組", "体(６年１組担任)")
update_cell("火", "5", "６年１組", "家(６年１組担任)")

# 6-2 moves PE to Tue 2 (from Tue 3)
update_cell("火", "2", "６年２組", "体(６年２組担任)")
update_cell("火", "3", "６年２組", "算(６年２組担任)")

# Fake 2nd grade PE cleanup on Tue 5
update_cell("火", "5", "２年１組", "国(２年１組担任)")
update_cell("火", "5", "２年２組", "国(２年２組担任)")

with open("全校時間割一覧.md", "w") as f:
    f.writelines(lines)
    
# Update CSV!
import build_csv # Wait, rebuild_csv.py is easier to run via shell
