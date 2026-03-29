import re
import csv

out_rows = []

days = ["月", "火", "水", "木", "金"]

with open("全校時間割一覧.md", "r") as f:
    lines = f.readlines()

classes = ["1-1", "2-1", "2-2", "3-1", "3-2", "4-1", "4-2", "5-1", "5-2", "6-1", "6-2"]
real_classes = ["１年１組", "２年１組", "２年２組", "３年１組", "３年２組", "４年１組", "４年２組", "５年１組", "５年２組", "６年１組", "６年２組"]

for day in days:
    for period in range(1, 7):
        p_str = str(period)
        
        for line in lines:
            if line.startswith(f"| {day} | {p_str} |"):
                parts = line.split("|")[3:-1]
                for i, part in enumerate(parts):
                    if "秋田谷" in part or "生徒指導主任" in part:
                        m = re.match(r"\s*([^()\[\]]+)", part)
                        subj = m.group(1).strip() if m else part.strip()
                        
                        role = "T1"
                        if "T2:" in part and ("秋田谷" in part or "生徒指導主任" in part):
                            if "習熟度" in part:
                                if "５年" in real_classes[i]:
                                    role = "T4"
                                else:
                                    role = "T3"
                            else:
                                role = "T2"
                                
                        c_name = real_classes[i]
                        out_rows.append([day, p_str, c_name, subj, role])

with open("秋田谷_配置表.csv", "w") as f:
    writer = csv.writer(f)
    writer.writerow(["曜日", "校時", "学級", "科目", "立場"])
    for r in out_rows:
        writer.writerow(r)
        
print("秋田谷_配置表.csv regenerated with T4.")
