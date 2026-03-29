import re

with open("全校時間割一覧.md", "r") as f:
    text = f.read()

# Restore Akitaya as T2 for 4-1 Math
# Targets for 4-1 Math (confirmed from 4-1 CSV): 月4, 火3, 火5, 水3, 水5
# We look for the cell in the 4-1 column (index 8 in the split list)

lines = text.split('\n')
classes = ["曜日", "校時", "１年１組", "２年１組", "２年２組", "３年１組", "３年２組", 
           "４年１組", "４年２組", "５年１組", "５年２組", "６年１組", "６年２組"]

def update_val(day, period, val):
    global lines
    for i, line in enumerate(lines):
        if line.startswith(f"| {day} | {period} |"):
            parts = line.split("|")
            if len(parts) > 8:
                cell = parts[8].strip()
                if "算(４年１組担任)" in cell and "[T2:秋田谷]" not in cell:
                    parts[8] = f" {cell}[T2:秋田谷] "
                    lines[i] = "|".join(parts)

update_val("月", "4", "")
update_val("火", "3", "")
update_val("火", "5", "")
update_val("水", "3", "")
update_val("水", "5", "")

with open("全校時間割一覧.md", "w") as f:
    f.write('\n'.join(lines))

# Also restore rule entry in Hensei Rules
with open("編成ルール.md", "r") as f:
    h_text = f.read()

if "4年1組の算数：週5コマ（T2）" not in h_text:
    h_text = h_text.replace("    - 4年生の体育：1組単独（週2コマ）、2組単独（週2コマ）、合同（週1コマ）の計5コマ（T1）",
                            "    - 4年生の体育：1組単独（週2コマ）、2組単独（週2コマ）、合同（週1コマ）の計5コマ（T1）\n    - 4年1組の算数：週5コマ（T2）")

if "・4年1組 算数：週5コマ (T2)" not in h_text:
    h_text = h_text.replace("・4年生 体育：週5コマ (1組単独2、2組単独2、合同1 / T1) |",
                            "・4年生 体育：週5コマ (1組単独2、2組単独2、合同1 / T1)<br>・4年1組 算数：週5コマ (T2) |")

with open("編成ルール.md", "w") as f:
    f.write(h_text)
