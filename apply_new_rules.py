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
            parts[idx] = f" {new_val} "
            lines[i] = "|".join(parts)
            
# 1. Foreign Language updates and resulting swaps for Tue, Thu
# 6-1
update_cell("火", "1", "６年１組", "国(６年１組担任)")
update_cell("火", "3", "６年１組", "外(外国語専科１)")
update_cell("火", "5", "６年１組", "体(６年１組担任)")

# 6-2
update_cell("火", "1", "６年２組", "国(６年２組担任)")
update_cell("火", "3", "６年２組", "体(６年２組担任)")
update_cell("火", "4", "６年２組", "外(外国語専科１)")
update_cell("火", "6", "６年２組", "社(６年２組担任)")
update_cell("木", "3", "６年２組", "体(６年２組担任)")

# 5-1
update_cell("火", "3", "５年１組", "合体(５年１組担任)")
update_cell("火", "6", "５年１組", "理(理科専科)")

# 5-2
update_cell("火", "3", "５年２組", "合体(５年２組担任)")
update_cell("火", "5", "５年２組", "外(外国語専科１)")
update_cell("火", "6", "５年２組", "外(外国語専科１)")
update_cell("木", "3", "５年２組", "道(５年２組担任)")

# 2. Cleanup Akitaya's phantom T2 appearances in 6-1 and 6-2 Math ONLY
for i in range(len(lines)):
    if "| ６年１組 |" in lines[i]: continue # Skip header
    parts = lines[i].split("|")
    if len(parts) > 13:
        parts[12] = parts[12].replace("算(６年１組担任)[T2:秋田谷]", "算(６年１組担任)")
        parts[13] = parts[13].replace("算(６年２組担任)[T2:秋田谷]", "算(６年２組担任)")
        # also fix phantom '合体' and '体' Akitaya mappings that might linger in 6-1/6-2
        parts[12] = parts[12].replace("合体(生徒指導主任)", "体(６年１組担任)")
        parts[13] = parts[13].replace("合体(生徒指導主任)", "体(６年２組担任)")
        parts[12] = parts[12].replace("体(生徒指導主任)", "体(６年１組担任)")
        parts[13] = parts[13].replace("体(生徒指導主任)", "体(６年２組担任)")
        lines[i] = "|".join(parts)

with open("全校時間割一覧.md", "w") as f:
    f.writelines(lines)
