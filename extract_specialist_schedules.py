import csv
import re
import os

BASE_DIR = '/Users/iemoto/Desktop/Antigravity/時間割/'
TIMETABLE_CSV = os.path.join(BASE_DIR, '全校時間割一覧.csv')

TEACHERS = {
    '外国語専科１': '外国語専科１配置表.csv',
    '外国語専科２': '外国語専科２配置表.csv',
    '理科専科': '理科専科配置表.csv',
    '教務主任': '教務主任配置表.csv'
}

def extract_teacher_schedules():
    if not os.path.exists(TIMETABLE_CSV):
        print(f"Error: {TIMETABLE_CSV} not found.")
        return

    # 全校時間割を読み込む
    with open(TIMETABLE_CSV, mode='r', encoding='utf-8') as f:
        reader = csv.reader(f)
        header = next(reader)
        rows = list(reader)

    classes = header[2:] # １年１組, ２年１組 ...

    # 指導者ごとのリストを初期化
    schedules = {t: [] for t in TEACHERS}

    for row in rows:
        if not any(row): continue
        day = row[0]
        period = row[1]
        
        for i, cell in enumerate(row[2:]):
            if not cell: continue
            class_name = classes[i]
            
            # 各専科教員が含まれているかチェック
            for teacher in TEACHERS:
                if teacher in cell:
                    # 立場(T1/T2)の判定
                    role = 'T2' if f'[T2:{teacher}]' in cell or '[T2:' in cell and teacher in cell else 'T1'
                    # 教科名の抽出 (例: 理(理科専科) -> 理)
                    subj_match = re.split(r'\(|\[', cell)
                    subj = subj_match[0] if subj_match else ""
                    
                    schedules[teacher].append({
                        '曜日': day,
                        '校時': period,
                        '学級': class_name,
                        '科目': subj,
                        '立場': role
                    })

    # CSVとして書き出し
    for teacher, filename in TEACHERS.items():
        output_path = os.path.join(BASE_DIR, filename)
        with open(output_path, mode='w', encoding='utf-8', newline='') as f:
            fieldnames = ['曜日', '校時', '学級', '科目', '立場']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            # 曜日・校時順にソートして書き出し
            day_order = {'月': 1, '火': 2, '水': 3, '木': 4, '金': 5}
            sorted_data = sorted(schedules[teacher], key=lambda x: (day_order.get(x['曜日'], 0), x['校時']))
            writer.writerows(sorted_data)
        print(f"Created: {filename}")

if __name__ == '__main__':
    extract_teacher_schedules()
