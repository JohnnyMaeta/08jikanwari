import csv
import re

BASE_DIR = '/Users/iemoto/Desktop/Antigravity/時間割/'
TIMETABLE = BASE_DIR + '全校時間割一覧.csv'

with open(TIMETABLE, mode='r', encoding='utf-8') as f:
    reader = csv.reader(f)
    header = next(reader)
    data = [r for r in reader if any(r)]

col_51 = header.index('５年１組')
print(f"Checking ５年１組 (Index {col_51})")

for row in data:
    day = row[0]
    period = row[1]
    cell = row[col_51]
    subj = re.split(r'\(|\[', cell)[0]
    if subj == '算':
        print(f"  {day} {period}校時: {cell}")
