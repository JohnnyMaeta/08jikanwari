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
        
print("CSV Rebuilt successfully.")
