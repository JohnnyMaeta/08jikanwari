import csv

with open("全校時間割一覧.md", "r") as f:
    text = f.read()

# Fix 6th grade T2:秋田谷 mistakes
text = text.replace("算(６年１組担任)[T2:秋田谷]", "算(６年１組担任)")
text = text.replace("算(６年２組担任)[T2:秋田谷]", "算(６年２組担任)")
text = text.replace("体(生徒指導主任)", "体(６年２組担任)") # In case any leftover exists for 6-2

# Also fix the Tuesday 6-1, 6-2 replacements directly just in case my markdown is out of sync from the CSVs.
# I already updated the CSVs, I will just rebuild the markdown from the pristine CSVs I just updated!
