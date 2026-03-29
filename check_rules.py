import csv
import re
from collections import defaultdict

BASE_DIR = '/Users/iemoto/Desktop/Antigravity/時間割/'
TIMETABLE = BASE_DIR + '全校時間割一覧.csv'
RULES = BASE_DIR + '編成ルール.md'
ROOMS = BASE_DIR + '特別教室等割り当て表.md'

def check_timetable():
    errors = []
    
    # --- Load Timetable ---
    with open(TIMETABLE, mode='r', encoding='utf-8') as f:
        reader = csv.reader(f)
        header = next(reader)
        data = [r for r in reader if any(r)]

    col_to_grade = {}
    for i, h in enumerate(header):
        if '年' in h:
            col_to_grade[i] = h[0] # '１', '２', ...
            
    # --- Parse Room Table (Basic logic) ---
    # Since I'm an AI, I'll manually check the room table against any identified conflicts.
    # The room table has specific assignments. If a room is used by a class NOT in the assignment table, it's an error.
    # If two classes use the same room at the same time and are not the same grade/special case, it's an error.
    
    # 1. Format and Basic Teacher Validation
    for r_idx, row in enumerate(data):
        day = row[0]
        period = row[1]
        
        for c_idx, cell in enumerate(row[2:], 2):
            if not cell: continue
            
            # Format: subj(teacher) or subj(teacher)[T2:teacher]
            # Validating teacher roles
            grade = col_to_grade.get(c_idx)
            
            # Special check for Science (理)
            if '理(' in cell:
                if grade in ['３', '４', '５'] and '理科専科' not in cell:
                    errors.append(f"[{day}{period}] {header[c_idx]}: 理科専科が担当すべきです ({cell})")
                if grade == '６' and '教務主任' not in cell:
                    errors.append(f"[{day}{period}] {header[c_idx]}: 教務主任が担当すべきです ({cell})")
            
            # Foreign Language (外)
            if '外(' in cell:
                if grade in ['３', '４'] and '外国語専科１' not in cell:
                    errors.append(f"[{day}{period}] {header[c_idx]}: 外国語専科１が担当すべきです ({cell})")
                if grade in ['５', '６'] and '外国語専科２' not in cell:
                    errors.append(f"[{day}{period}] {header[c_idx]}: 外国語専科２が担当すべきです ({cell})")

    # 2. Subject Count Check
    for c_idx in col_to_grade:
        grade = col_to_grade[c_idx]
        class_name = header[c_idx]
        
        counts = defaultdict(lambda: defaultdict(int)) # day -> subj -> count
        for row in data:
            day = row[0]
            cell = row[c_idx]
            if not cell: continue
            
            # Extract main subject
            subj = re.split(r'\(|\[', cell)[0]
            if subj in ['国', '算']:
                counts[day][subj] += 1
        
        for day, subj_counts in counts.items():
            for subj, count in subj_counts.items():
                if grade in ['５', '６'] and count > 1:
                    errors.append(f"{class_name} {day}曜日: {subj}が1日{count}コマあります (上限1)")
                if grade in ['１', '２', '３', '４'] and count > 2:
                    errors.append(f"{class_name} {day}曜日: {subj}が1日{count}コマあります (上限2)")

    # 3. Room Conflict Check
    # Let's check overlaps for PE, Music, Art, Science
    for row in data:
        day = row[0]
        period = row[1]
        
        room_usage = defaultdict(list)
        for c_idx, cell in enumerate(row[2:], 2):
            if not cell: continue
            subj = re.split(r'\(|\[', cell)[0]
            
            if subj in ['音', '図', '理']:
                room_usage[subj].append(header[c_idx])
            if subj in ['体', '合体']:
                room_usage['体'].append(header[c_idx])
            if '外' in subj:
                room_usage['外'].append(header[c_idx])

        # Music, Art, Science: Only 1 class per room usually
        for room in ['音', '図', '理']:
            if len(room_usage[room]) > 1:
                # Need to check exceptions for the same grade
                grades = set(col_to_grade[header.index(c)] for c in room_usage[room])
                if len(grades) > 1 or (len(room_usage[room]) > 2): # Based on user's previous context "2 classes of same grade is okay if not assigned"
                    errors.append(f"[{day}{period}] {room}の重複: {room_usage[room]}")

        # PE: 1 grade (2 classes) can do '合体'
        if len(room_usage['体']) > 1:
            grades = set(col_to_grade[header.index(c)] for c in room_usage['体'])
            if len(grades) > 1:
                # Same grade合体 is okay. Overlapping different grades is error.
                errors.append(f"[{day}{period}] 体育館の重複: {room_usage['体']}")
        
        # Foreign Language: Max 2
        if len(room_usage['外']) > 2:
            errors.append(f"[{day}{period}] 外国語の重複: {room_usage['外']} (上限2)")

    return errors

results = check_timetable()
if not results:
    print("No errors found.")
else:
    for e in results:
        print(f"Error: {e}")
