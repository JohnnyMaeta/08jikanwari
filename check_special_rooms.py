import csv
import re
from collections import defaultdict

BASE_DIR = '/Users/iemoto/Desktop/Antigravity/時間割/'
TIMETABLE = BASE_DIR + '全校時間割一覧.csv'
ALLOCATION_FILE = BASE_DIR + '特別教室等割り当て表.md'

def normalize(s):
    if not s: return ""
    # 全角数字を半角に、全角「年」「組」などは半角に（またはその逆で統一）
    full = "０１２３４５６７８９－"
    half = "0123456789-"
    trans = str.maketrans(full, half)
    return s.translate(trans).strip()

def parse_allocation():
    allocation = defaultdict(dict)
    with open(ALLOCATION_FILE, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    current_day = None
    for line in lines:
        if '|' not in line or '---' in line or '曜日' in line:
            continue
        
        parts = [p.strip() for p in line.split('|')]
        if len(parts) < 7:
            continue
            
        day_str = parts[1].strip()
        if day_str:
            # 曜日を正規化（太字除去）
            current_day = day_str.replace('**', '')
        
        period_str = parts[2].strip()
        if not period_str:
            continue
        
        gym = normalize(parts[3])
        cafeteria = normalize(parts[4])
        music = normalize(parts[5])
        art = normalize(parts[6])
        
        try:
            p_val = normalize(period_str)
            p = int(p_val)
        except ValueError:
            continue

        allocation[current_day][p] = {
            '体育館': gym,
            '食堂': cafeteria,
            '音楽室': music,
            '図工室': art
        }
    return allocation

def check():
    allocation = parse_allocation()
    
    timetable = []
    with open(TIMETABLE, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            timetable.append(row)
            
    # room_usage[(day, period, room)] = [class_names]
    room_usage = defaultdict(list)
    
    for row in timetable:
        day = row['曜日']
        period = int(normalize(row['校時']))
        cls = normalize(row['学級']) # '2年1組' (normalized)
        subj = row['教科']
        
        if subj == '音':
            room_usage[(day, period, '音楽室')].append(cls)
        elif subj == '図':
            room_usage[(day, period, '図工室')].append(cls)
        elif subj in ['体', '合体']:
            room_usage[(day, period, '体育館')].append(cls)
        elif subj == '理':
            room_usage[(day, period, '理科室')].append(cls)
            
    results = []
    
    # Check each room in each slot
    for day in ['月', '火', '水', '木', '金']:
        for period in range(1, 7):
            assigned = allocation.get(day, {}).get(period, {})
            
            for room in ['体育館', '音楽室', '図工室']:
                classes = room_usage.get((day, period, room), [])
                rule = assigned.get(room, '')
                
                # Check 1: Assigned but someone else using it?
                if rule and rule not in ['-', '']:
                    if rule == '特':
                        # 特学級は基本時間割に載っていないが、他学年が使っていたら警告
                        if classes:
                            results.append(f"[{day}{period}] {room}: 割り当ては「特」ですが {classes} が使用中")
                    elif '-' in rule:
                        # 特定の学級 (6-1など)
                        m = re.match(r'(\d)-(\d)', rule)
                        if m:
                            target = f"{m.group(1)}年{m.group(2)}組"
                        else:
                            target = rule
                            
                        for cls in classes:
                            if cls != target:
                                results.append(f"[{day}{period}] {room}: 割り当ては {target} ですが {cls} が使用中")
                    else:
                        # 学年単位 (3年など)
                        grade_num = rule.replace('年', '')
                        for cls in classes:
                            if not cls.startswith(grade_num):
                                results.append(f"[{day}{period}] {room}: 割り当て外の学年 {cls} が使用中 (割り当て: {rule})")
                
                # Check 2: Not assigned but multiple grades using it?
                elif not rule or rule == '-' or rule == '':
                    grades = set(c[0] for c in classes)
                    if len(grades) > 1:
                        results.append(f"[{day}{period}] {room}: 割り当てなしですが複数学年が重複使用 {classes}")
                
                # Check 3: General duplication for non-gym rooms
                if room in ['音楽室', '図工室'] and len(classes) > 1:
                    grades = set(c[0] for c in classes)
                    if len(grades) > 1:
                        # Already covered by Check 2 or Check 1
                        pass
                    else:
                        # 同じ学年の複数クラス。
                        # 原則、割り当てがない場合は2クラスまでOK（同一学年）。
                        # 割り当てがある場合も、その学年のクラスならOKとするが、3クラス以上はエラー
                        if len(classes) > 2:
                            results.append(f"[{day}{period}] {room}: 同じ学年が {len(classes)} クラス重複 {classes}")

    return results

if __name__ == '__main__':
    errs = check()
    if not errs:
        print("特別教室割り当て表と時間割の間に矛盾は見つかりませんでした。")
    else:
        print("以下の矛盾が見つかりました：")
        for e in errs:
            print(f"- {e}")
