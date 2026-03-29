import re

# 1. Update master table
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

set_c("火", "5", "３年１組", "総(３年１組担任)")
set_c("水", "5", "３年１組", "合外(外国語専科１)[T2:太田]")
set_c("水", "5", "３年２組", "合外(外国語専科１)[T2:太田]")

with open("全校時間割一覧.md", "w") as f:
    f.writelines(lines)

# 2. Update rules
with open("編成ルール.md", "r") as f:
    rules = f.read()

# Update 3rd grade FL rule
rules = rules.replace("・3年生外国語活動：各クラス週1コマ", "・3年生外国語活動：合同で週1コマ（水曜5限、T1:外国語専科、T2:太田）")
rules = rules.replace("・3,4年生の外国語活動（T1）", "・4年生の外国語活動（T1）<br>・3年生の外国語活動（T2）")

if "・5,6年生の外国語（T1" in rules:
    rules = rules.replace("・5,6年生の外国語（T1", "・5,6年生の外国語（T1）、3年生の外国語活動（T1")
elif "・外国語（5、6年生）のみを担当" in rules:
    rules = rules.replace("・外国語（5、6年生）のみを担当", "・外国語（5、6年生）および3年生の外国語活動（合同・T1）を担当")

with open("編成ルール.md", "w") as f:
    f.write(rules)
