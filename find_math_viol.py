import re
from collections import defaultdict

with open("全校時間割一覧.md", "r") as f:
    lines = f.readlines()

classes = ["１年１組", "２年１組", "２年２組", "３年１組", "３年２組", 
           "４年１組", "４年２組", "５年１組", "５年２組", "６年１組", "６年２組"]

schedules = {c: defaultdict(dict) for c in classes}

for line in lines[4:]:
    if not line.strip() or "|" not in line: continue
    parts = line.split("|")
    if len(parts) >= 13:
        day = parts[1].strip()
        period = parts[2].strip()
        if not day: continue
        
        for i, c in enumerate(classes):
            cell = parts[3+i].strip()
            # extract string before (
            m = re.match(r"\s*([^()\[\]]+)", cell)
            subj = m.group(1).strip() if m else cell.strip()
            if subj:
                schedules[c][day][period] = subj

for c in classes:
    math_days = []
    missing_days = []
    
    for day in ["月", "火", "水", "木", "金"]:
        count = list(schedules[c][day].values()).count("算")
        if count > 1:
            periods = [p for p, s in schedules[c][day].items() if s == "算"]
            print(f"{c} has {count} Math periods on {day} {periods}")
        elif count == 0:
            print(f"{c} has NO Math on {day}")
