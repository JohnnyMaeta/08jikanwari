import csv
import os
import re
from collections import defaultdict

BASE_DIR = '/Users/iemoto/Desktop/Antigravity/時間割/'
OUTPUT_CSV = os.path.join(BASE_DIR, '全校時間割一覧.csv')
OUTPUT_MD = os.path.join(BASE_DIR, '全校時間割一覧.md')
RESULT_MD = os.path.join(BASE_DIR, '結果.md')

DAYS = ['月', '火', '水', '木', '金']
PERIODS = ['1', '2', '3', '4', '5', '6']
SPECIALISTS = {
    '生徒指導主任': '生徒指導主任配置表.csv',
    '理科専科': '理科専科配置表.csv',
    '外国語専科１': '外国語専科１配置表.csv',
    '外国語専科２': '外国語専科２配置表.csv',
    '教務主任': '教務主任配置表.csv',
    '支援員１': '支援員１配置表.csv',
    '支援員２': '支援員２配置表.csv'
}
SKIP_CLASSES = ('あすなろ', 'すずかけ')
SUBJECT_MAP = {'理科': '理', '算数': '算', '国語': '国', '社会': '社', '音楽': '音', '図画工作': '図', '図工': '図', '体育': '体', '合同体育': '合体', '合体': '合体', '外国語': '外', '外国語活動': '外', '家庭': '家', '道徳': '道', '総合': '総', '書写': '書'}

def sync():
    # 1. Collect all classes from all files dynamically
    all_classes = set()
    # From class CSVs
    for f in os.listdir(BASE_DIR):
        if f.endswith('時間割.csv'):
            cname = f.replace('時間割.csv', '')
            if not cname.startswith(SKIP_CLASSES):
                all_classes.add(cname)
    # From specialist CSVs
    for spec_file in SPECIALISTS.values():
        path = os.path.join(BASE_DIR, spec_file)
        if not os.path.exists(path): continue
        with open(path, mode='r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                ci = row.get('学級', '').strip()
                if ci and not ci.startswith(SKIP_CLASSES):
                    if '年' in ci and '組' in ci:
                        all_classes.add(ci)
                    elif len(ci) <= 2: # '３年' などの学年指定
                        pass # ワイルドカードは収集対象外
    
    classes_list = sorted(list(all_classes))
    if not classes_list: # Default safety
        classes_list = ['１年１組', '２年１組', '２年２組', '３年１組', '３年２組', '４年１組', '４年２組', '５年１組', '５年２組', '６年１組', '６年２組']

    data_store = {}
    for d in DAYS:
        for p in PERIODS:
            for cls in classes_list:
                data_store[(d, p, cls)] = {'subj': "", 't1': "", 't2': [], 'supporter1': "", 'supporter2': ""}

    # Load Grade/Class CSVs
    for cls in classes_list:
        path = os.path.join(BASE_DIR, f"{cls}時間割.csv")
        if not os.path.exists(path): continue
        with open(path, mode='r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                d = row.get('曜日', '').strip()
                p = row.get('校時', '').strip()
                s = row.get('教科', '').strip()
                t = row.get('指導者', '').strip()
                if (d, p, cls) in data_store:
                    if s in ['／', '']: continue
                    data_store[(d, p, cls)]['subj'] = SUBJECT_MAP.get(s, s)
                    data_store[(d, p, cls)]['t1'] = t if t else f"{cls}担任"

    # Load Specialist CSVs
    for spec_name, spec_file in SPECIALISTS.items():
        path = os.path.join(BASE_DIR, spec_file)
        if not os.path.exists(path): continue
        with open(path, mode='r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                d = row.get('曜日', '').strip()
                p = row.get('校時', '').strip()
                ci = row.get('学級', '').strip()
                s = row.get('科目', '').strip()
                role = row.get('立場', 'T1').strip()
                if not d or not ci: continue
                if ci.startswith(SKIP_CLASSES): continue

                if ci in classes_list:
                    targets = [ci]
                elif len(ci) <= 2:
                    targets = [c for c in classes_list if c.startswith(ci)]
                else:
                    targets = []

                for tc in targets:
                    key = (d, p, tc)
                    if key in data_store:
                        if s:
                            data_store[key]['subj'] = SUBJECT_MAP.get(s, s)
                        
                        if spec_name == '支援員１':
                            data_store[key]['supporter1'] = spec_name
                            continue
                        if spec_name == '支援員２':
                            data_store[key]['supporter2'] = spec_name
                            continue

                        if role == 'T1': data_store[key]['t1'] = spec_name
                        elif role == 'T2' and spec_name not in data_store[key]['t2']:
                            if not data_store[key]['t1']: data_store[key]['t1'] = f"{tc}担任"
                            data_store[key]['t2'].append(spec_name)

    # Save to CSV
    with open(OUTPUT_CSV, mode='w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['曜日', '校時', '学級', '教科', 'T1', 'T2', '支援員１', '支援員２'])
        for d in DAYS:
            for p in PERIODS:
                for cls in classes_list:
                    e = data_store[(d, p, cls)]
                    # 教科がある、または誰か配置されている場合は出力
                    if e['subj'] or e['t1'] or e['t2'] or e['supporter1'] or e['supporter2']:
                        writer.writerow([d, p, cls, e['subj'], e['t1'], ",".join(e['t2']), e['supporter1'], e['supporter2']])

    # 2. Generate Matrix MD for Humans
    md = ["# 全校時間割一覧 (公式)", "", "| 曜日 | 校時 | " + " | ".join(classes_list) + " |", "| --- | --- | " + " | ".join(["---"] * len(classes_list)) + " |"]
    for d in DAYS:
        for p in PERIODS:
            row = [d, p]
            for cls in classes_list:
                e = data_store[(d, p, cls)]
                if not e['subj'] and not e['supporter1'] and not e['supporter2']:
                    row.append("")
                else:
                    parts = []
                    if e['subj']:
                        cell = f"{e['subj']}({e['t1']})"
                        if e['t2']: cell += "".join([f"[T2:{t}]" for t in e['t2']])
                        parts.append(cell)
                    if e['supporter1']: parts.append(f"({e['supporter1']})")
                    if e['supporter2']: parts.append(f"({e['supporter2']})")
                    row.append(" ".join(parts))
            md.append("| " + " | ".join(row) + " |")
    with open(OUTPUT_MD, mode='w', encoding='utf-8') as f:
        f.write("\n".join(md) + "\n")

    # 3. Rule Check
    from check_rules_v2 import check_rules
    errs = check_rules()
    res = ["# 時間割編成チェック結果", "", f"作成日: 2026-02-25", ""]
    if not errs: res.append("✅ 現在、すべての編成ルールに合致しています。")
    else:
        res.append("⚠️ 以下のエラーまたは重複が検出されました：")
        for e in errs: res.append(f"- {e}")
    with open(RESULT_MD, mode='w', encoding='utf-8') as f:
        f.write("\n".join(res) + "\n")

    print("Sync complete. Updated CSV, MD, and Results.")

if __name__ == '__main__':
    sync()
