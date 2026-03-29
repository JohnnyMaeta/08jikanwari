import csv
import re

BASE_DIR = '/Users/iemoto/Desktop/Antigravity/時間割/'
TIMETABLE = BASE_DIR + '全校時間割一覧.csv'
GUIDANCE = BASE_DIR + '生徒指導主任配置表.csv'
CLASS_FILES = {
    '４年１組': BASE_DIR + '４年１組時間割.csv',
    '４年２組': BASE_DIR + '４年２組時間割.csv',
}

# ---- 全校時間割を読み込む ----
with open(TIMETABLE, mode='r', encoding='utf-8') as f:
    reader = csv.reader(f)
    header = next(reader)
    rows = []
    for row in reader:
        rows.append(row)

# 末尾の空行を除去して作業
data_rows = [r for r in rows if any(cell.strip() for cell in r)]

# 列インデックスマッピング
col_index = {}
for i, h in enumerate(header):
    col_index[h.strip()] = i

# ---- 個別時間割を読み込んで全校時間割に反映 ----
for class_name, filepath in CLASS_FILES.items():
    ci = col_index[class_name]
    
    # 個別時間割を読み込む
    class_data = {}
    with open(filepath, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            day = row['曜日'].strip()
            period = row['校時'].strip()
            subject = row['教科'].strip()
            teacher = row['指導者'].strip() if row['指導者'] else ''
            
            if subject == '／' or not subject:
                cell_value = ''
            elif not teacher:
                cell_value = subject
            else:
                cell_value = f"{subject}({teacher})"
            
            class_data[(day, period)] = cell_value
    
    # 全校時間割の該当列を更新
    changes = []
    for row in data_rows:
        day = row[0].strip()
        period = row[1].strip()
        key = (day, period)
        
        if key in class_data:
            old_value = row[ci]
            new_value = class_data[key]
            if old_value != new_value:
                changes.append(f"  {day} {period}校時: '{old_value}' → '{new_value}'")
            row[ci] = new_value
    
    print(f"=== {class_name} の変更 ({len(changes)}件) ===")
    for c in changes:
        print(c)

# ---- 生徒指導主任のT2情報を再反映 ----
guidance_entries = []
with open(GUIDANCE, mode='r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        day = row['曜日'].strip()
        period = row['校時'].strip()
        class_name = row['学級'].strip()
        subject = row['科目'].strip()
        role = row['立場'].strip() if row['立場'] else ''
        
        if not class_name:
            continue
        if not role:
            role = 'T1'
        
        # 学年名→学級リストに展開
        class_map = {
            '４年': ['４年１組', '４年２組'],
        }
        classes = class_map.get(class_name, [class_name])
        
        for cls in classes:
            if cls in col_index and role == 'T2':
                guidance_entries.append({
                    'day': day,
                    'period': period,
                    'class': cls,
                })

# T2情報を付記（4年生の分のみ）
t2_changes = []
for entry in guidance_entries:
    day = entry['day']
    period = entry['period']
    cls = entry['class']
    ci = col_index[cls]
    
    for row in data_rows:
        if row[0].strip() == day and row[1].strip() == period:
            current = row[ci]
            if '[T2:生徒指導主任]' not in current and current:
                new_value = f"{current}[T2:生徒指導主任]"
                t2_changes.append(f"  T2: {day} {period}校時 {cls}: '{current}' → '{new_value}'")
                row[ci] = new_value
            break

if t2_changes:
    print(f"\n=== 4年生 T2再反映 ({len(t2_changes)}件) ===")
    for c in t2_changes:
        print(c)

# ---- 書き出し ----
with open(TIMETABLE, mode='w', encoding='utf-8', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(header)
    writer.writerows(data_rows)
    writer.writerow([])

print(f"\n全校時間割を更新しました: {TIMETABLE}")
