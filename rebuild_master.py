import csv
from glob import glob

classes = ["１年１組", "２年１組", "２年２組", "３年１組", "３年２組", 
           "４年１組", "４年２組", "５年１組", "５年２組", "６年１組", "６年２組"]

days = ["月", "火", "水", "木", "金"]
periods = ["1", "2", "3", "4", "5", "6"]

all_data = {}
for c in classes:
    with open(f"{c}時間割.csv", "r") as f:
        reader = csv.reader(f)
        next(reader)
        for row in reader:
            if len(row) >= 4 and row[0]:
                day, period, subject, teacher = row[0], row[1], row[2], row[3]
                all_data[(day, period, c)] = (subject, teacher)

# rebuild list
with open("全校時間割一覧.csv", "w") as f:
    writer = csv.writer(f)
    writer.writerow(["曜日","校時","学級","教科","T1","T2","支援員１","支援員２"])
    for day in days:
        for period in periods:
            for c in classes:
                cell = all_data.get((day, period, c), ("", ""))
                subj = cell[0]
                teachers = cell[1].split("・") if cell[1] else []
                t1 = teachers[0] if len(teachers) > 0 else ""
                t2 = teachers[1] if len(teachers) > 1 else ""
                t3 = teachers[2] if len(teachers) > 2 else ""
                
                # specific parsing for support staff
                support1 = "支援員１" if "支援員１" in teachers else ""
                support2 = "支援員２" if "支援員２" in teachers else ""
                
                t2_val = t2 if t2 not in ["支援員１", "支援員２"] else ""
                if t3 and t3 not in ["支援員１", "支援員２"]:
                    t2_val = f"{t2_val},{t3}".strip(",")
                
                # specific fixes for T2 which we know are actually formatted weirdly
                if t2 == "ALT" or t3 == "ALT":
                    t2_val = "ALT"
                
                # just write the raw parts out like they were or close to it
                writer.writerow([day, period, c, subj, t1, t2_val, support1, support2])

print("Done rebuilding CSV.")
