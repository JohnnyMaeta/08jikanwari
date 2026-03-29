import csv, re

# Read Gym Usage
with open("全校時間割一覧.md", "r") as f:
    lines = f.readlines()
classes = ["１年１組", "２年１組", "２年２組", "３年１組", "３年２組", 
           "４年１組", "４年２組", "５年１組", "５年２組", "６年１組", "６年２組"]

gym_usage = {}
for line in lines[4:]:
    if not line.strip(): continue
    parts = [p.strip() for p in line.split("|")]
    if len(parts) < 14: continue
    day, period = parts[1], parts[2]
    if not day: continue
    
    key = f"{day}_{period}"
    gym_usage[key] = []
    
    for c_i, c_name in enumerate(classes):
        cell = parts[3 + c_i]
        short_name = c_name.replace("年", "-").replace("組", "")
        # If PE
        if "体" in cell or "合体" in cell:
            gym_usage[key].append(short_name)

# Update the Markdown file
with open("特別教室等割り当て表.md", "r") as f:
    table_lines = f.readlines()

for i, line in enumerate(table_lines):
    if line.strip().startswith("|") and not "体育館" in line and not "---" in line:
        parts = line.split("|")
        # Ensure we have enough columns and find day/period
        if len(parts) >= 8:
            # Day logic because of blank days on row 2,3,4 etc
            raw_day = parts[1].strip()
            raw_period = parts[2].strip()
            
            # extract **月** -> 月
            if "**" in raw_day:
                day_clean = raw_day.replace("**", "").strip()
                current_day = day_clean
            elif raw_day == "":
                pass # Use last current_day
            else:
                current_day = raw_day.strip()
            
            key = f"{current_day}_{raw_period}"
            # Overwrite Gym column (index 3)
            gym_str = ", ".join(gym_usage.get(key, []))
            if not gym_str: gym_str = "—"
            parts[3] = f" {gym_str} "
            table_lines[i] = "|".join(parts)

with open("特別教室等割り当て表.md", "w") as f:
    f.writelines(table_lines)
