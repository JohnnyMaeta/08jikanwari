import csv

with open("全校時間割一覧.md", "r") as f:
    lines = f.readlines()

print("Tuesday PE classes:")
for line in lines[4:]:
    if not line.strip(): continue
    parts = [p.strip() for p in line.split("|")]
    if len(parts) < 14: continue
    day, period = parts[1], parts[2]
    
    if day == "火":
        classes = ["１年１組", "２年１組", "２年２組", "３年１組", "３年２組", "４年１組", "４年２組", "５年１組", "５年２組", "６年１組", "６年２組"]
        for c_i, c_name in enumerate(classes):
            cell = parts[3 + c_i]
            if "体" in cell:
                print(f"Period {period}: {c_name} -> {cell}")
