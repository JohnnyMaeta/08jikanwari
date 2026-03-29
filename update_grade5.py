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

# 1. 全校時間割の読み込み
with open(TIMETABLE, mode='r', encoding='utf-8') as f:
    reader = csv.reader(f)
    header = next(reader)
    all_rows = [r for r in reader if any(r)]

col_idx = {h.strip(): i for i, h in enumerate(header)}

# 2. 5年生の個別CSVを全校時間割に上書き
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

# 3. 配置表の再適用 (T2タグの付与)
def resolve_classes(name):
    mapping = {
        '１年': ['１年１組'],
        '２年': ['２年１組', '２年２組'],
        '３年': ['３年１組', '３年２組'],
        '４年': ['４年１組', '４年２組'],
        '５年': ['５年１組', '５年２組'],
        '６年': ['６年１組', '６年２組'],
    }
    # 学級名そのもの or 学年プレフィックスによる展開
    for key in mapping:
        if name.startswith(key):
            return mapping[key]
    return [name]

with open(GUIDANCE, mode='r', encoding='utf-8') as f:
    guidance_entries = list(csv.DictReader(f))

for g in guidance_entries:
    day = g['曜日'].strip()
    period = g['校時'].strip()
    class_input = g['学級'].strip()
    subj_name = g['科目'].strip()
    role = g['立場'].strip() if g['立場'] else 'T1'
    
    if not day or not class_input: continue
    
    subj_abbr = SUBJECT_MAP.get(subj_name, subj_name)
    target_classes = resolve_classes(class_input)
    
    for cls in target_classes:
        if cls not in col_idx: continue
        ci = col_idx[cls]
        
        for row in all_rows:
            if row[0] == day and row[1] == period:
                current = row[ci]
                if role == 'T1':
                    row[ci] = f"{subj_abbr}(生徒指導主任)"
                else:
                    # T2: タグを付帯。教科が既存のものと異なる場合、配置表を優先するか時間割を優先するか？
                    # 「AIが処理しやすい形」を目指すため、配置表の教科(subj_abbr)を主、時間割の指導者を括弧内に置く
                    match = re.match(r'^(.*?)\((.*?)\)', current)
                    if match:
                        orig_subj = match.group(1)
                        teacher = re.sub(r'\[T2:.*?\]', '', match.group(2))
                        # 注意：配置表の科目(subj_abbr)と時間割の教科(orig_subj)が一致していることが望ましい
                        # 一致しない場合は配置表を優先して上書き再構成する
                        row[ci] = f"{subj_abbr}({teacher})[T2:生徒指導主任]"
                    elif current:
                        # 括弧がない場合は単純に付加
                        row[ci] = f"{subj_abbr}({current})[T2:生徒指導主任]"
                    else:
                        # 授業設定がない箇所にT2が指定されている場合
                        row[ci] = f"{subj_abbr}[T2:生徒指導主任]"
                break

# 4. 保存
with open(TIMETABLE, mode='w', encoding='utf-8', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(header)
    writer.writerows(all_rows)
    writer.writerow([])
