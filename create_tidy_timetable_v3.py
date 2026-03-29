import csv
import os
import re

BASE_DIR = '/Users/iemoto/Desktop/Antigravity/時間割/'
OUTPUT_FILE = os.path.join(BASE_DIR, '全校時間割一覧２.csv')

# 固定されたクラスの順番
CLASSES = [
    '１年１組', '２年１組', '２年２組', '３年１組', '３年２組',
    '４年１組', '４年２組', '５年１組', '５年２組', '６年１組', '６年２組'
]

DAYS = ['月', '火', '水', '木', '金']
PERIODS = ['1', '2', '3', '4', '5', '6']

# 教科名の略称マッピング
SUBJECT_MAP = {
    '国語': '国', '算数': '算', '社会': '社', '理科': '理',
    '生活科': '生', '音楽': '音', '図画工作': '図', '図工': '図', '家庭': '家',
    '体育': '体', '合同体育': '合体', '合体': '合体', '道徳': '道',
    '外国語活動': '外', '外国語': '外', '総合的な学習の時間': '総',
    '総合': '総', '学級活動': '学', '書写': '書',
}

SPECIALISTS = {
    '生徒指導主任': '生徒指導主任配置表.csv',
    '理科専科': '理科専科配置表.csv',
    '外国語専科１': '外国語専科１配置表.csv',
    '外国語専科２': '外国語専科２配置表.csv',
    '教務主任': '教務主任配置表.csv'
}

def create_compact_tidy_timetable():
    # データを保持する構造: (Day, Period, Class) -> {'subj': str, 't1': str, 't2': [str]}
    data_store = {}
    for d in DAYS:
        for p in PERIODS:
            for cls in CLASSES:
                data_store[(d, p, cls)] = {'subj': "", 't1': "", 't2': []}

    # 1. 個別学級別CSVから基本情報を読み込む
    for cls in CLASSES:
        filename = os.path.join(BASE_DIR, f"{cls}時間割.csv")
        if not os.path.exists(filename):
            continue
            
        with open(filename, mode='r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                d = row.get('曜日', '').strip()
                p = row.get('校時', '').strip()
                subj = row.get('教科', '').strip()
                teacher = row.get('指導者', '').strip()
                
                if (d, p, cls) in data_store:
                    if subj == '／' or not subj:
                        continue
                    
                    data_store[(d, p, cls)]['subj'] = SUBJECT_MAP.get(subj, subj)
                    # デフォルトのT1は「そのクラスの担任」または明示された指導者
                    data_store[(d, p, cls)]['t1'] = teacher if teacher else f"{cls}担任"

    # 2. 専科教員配置表を読み込んで統合
    for specialist_name, config_file in SPECIALISTS.items():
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
                    prefix = class_input[:2]
                    target_classes = [c for c in CLASSES if c.startswith(prefix)]
                
                for tc in target_classes:
                    key = (d, p, tc)
                    if key in data_store:
                        data_store[key]['subj'] = subj_abbr
                        
                        if role == 'T1':
                            data_store[key]['t1'] = specialist_name
                        elif role == 'T2':
                            if specialist_name not in data_store[key]['t2']:
                                # T1が空なら担任を補完
                                if not data_store[key]['t1']:
                                    data_store[key]['t1'] = f"{tc}担任"
                                data_store[key]['t2'].append(specialist_name)

    # 3. CSVへの書き出し（T1, T2を横に並べる）
    with open(OUTPUT_FILE, mode='w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['曜日', '校時', '学級', '教科', 'T1', 'T2'])
        
        for d in DAYS:
            for p in PERIODS:
                for cls in CLASSES:
                    entry = data_store[(d, p, cls)]
                    if not entry['subj']:
                        continue
                    
                    # T2が複数いる場合はカンマ等で連結するか、またはこの形式の意図に合わせて
                    # 基本的には1人の想定が多いですが、複数対応のためカンマ区切りにします
                    t2_str = ",".join(entry['t2'])
                    writer.writerow([d, p, cls, entry['subj'], entry['t1'], t2_str])

    print(f"Successfully created compact tidy timetable: {OUTPUT_FILE}")

if __name__ == '__main__':
    create_compact_tidy_timetable()
