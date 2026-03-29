import re

with open("編成ルール.md", "r") as f:
    text = f.read()

# Fix the duplicate line mistake
text = text.replace("    - 4年生の体育：1組単独（週2コマ）、2組単独（週2コマ）、合同（週1コマ）の計5コマ（T1）\n    - 4年生の体育：1組単独（週2コマ）、2組単独（週2コマ）、合同（週1コマ）の計5コマ（T1）", "    - 4年生の体育：1組単独（週2コマ）、2組単独（週2コマ）、合同（週1コマ）の計5コマ（T1）")

with open("編成ルール.md", "w") as f:
    f.write(text)

with open("全校時間割一覧.md", "r") as f:
    lines = f.readlines()

for i in range(len(lines)):
    lines[i] = lines[i].replace("算(４年１組担任)[T2:秋田谷]", "算(４年１組担任)")

with open("全校時間割一覧.md", "w") as f:
    f.writelines(lines)
