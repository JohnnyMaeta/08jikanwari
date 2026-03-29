import csv
import re

INPUT_TIMETABLE = '/Users/iemoto/Desktop/Antigravity/時間割/全校時間割一覧.csv'
INPUT_GUIDANCE = '/Users/iemoto/Desktop/Antigravity/時間割/生徒指導主任配置表.csv'
OUTPUT_TIMETABLE = '/Users/iemoto/Desktop/Antigravity/時間割/全校時間割一覧.csv'

# ---- 学級名のマッピング ----
# ヘッダーの学級名
HEADER_CLASSES = ['１年１組','２年１組','２年２組','３年１組','３年２組','４年１組','４年２組','５年１組','５年２組','６年１組','６年２組']

# 配置表の「学級」→ ヘッダー列名のリストに変換
def resolve_classes(class_name):
    """配置表の学級名を全校時間割の列名リストに変換する"""
    mapping = {
        '１年': ['１年１組'],
        '２年': ['２年１組', '２年２組'],
        '３年': ['３年１組', '３年２組'],
        '４年': ['４年１組', '４年２組'],
        '５年': ['５年１組', '５年２組'],
        '６年': ['６年１組', '６年２組'],
        '１年１組': ['１年１組'],
        '２年１組': ['２年１組'],
        '２年２組': ['２年２組'],
        '３年１組': ['３年１組'],
        '３年２組': ['３年２組'],
        '４年１組': ['４年１組'],
        '４年２組': ['４年２組'],
        '５年１組': ['５年１組'],
        '５年２組': ['５年２組'],
        '６年１組': ['６年１組'],
        '６年２組': ['６年２組'],
    }
    return mapping.get(class_name.strip(), [])

# 教科名の略称マッピング（配置表の正式名→全校時間割の略称）
SUBJECT_MAP = {
    '算数': '算',
    '合体': '合体',
    '外国語': '外',
    '体': '体',
    '体育': '体',
    '国語': '国',
    '社会': '社',
    '理科': '理',
    '音楽': '音',
    '図画工作': '図',
    '家庭': '家',
    '道徳': '道',
    '総合': '総',
    '学級活動': '学',
    '書写': '書',
    '生活科': '生',
}

# ---- 配置表を読み込む ----
guidance_entries = []
with open(INPUT_GUIDANCE, mode='r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        day = row['曜日'].strip()
        period = row['校時'].strip()
        class_name = row['学級'].strip()
        subject = row['科目'].strip()
        role = row['立場'].strip() if row['立場'] else ''
        
        if not class_name:
            continue
        
        # 立場が空の場合はT1とみなす
        if not role:
            role = 'T1'
        
        classes = resolve_classes(class_name)
        for cls in classes:
            guidance_entries.append({
                'day': day,
                'period': period,
                'class': cls,
                'subject': subject,
                'role': role,
            })

print("=== 配置表エントリ ===")
for e in guidance_entries:
    print(f"  {e['day']} {e['period']}校時 {e['class']} {e['subject']} ({e['role']})")

# ---- 全校時間割を読み込む ----
with open(INPUT_TIMETABLE, mode='r', encoding='utf-8') as f:
    reader = csv.reader(f)
    header = next(reader)
    rows = []
    for row in reader:
        if any(cell.strip() for cell in row):
            rows.append(row)

# 列インデックスのマッピング
col_index = {}
for i, h in enumerate(header):
    col_index[h.strip()] = i

print(f"\n=== ヘッダー ===")
print(header)

# ---- T2情報をまず除去（既存の[T2:...]を削除してクリーンにする）----
for row in rows:
    for i in range(2, len(row)):
        row[i] = re.sub(r'\[T2:.*?\]', '', row[i])

# ---- 配置表のエントリーを反映 ----
changes = []
for entry in guidance_entries:
    day = entry['day']
    period = entry['period']
    cls = entry['class']
    subject = entry['subject']
    role = entry['role']
    
    # 対応する科目略称
    subj_abbr = SUBJECT_MAP.get(subject, subject)
    
    # 対応する行を探す
    target_row = None
    for row in rows:
        if row[0].strip() == day and row[1].strip() == period:
            target_row = row
            break
    
    if target_row is None:
        print(f"  [WARNING] 行が見つかりません: {day} {period}校時")
        continue
    
    # 対応する列を探す
    if cls not in col_index:
        print(f"  [WARNING] 列が見つかりません: {cls}")
        continue
    
    ci = col_index[cls]
    current_value = target_row[ci].strip()
    
    if role == 'T1':
        # T1: 指導者を「生徒指導主任」に設定
        # 現在のセルから教科名を抽出
        # まず、セルに既に生徒指導主任が入っているか確認
        if '生徒指導主任' in current_value:
            new_value = current_value  # 既に反映済み
        else:
            # 教科(担任名) → 教科(生徒指導主任) に変更
            new_value = f"{subj_abbr}(生徒指導主任)"
        
        if current_value != new_value:
            changes.append(f"  T1: {day} {period}校時 {cls}: '{current_value}' → '{new_value}'")
            target_row[ci] = new_value
    
    elif role == 'T2':
        # T2: 末尾に[T2:生徒指導主任]を付加
        if '[T2:生徒指導主任]' not in current_value:
            new_value = f"{current_value}[T2:生徒指導主任]"
            changes.append(f"  T2: {day} {period}校時 {cls}: '{current_value}' → '{new_value}'")
            target_row[ci] = new_value

print(f"\n=== 変更内容 ({len(changes)}件) ===")
for c in changes:
    print(c)

# ---- 全校時間割を書き出す ----
with open(OUTPUT_TIMETABLE, mode='w', encoding='utf-8', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(header)
    writer.writerows(rows)
    # 元の末尾の空行
    writer.writerow([])

print(f"\n全校時間割を更新しました: {OUTPUT_TIMETABLE}")
