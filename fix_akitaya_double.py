import re

with open("全校時間割一覧.md", "r") as f:
    lines = f.readlines()

# 4-1 Mon 1 was: 算(４年１組担任)[T2:秋田谷]
# 4-1 Mon 4 was: 理(理科専科) (支援員２)
# We swap them!

for i, line in enumerate(lines):
    if line.startswith("| 月 | 1 |"):
        parts = line.split("|")
        parts[8] = " 理(理科専科) (支援員２) "
        lines[i] = "|".join(parts)
    elif line.startswith("| 月 | 4 |"):
        parts = line.split("|")
        parts[8] = " 算(４年１組担任)[T2:秋田谷] "
        lines[i] = "|".join(parts)

with open("全校時間割一覧.md", "w") as f:
    f.writelines(lines)
