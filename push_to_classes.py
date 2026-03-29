import csv
import os

days = ["月", "火", "水", "木", "金"]

with open("全校時間割一覧.csv", "r") as f:
    r = csv.reader(f)
    rows = list(r)
    
headers = rows[0]
classes = ["１年１組", "２年１組", "２年２組", "３年１組", "３年２組", 
           "４年１組", "４年２組", "５年１組", "５年２組", "６年１組", "６年２組"]

class_data = {c: [] for c in classes}

for row in rows[1:]:
    day, period = row[0], row[1]
    cls = row[2]
    subj, t1, t2, sup1, sup2 = row[3], row[4], row[5], row[6], row[7]
    
    if not subj:
        subj = "／"
        combined_teacher = ""
    else:
        # Reconstruct instructor string
        teachers = []
        if t1: teachers.append(t1)
        if t2:
            teachers.extend([t.strip() for t in t2.split(",") if t.strip()])
        if sup1: teachers.append(sup1)
        if sup2: teachers.append(sup2)
        combined_teacher = "・".join(teachers)
        
    class_data[cls].append([day, period, subj, combined_teacher])

# Write out to individual CSVs
for c in classes:
    filename = f"{c}時間割.csv"
    with open(filename, "w") as f:
        w = csv.writer(f)
        w.writerow(["曜日", "校時", "教科", "指導者"])
        
        # ensure ordering Mon 1-6, Tue 1-6 ...
        # data is already ordered this way usually from the master csv
        # let's write exactly the array we built
        # wait, we must make sure all 6 periods exist, but the list only has what was present in master CSV.
        class_rows = class_data[c]
        # class_rows is already in order if Master CSV is in order.
        # But maybe master CSV skips periods? No, it has all days and periods 1-6.
        for r in class_rows:
            w.writerow(r)
            
print("Pushed master to individual classes.")
