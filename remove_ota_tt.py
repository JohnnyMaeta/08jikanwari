import re

with open("全校時間割一覧.md", "r") as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    # Fix 2-2 Tue 4 Math
    if "| 火 | 4 |" in line:
        # replace [T2:太田] in the 2-2 column with nothing
        # column ２年２組 is index 5 in the table (1-indexed based on column headers)
        # ['', ' 曜日 ', ' 校時 ', ' １年１組 ', ' ２年１組 ', ' ２年２組 ', ...]
        # So index is 5. parts[5]
        parts = line.split("|")
        if "算(２年２組担任)[T2:太田]" in parts[5]:
            parts[5] = parts[5].replace("[T2:太田]", "")
            lines[i] = "|".join(parts)
            
    # Fix 3-2 Wed 5 FL
    if "| 水 | 5 |" in line:
        # ３年２組 is index 7
        parts = line.split("|")
        if "合外(外国語専科１)[T2:太田]" in parts[7]:
            parts[7] = parts[7].replace("[T2:太田]", "")
            lines[i] = "|".join(parts)

with open("全校時間割一覧.md", "w") as f:
    f.writelines(lines)
