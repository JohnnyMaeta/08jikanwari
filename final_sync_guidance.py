import csv
import re

BASE_DIR = '/Users/iemoto/Desktop/Antigravity/時間割/'
TIMETABLE = BASE_DIR + '全校時間割一覧.csv'
GUIDANCE = BASE_DIR + '生徒指導主任配置表.csv'

# 教科名のマッピング
SUBJECT_MAP = {
    '算数': '算', '合体': '合体', '外国語': '外', '体育': '体', '体': '体',
    '国語': '国', '社会': '社', '理科': '理', '音楽': '音', '図画工作': '図',
    '家庭': '家', '道徳': '道', '総合': '総', '学級活動': '学', '書写': '書',
    '生活科': '生',
}

def resolve_classes(name):
    mapping = {
        '１年': ['１年１組'], '２年': ['２年１組', '２年２組'], '３年': ['３年１組', '３年２組'],
        '４年': ['４年１組', '４年２組'], '５年': ['５年１組', '５年２組'], '６年': ['６年１組', '６年２組'],
    }
    return mapping.get(name[:2], [name])

# 1. 配置表の読み込み
guidance = []
with open(GUIDANCE, mode='r', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        if not row['曜日'] or not row['学級']: continue
        for cls in resolve_classes(row['学級']):
            guidance.append({
                'day': row['曜日'], 'period': row['校時'], 'class': cls,
                'subject': SUBJECT_MAP.get(row['科目'], row['科目']),
                'role': row['立場'] if row['立場'] else 'T1'
            })

# 2. 全校時間割の更新
with open(TIMETABLE, mode='r', encoding='utf-8') as f:
    reader = csv.reader(f)
    header = next(reader)
    rows = [r for r in reader if any(r)]

col_idx = {h: i for i, h in enumerate(header)}

for entry in guidance:
    ci = col_idx.get(entry['class'])
    if ci is None: continue
    
    for row in rows:
        if row[0] == entry['day'] and row[1] == entry['period']:
            current = row[ci]
            subj = entry['subject']
            
            if entry['role'] == 'T1':
                row[ci] = f"{subj}(生徒指導主任)"
            else:
                # T2の場合、既存の(担任)を維持しつつ[T2:...]を付加
                # もし教科が違う場合は配置表を優先し、既存の(指導者)を抽出して再構成
                match = re.match(r'^(.*?)\((.*?)\)', current)
                if match:
                    # 既に[T2:]がある場合は除去してから付加
                    teacher = re.sub(r'\[T2:.*?\]', '', match.group(2))
                    row[ci] = f"{subj}({teacher})[T2:生徒指導主任]"
                else:
                    # 指導者情報がない場合は新規作成
                    row[ci] = f"{subj}[T2:生徒指導主任]"

# 3. 書き出し
with open(TIMETABLE, mode='w', encoding='utf-8', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(header)
    writer.writerows(rows)
