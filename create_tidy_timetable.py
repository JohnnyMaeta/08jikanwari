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
    '算': '算', '体': '体', '国': '国', '社': '社', '理': '理',
    '生': '生', '音': '音', '図': '図', '家': '家', '道': '道',
    '外': '外', '総': '総', '学': '学', '書': '書',
}

SPECIALISTS = {
    '生徒指導主任': '生徒指導主任配置表.csv',
    '理科専科': '理科専科配置表.csv',
    '外国語専科１': '外国語専科１配置表.csv',
    '外国語専科２': '外国語専科２配置表.csv',
    '教務主任': '教務主任配置表.csv'
}

def create_tidy_timetable():
    # データを保持する構造: (Day, Period, Class) -> {'subj': str, 'teachers': [{'name': str, 'role': str}]}
    data_store = {}
    for d in DAYS:
        for p in PERIODS:
            for cls in CLASSES:
                data_store[(d, p, cls)] = {'subj': "", 'teachers': []}

    # 1. 個別学級別CSVから基本(T1)情報を読み込む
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
                    if teacher:
                        data_store[(d, p, cls)]['teachers'].append({'name': teacher, 'role': 'T1'})

    # 2. 専科教員配置表を読み込んで統合（T1上書き、T2追加）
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
                        # 教科を配置表通りに設定
                        data_store[key]['subj'] = subj_abbr
                        
                        if role == 'T1':
                            # T1は既存の指導者をクリアして入れ替える
                            data_store[key]['teachers'] = [{'name': specialist_name, 'role': 'T1'}]
                        elif role == 'T2':
                            # すでに同じ名前の教員がT1/T2でいないかチェック
                            if not any(t['name'] == specialist_name for t in data_store[key]['teachers']):
                                if not data_store[key]['teachers']:
                                    # 担任がいなければ"担任"を仮置きしてからT2追加
                                    data_store[key]['teachers'].append({'name': '担任', 'role': 'T1'})
                                data_store[key]['teachers'].append({'name': specialist_name, 'role': 'T2'})

    # 3. CSVへの書き出し（Long format: 1行 = 1件の指導データ）
    with open(OUTPUT_FILE, mode='w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['曜日', '校時', '学級', '教科', '指導者', '立場'])
        
        # 曜日・校時・学級の順に並べる
        for d in DAYS:
            for p in PERIODS:
                for cls in CLASSES:
                    entry = data_store[(d, p, cls)]
                    if not entry['subj'] and not entry['teachers']:
                        continue
                    
                    if not entry['teachers']:
                        # 教師がいない場合（教科のみ）
                        writer.writerow([d, p, cls, entry['subj'], "", ""])
                    else:
                        for t in entry['teachers']:
                            writer.writerow([d, p, cls, entry['subj'], t['name'], t['role']])

    print(f"Successfully created tidy timetable: {OUTPUT_FILE}")

if __name__ == '__main__':
    create_tidy_timetable()
