import csv
import os
import re

BASE_DIR = '/Users/iemoto/Desktop/Antigravity/時間割/'
OUTPUT_FILE = os.path.join(BASE_DIR, '全校時間割一覧.csv')

# 固定されたクラスの順番
CLASSES = [
    '１年１組', '２年１組', '２年２組', '３年１組', '３年２組',
    '４年１組', '４年２組', '５年１組', '５年２組', '６年１組', '６年２組'
]

# 曜日と校時の定義
DAYS = ['月', '火', '水', '木', '金']
PERIODS = ['1', '2', '3', '4', '5', '6']

# 教科名の略称マッピング
SUBJECT_MAP = {
    '国語': '国', '算数': '算', '社会': '社', '理科': '理',
    '生活科': '生', '音楽': '音', '図画工作': '図', '図工': '図', '家庭': '家',
    '体育': '体', '合同体育': '合体', '合体': '合体', '道徳': '道',
    '外国語活動': '外', '外国語': '外', '総合的な学習の時間': '総',
    '総合': '総', '学級活動': '学', '書写': '書',
    '算': '算', '体': '体', '国': '国', '社': '社', '理': '理',
    '生': '生', '音': '音', '図': '図', '家': '家', '道': '道',
    '外': '外', '総': '総', '学': '学', '書': '書',
}

# 専科教員と配置表ファイルの対応
SPECIALISTS = {
    '生徒指導主任': '生徒指導主任配置表.csv',
    '理科専科': '理科専科配置表.csv',
    '外国語専科１': '外国語専科１配置表.csv',
    '外国語専科２': '外国語専科２配置表.csv',
    '教務主任': '教務主任配置表.csv'
}

def rebuild_all():
    # 1. データの初期化 (Day, Period) -> {Class: CellContent}
    timetable = {}
    for d in DAYS:
        for p in PERIODS:
            timetable[(d, p)] = {cls: "" for cls in CLASSES}

    # 2. 個別時間割CSVの読み込み
    for cls in CLASSES:
        filename = os.path.join(BASE_DIR, f"{cls}時間割.csv")
        if not os.path.exists(filename):
            print(f"Warning: {filename} not found.")
            continue
            
        with open(filename, mode='r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                d = row.get('曜日', '').strip()
                p = row.get('校時', '').strip()
                subj = row.get('教科', '').strip()
                teacher = row.get('指導者', '').strip()
                
                if (d, p) in timetable:
                    if subj == '／' or not subj:
                        content = ""
                    elif not teacher:
                        content = subj
                    else:
                        content = f"{subj}({teacher})"
                    timetable[(d, p)][cls] = content

    # 3. 各配置表の適用
    for teacher_name, config_file in SPECIALISTS.items():
        path = os.path.join(BASE_DIR, config_file)
        if not os.path.exists(path):
            continue
            
        with open(path, mode='r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                d = row.get('曜日', '').strip()
                p = row.get('校時', '').strip()
                class_input = row.get('学級', '').strip()
                subj_full = row.get('科目', '').strip()
                role = (row.get('立場', '') or 'T1').strip()
                
                if not d or not class_input or not subj_full:
                    continue
                
                subj_abbr = SUBJECT_MAP.get(subj_full, subj_full)
                
                # 学級指定の展開
                target_classes = []
                if class_input in CLASSES:
                    target_classes = [class_input]
                elif '年' in class_input:
                    # '２年', '６年' など学年指定を考慮
                    prefix = class_input[:2]
                    target_classes = [c for c in CLASSES if c.startswith(prefix)]
                
                for tc in target_classes:
                    if (d, p) in timetable:
                        current = timetable[(d, p)][tc]
                        
                        if role == 'T1':
                            # T1は強制上書き。専科教員名を括弧に入れる
                            timetable[(d, p)][tc] = f"{subj_abbr}({teacher_name})"
                        elif role == 'T2':
                            # T2はタグ付帯
                            match = re.search(r'\((.*?)\)', current)
                            # 既存の教師名があれば流用、なければ"担任"とする
                            orig_teacher = match.group(1) if match else "担任"
                            # 既存の他教員のT2タグがあれば残すが、同じ教員の重複は避ける
                            if f'[T2:{teacher_name}]' not in current:
                                timetable[(d, p)][tc] = f"{subj_abbr}({orig_teacher})[T2:{teacher_name}]"
                            else:
                                # すでに付いている場合は教科名だけ更新の可能性を考慮
                                timetable[(d, p)][tc] = f"{subj_abbr}({orig_teacher})[T2:{teacher_name}]"

    # 4. CSV書き出し
    with open(OUTPUT_FILE, mode='w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        header = ['曜日', '校時'] + CLASSES
        writer.writerow(header)
        
        for d in DAYS:
            for p in PERIODS:
                row = [d, p]
                for cls in CLASSES:
                    row.append(timetable[(d, p)][cls])
                writer.writerow(row)

    print(f"Successfully rebuilt all integrations: {OUTPUT_FILE}")

if __name__ == '__main__':
    rebuild_all()
