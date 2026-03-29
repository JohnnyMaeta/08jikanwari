import re

with open("全校時間割一覧.md", "r") as f:
    lines = f.readlines()

classes = ["１年１組", "２年１組", "２年２組", "３年１組", "３年２組", 
           "４年１組", "４年２組", "５年１組", "５年２組", "６年１組", "６年２組"]

def replace_roles(line):
    if not line.strip() or ("|" not in line): return line
    parts = line.split("|")
    if len(parts) < 14: return line
    
    for i in range(11): # classes column indices 3 to 13
        cell = parts[i+3]
        if "生徒指導主任" in cell:
            cell = cell.replace("生徒指導主任", "秋田谷")
        if "教務主任" in cell:
            cell = cell.replace("教務主任", "前多")
        
        if "理科専科" in cell:
            cls_name = classes[i]
            if "５年" in cls_name or "６年" in cls_name:
                cell = cell.replace("理科専科", "前多")
            else:
                cell = cell.replace("理科専科", f"{cls_name}担任")
        
        # Clean up double mentions like "理(前多) (支援員２)" if they were "理(理科専科) (支援員２)"
        # This is fine.
        parts[i+3] = cell
    
    return "|".join(parts)

new_lines = []
for line in lines:
    if line.startswith("| ") and not line.startswith("| ---"):
        new_lines.append(replace_roles(line))
    else:
        new_lines.append(line)

with open("全校時間割一覧.md", "w") as f:
    f.writelines(new_lines)
