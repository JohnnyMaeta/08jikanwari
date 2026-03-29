import re

with open("全校時間割一覧.md", "r") as f:
    text = f.read()

# Replace any occurrence of [T2:外国語専科１・XXX] or [T2:XXX・外国語専科１] or [T2:外国語専科１]
text = text.replace("[T2:外国語専科１・笹]", "[T2:笹]")
text = text.replace("[T2:笹・外国語専科１]", "[T2:笹]")
text = text.replace("[T2:外国語専科１]", "")

# Also, if there's any subject where 外国語専科１ is the T1 but it's not "外", we should revert it to homeroom teacher.
# Wait, let's search for "外国語専科１" in the text to see what remains.
lines = text.split('\n')
for line in lines:
    if "外国語専科１" in line:
        print(line)

with open("全校時間割一覧.md", "w") as f:
    f.write(text)
