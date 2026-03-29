import re

with open("全校時間割一覧.md", "r") as f:
    text = f.read()

# Add Ota as T2 to 4-2 Math
# Found 4-2 Math in index 9 (split by | index 9)
# Slots: 月3, 水3, 水4, 金2

lines = text.split('\n')
classes = ["曜日", "校時", "１年１組", "２年１組", "２年２組", "３年１組", "３年２組", 
           "４年１組", "４年２組", "５年１組", "５年２組", "６年１組", "６年２組"]

def add_ota_42_math(day, period):
    global lines
    for i, line in enumerate(lines):
        if line.startswith(f"| {day} | {period} |"):
            parts = line.split("|")
            if len(parts) > 9:
                cell = parts[9].strip()
                if "算(４年２組担任)" in cell:
                    if "[T2:" in cell:
                        # Append to existing T2
                        if "太田" not in cell:
                            parts[9] = f" {cell.replace(']', '・太田]')} "
                    else:
                        # Add new T2
                        parts[9] = f" {cell}[T2:太田] "
                lines[i] = "|".join(parts)

add_ota_42_math("月", "3")
add_ota_42_math("水", "3")
add_ota_42_math("水", "4")
add_ota_42_math("金", "2")

with open("全校時間割一覧.md", "w") as f:
    f.write('\n'.join(lines))

# Update rules
with open("編成ルール.md", "r") as f:
    h_text = f.read()

if "・4年2組 算数：週5コマ（T2）" in h_text:
    h_text = h_text.replace("・4年2組 算数：週5コマ（T2）", "・4年2組 算数：週5コマ（T2・太田もサポート）")

if "・4年2組 算数：週5コマ (T2)" in h_text:
    h_text = h_text.replace("・4年2組 算数：週5コマ (T2)", "・4年2組 算数：週5コマ (T2・太田もサポート)")

# Also check Ota's own summary line
if "・4年2組 算数：週5コマ（T2）" not in h_text and "太田" in h_text:
    # Add it to Ota's list if not there
    h_text = h_text.replace("・4年生の図工（T1） |", "・4年生の図工（T1）<br>・4年2組 算数：週5コマ（T2） |")

with open("編成ルール.md", "w") as f:
    f.write(h_text)
