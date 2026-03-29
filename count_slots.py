import csv
with open("秋田谷_配置表.csv", "r") as f:
    reader = csv.reader(f)
    next(reader)
    slots = set()
    for row in reader:
        if row and row[0] and row[1]:
            slots.add(f"{row[0]}_{row[1]}")
print(f"Unique Periods: {len(slots)}")
print(sorted(list(slots)))
