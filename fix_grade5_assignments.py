import csv
import re

BASE_DIR = '/Users/iemoto/Desktop/Antigravity/時間割/'
TIMETABLE = BASE_DIR + '全校時間割一覧.csv'
GUIDANCE = BASE_DIR + '生徒指導主任配置表.csv'
CLASS_FILES = {
    '５年１組': BASE_DIR + '５年１組時間割.csv',
    '５年２組': BASE_DIR + '５年２組時間割.csv',
}

SUBJECT_MAP = {
    '算数': '算', '合体': '合体', '外国語': '外', '体育': '体', '体': '体',
    '国語': '国', '社会': '社', '理科': '理', '音楽': '音', '図画工作': '図',
    '家庭': '家', '道徳': '道', '総合': '総', '学級活動': '学', '書写': '書',
    '生活科': '生',
}

# 1. 全校時間割を読み込む
with open(TIMETABLE, mode='r', encoding='utf-8') as f:
    reader = csv.reader(f)
    header = next(reader)
    all_rows = [r for r in reader if any(r)]

col_idx = {h.strip(): i for i, h in enumerate(header)}

# 2. 5年生の個別CSVを全校時間割に上書き (すべてのセルのクリーンアップを含む)
for class_name, filepath in CLASS_FILES.items():
    ci = col_idx[class_name]
    class_data = {}
    with open(filepath, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            day = row['曜日'].strip()
            period = row['校時'].strip()
            subject = row['教科'].strip()
            teacher = row['指導者'].strip()
            
            if subject == '／' or not subject:
                val = ""
            elif not teacher:
                val = subject
            else:
                val = f"{subject}({teacher})"
            class_data[(day, period)] = val
            
    for row in all_rows:
        day, period = row[0], row[1]
        if (day, period) in class_data:
            row[ci] = class_data[(day, period)]

# 3. 配置表を読み込む
guidance_rows = []
with open(GUIDANCE, mode='r', encoding='utf-8') as f:
    guidance_rows = list(csv.DictReader(f))

# 配置表に基づく更新処理
def resolve_classes(name):
    mapping = {
        '１年': ['１年１組'],
        '２年': ['２年１組', '２年２組'],
        '３年': ['３年１組', '３年２組'],
        '４年': ['４年１組', '４年２組'],
        '５年': ['５年１組', '５年２組'],
        '６年': ['６年１組', '６年２組'],
    }
    for key in mapping:
        if name == key: # Exactly matches '1年', '2年', etc.
            return mapping[key]
    return [name]

for g in guidance_rows:
    day = g['曜日'].strip()
    period = g['校時'].strip()
    class_input = g['学級'].strip()
    subj_name = g['科目'].strip()
    role = g['立場'].strip() or 'T1'
    
    if not day or not class_input: continue
    
    subj_abbr = SUBJECT_MAP.get(subj_name, subj_name)
    target_classes = resolve_classes(class_input)
    
    for cls in target_classes:
        if cls not in col_idx: continue
        ci = col_idx[cls]
        
        for row in all_rows:
            if row[0] == day and row[1] == period:
                current = row[ci]
                
                # T1配置の場合: 強制上書き
                if role == 'T1':
                    row[ci] = f"{subj_abbr}(生徒指導主任)"
                
                # T2配置の場合
                elif role == 'T2':
                    # すでにカッコ書きがある場合 (例: 国(5-1担任))
                    match = re.match(r'^(.*?)\((.*?)\)', current)
                    if match:
                        orig_subj = match.group(1)
                        orig_teacher = re.sub(r'\[T2:.*?\]', '', match.group(2))
                        # 配置表の科目と時間割の科目が一致しているか、
                        # または時間割側が空でない限り、T2情報を付加
                        # ここでは「配置表の科目をその時間の主科目に強制する」というこれまでの挙動を維持
                        row[ci] = f"{subj_abbr}({orig_teacher})[T2:生徒指導主任]"
                    elif current:
                        # 担任名のみ、または教科のみの場合
                        row[ci] = f"{subj_abbr}({current})[T2:生徒指導主任]"
                    else:
                        # セルが空の場合
                        row[ci] = f"{subj_abbr}[T2:生徒指導主任]"

# 4. 書き出し
with open(TIMETABLE, mode='w', encoding='utf-8', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(header)
    writer.writerows(all_rows)
    writer.writerow([])
