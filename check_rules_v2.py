import csv
import re
from collections import defaultdict

BASE_DIR = '/Users/iemoto/Desktop/Antigravity/時間割/'
TIMETABLE = BASE_DIR + '全校時間割一覧.csv'
ROOMS_FILE = BASE_DIR + '特別教室等割り当て表.md'

def check_rules():
    errors = []
    
    # データを読み込む
    data = []
    with open(TIMETABLE, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            data.append(row)

    # 1. 教科配当の1日上限チェック
    # (曜日, 学級, 教科) -> 数
    subj_daily_counts = defaultdict(int)
    for row in data:
        day, cls, subj = row['曜日'], row['学級'], row['教科']
        if subj in ['国', '算']:
            subj_daily_counts[(day, cls, subj)] += 1

    for (day, cls, subj), count in subj_daily_counts.items():
        grade = cls[0] # '１', '２' ...
        if grade in ['５', '６'] and count > 1:
            errors.append(f"{cls} {day}曜日: {subj}が1日{count}コマあります (上限1)")
        elif grade in ['１', '２', '３', '４'] and count > 2:
            errors.append(f"{cls} {day}曜日: {subj}が1日{count}コマあります (上限2)")

    # 2. 施設（特別教室）の重複チェック
    # (曜日, 校時, 施設名) -> [学級]
    room_usage = defaultdict(list)
    for row in data:
        day, period, cls, subj = row['曜日'], row['校時'], row['学級'], row['教科']
        
        venue = None
        if subj == '音': venue = '音楽室'
        elif subj == '図': venue = '図工室'
        elif subj == '理': venue = '理科室'
        elif subj in ['体', '合体']: venue = '体育館'
        
        if venue:
            if cls not in room_usage[(day, period, venue)]:
                room_usage[(day, period, venue)].append(cls)

    for (day, period, venue), classes in room_usage.items():
        if len(classes) > 1:
            # 体育館の「合体」は同じ学年ならOK
            if venue == '体育館':
                grades = set(c[:2] for c in classes)
                if len(grades) > 1:
                    errors.append(f"[{day}{period}] {venue}の重複: {classes}")
            else:
                # 音楽、図工、理科などは1クラス1室が原則（同じ学年重複は割り当て表次第だが基本エラー）
                errors.append(f"[{day}{period}] {venue}の重複: {classes}")

    # 3. 指導者の重複チェック (同一時間に同じ教員が2箇所以上に現れていないか)
    # (曜日, 校時, 教員名) -> [学級]
    teacher_usage = defaultdict(list)
    for row in data:
        day, period, cls = row['曜日'], row['校時'], row['学級']
        teachers = []
        if row['T1']: teachers.append(row['T1'])
        if row['T2']:
            # T2がカンマ区切りの可能性
            teachers.extend([t.strip() for t in row['T2'].split(',') if t.strip()])
        if row.get('支援員１'): teachers.append(row['支援員１'])
        if row.get('支援員２'): teachers.append(row['支援員２'])
        
        for t in teachers:
            t = t.strip()
            if t and '担任' not in t: # 担任は学級固定なのでチェック対象外にするか、クラス名を含めてチェック
                if cls not in teacher_usage[(day, period, t)]:
                    teacher_usage[(day, period, t)].append(cls)
            elif '担任' in t:
                # 担任が自分のクラス以外にいないか（交換授業など特殊ケースがあれば除外）
                pass

    for (day, period, teacher), classes in teacher_usage.items():
        if len(classes) > 1:
            # 同じ専科が同じ時間に2クラス教えていたら重複
            errors.append(f"[{day}{period}] 指導者 {teacher} の重複: {classes}")

    # 4. 専科割り当てルールチェック
    for row in data:
        cls, subj, t1 = row['学級'], row['教科'], row['T1']
        grade = cls[0]
        
        if subj == '理':
            if grade in ['３', '４', '５'] and t1 != '理科専科':
                errors.append(f"{cls}の理科: 指導者が {t1} です（理科専科であるべき）")
            elif grade == '６' and t1 != '教務主任':
                errors.append(f"{cls}の理科: 指導者が {t1} です（教務主任であるべき）")
        
        if subj == '外':
            if grade in ['３', '４'] and t1 != '外国語専科１':
                errors.append(f"{cls}の外国語: 指導者が {t1} です（外国語専科１であるべき）")
            elif grade in ['５', '６'] and t1 != '外国語専科２':
                errors.append(f"{cls}の外国語: 指導者が {t1} です（外国語専科２であるべき）")

    return errors

if __name__ == '__main__':
    errs = check_rules()
    if not errs:
        print("No errors found.")
    else:
        for e in errs:
            print(f"Error: {e}")
