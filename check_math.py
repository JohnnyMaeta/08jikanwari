import re

with open("全校時間割一覧.md", "r") as f:
    lines = f.readlines()

classes = ["１年１組", "２年１組", "２年２組", "３年１組", "３年２組", 
           "４年１組", "４年２組", "５年１組", "５年２組", "６年１組", "６年２組"]

math_counts = {c: {"月":0, "火":0, "水":0, "木":0, "金":0} for c in classes}

for line in lines[4:]:
    if not line.strip() or ("|" not in line): continue
    parts = line.split("|")
    if len(parts) >= 13:
        day = parts[1].strip()
        period = parts[2].strip()
        if day not in math_counts[classes[0]]: continue
        
        for i, c in enumerate(classes):
            cell = parts[3+i].strip()
            # extract string before (
            m = re.match(r"\s*([^()\[\]]+)", cell)
            subj = m.group(1).strip() if m else cell.strip()
            
            if subj == "算":
                math_counts[c][day] += 1

errors = []
for c in classes:
    for day, count in math_counts[c].items():
        if count > 1:
            errors.append(f"{c} has {count} Math periods on {day}!")
        elif count == 0:
            errors.append(f"{c} has NO Math on {day}!")

if not errors:
    print("All classes have exactly 1 Math period per day!")
else:
    for e in errors:
        print(e)
