import re
import csv

out_rows = []

days = ["月", "火", "水", "木", "金"]

with open("全校時間割一覧.md", "r") as f:
    lines = f.readlines()

classes = ["1-1", "2-1", "2-2", "3-1", "3-2", "4-1", "4-2", "5-1", "5-2", "6-1", "6-2"]
real_classes = ["１年１組", "２年１組", "２年２組", "３年１組", "３年２組", "４年１組", "４年２組", "５年１組", "５年２組", "６年１組", "６年２組"]

slots = set()

for day in days:
    for period in range(1, 7):
        p_str = str(period)
        for line in lines:
            if line.startswith(f"| {day} | {p_str} |"):
                parts = line.split("|")[3:-1]
                for i, part in enumerate(parts):
                    if "太田" in part:
                        slots.add(f"{day}_{p_str}")
                        c_name = real_classes[i]
                        # Extract subject
                        m = re.match(r"\s*([^()\[\]]+)", part)
                        subj = m.group(1).strip() if m else part.strip()
                        out_rows.append([day, p_str, c_name, subj, part.strip()])

print(f"Unique Periods for Ota: {len(slots)}")
for r in out_rows:
    print(r)
