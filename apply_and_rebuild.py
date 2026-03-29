import re

with open("全校時間割一覧.md", "r") as f:
    text_lines = f.readlines()

def update_cell(day, period, class_idx, new_val):
    for i, line in enumerate(text_lines):
        if line.startswith(f"| {day} | {period} |"):
            parts = line.split("|")
            
            # class_idx: １年１組=3, ... ２年２組=5, ... ４年２組=9, ５年１組=10, ５年２組=11
            # let's map class to index:
            # １年１組=3, ２年１組=4, ２年２組=5, ３年１組=6, ３年２組=7, ４年１組=8, ４年２組=9, ５年１組=10, ５年２組=11, ６年１組=12, ６年２組=13
            
            parts[class_idx] = f" {new_val} "
            text_lines[i] = "|".join(parts)

updates = [
    # 2-2 (idx=5)
    ("火", "3", 5, "図(板谷)"),
    ("木", "4", 5, "図(板谷)"),
    
    # 4-2 (idx=9)
    ("月", "1", 9, "国(４年２組担任)"),
    ("月", "3", 9, "算(４年２組担任)[T2:板谷]"),
    ("火", "3", 9, "総(４年２組担任)"),
    ("水", "3", 9, "算(４年２組担任)[T2:板谷]"),
    ("水", "4", 9, "算(４年２組担任)[T2:板谷]"),
    ("木", "3", 9, "算(４年２組担任)[T2:板谷]"),
    ("木", "4", 9, "道(４年２組担任)"),
    ("金", "2", 9, "算(４年２組担任)[T2:板谷]"),

    # 5-1 (idx=10)
    ("月", "2", 10, "算(５年１組担任)[T2:習熟度・板谷]"),
    ("火", "4", 10, "算(５年１組担任)[T2:習熟度・板谷]"),
    ("火", "5", 10, "国(５年１組担任)"),
    ("水", "1", 10, "総(５年１組担任)"),
    ("水", "2", 10, "算(５年１組担任)[T2:習熟度・板谷]"),
    ("木", "2", 10, "算(５年１組担任)[T2:習熟度・板谷]"),
    ("木", "5", 10, "社(５年１組担任)"),
    ("金", "1", 10, "学(５年１組担任)"),
    ("金", "3", 10, "算(５年１組担任)[T2:習熟度・板谷]"),

    # 5-2 (idx=11)
    ("月", "2", 11, "算(５年２組担任)[T2:習熟度・板谷]"),
    ("月", "5", 11, "社(５年２組担任)"),
    ("火", "4", 11, "算(５年２組担任)[T2:習熟度・板谷]"),
    ("水", "2", 11, "算(５年２組担任)[T2:習熟度・板谷]"),
    ("水", "4", 11, "総(５年２組担任)"),
    ("水", "5", 11, "理(理科専科)"),
    ("木", "2", 11, "算(５年２組担任)[T2:習熟度・板谷]"),
    ("木", "3", 11, "外(外国語専科１)"),
    ("金", "3", 11, "算(５年２組担任)[T2:習熟度・板谷]"),
]

for d, p, i, val in updates:
    update_cell(d, p, i, val)

with open("全校時間割一覧.md", "w") as f:
    f.writelines(text_lines)

# Now rebuild the CSV perfectly from the Markdown file so it remains the source of truth
import csv
with open("全校時間割一覧.md", "r") as f:
    lines = f.readlines()

classes = ["１年１組", "２年１組", "２年２組", "３年１組", "３年２組", 
           "４年１組", "４年２組", "５年１組", "５年２組", "６年１組", "６年２組"]

out_rows = []
for line in lines[4:]: # skip headers
    if not line.strip(): continue
    parts = [p.strip() for p in line.split("|")]
    if len(parts) < 14: continue
    day, period = parts[1], parts[2]
    if not day: continue
    
    for c_i, c_name in enumerate(classes):
        cell = parts[3 + c_i]
        if not cell: continue
        
        # parse the cell
        # format: 科目(T1)[T2:xxx・yyy] (支援員X)
        subj = cell.split("(")[0] if cell else ""
        t1 = ""
        if "(" in cell:
            t1 = cell.split("(")[1].split(")")[0]
            
        t2_str = ""
        if "[T2:" in cell:
            t2_str = cell.split("[T2:")[1].split("]")[0]
            
        support1 = "支援員１" if "支援員１" in cell else ""
        support2 = "支援員２" if "支援員２" in cell else ""
        
        out_rows.append([day, period, c_name, subj, t1, t2_str.replace("・", ","), support1, support2])

with open("全校時間割一覧.csv", "w") as f:
    writer = csv.writer(f)
    writer.writerow(["曜日","校時","学級","教科","T1","T2","支援員１","支援員２"])
    for r in out_rows:
        writer.writerow(r)
        
print("Updated successfully.")
