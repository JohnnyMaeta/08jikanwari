import csv

classes = ["１年１組", "２年１組", "２年２組", "３年１組", "３年２組", 
           "４年１組", "４年２組", "５年１組", "５年２組", "６年１組", "６年２組"]
days = ["月", "火", "水", "木", "金"]
periods = ["1", "2", "3", "4", "5", "6"]

def format_cell(subject, teachers):
    if subject == "／" or not subject:
        return ""
    if not teachers:
        return subject
    parts = teachers.split("・")
    t1 = parts[0]
    t2_list = []
    support = ""
    for p in parts[1:]:
        if p in ["支援員１", "支援員２"]:
            support += f" ({p})"
        else:
            t2_list.append(p)
    
    t2_str = f"[T2:{'・'.join(t2_list)}]" if t2_list else ""
    return f"{subject}({t1}){t2_str}{support}"

all_data = {}
for c in classes:
    with open(f"{c}時間割.csv", "r") as f:
        reader = csv.reader(f)
        next(reader)
        for row in reader:
            if len(row) >= 4 and row[0]:
                day, period, subject, teacher = row[0], row[1], row[2], row[3]
                all_data[(day, period, c)] = (subject, teacher)

md_lines = [
    "# 全校時間割一覧 (公式)",
    "",
    "| 曜日 | 校時 | " + " | ".join(classes) + " |",
    "| --- | --- | " + " | ".join(["---"] * len(classes)) + " |"
]

for d in days:
    for p in periods:
        row_str = f"| {d} | {p} |"
        for c in classes:
            subj, teacher = all_data.get((d, p, c), ("", ""))
            row_str += f" {format_cell(subj, teacher)} |"
        md_lines.append(row_str)

with open("全校時間割一覧.md", "w") as f:
    f.write("\n".join(md_lines) + "\n")
