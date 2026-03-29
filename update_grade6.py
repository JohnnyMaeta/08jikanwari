import csv
import re

BASE_DIR = '/Users/iemoto/Desktop/Antigravity/時間割/'
TIMETABLE = BASE_DIR + '全校時間割一覧.csv'
GUIDANCE = BASE_DIR + '生徒指導主任配置表.csv'
CLASS_FILES = {
    '６年１組': BASE_DIR + '６年１組時間割.csv',
    '６年２組': BASE_DIR + '６年２組時間割.csv',
}

# Mapping for 4th grade also to ensure we don't break previous work if needed, 
# but the request is specifically for 6th grade now.
# I'll just focus on 6th grade and then re-apply guidance to everything to stay consistent.

SUBJECT_MAP = {
    '算数': '算', '合体': '合体', '外国語': '外', '体育': '体', '体': '体',
    '国語': '国', '社会': '社', '理科': '理', '音楽': '音', '図画工作': '図',
    '家庭': '家', '道徳': '道', '総合': '総', '学級活動': '学', '書写': '書',
    '生活科': '生',
}

# 1. Load the main timetable
with open(TIMETABLE, mode='r', encoding='utf-8') as f:
    reader = csv.reader(f)
    header = next(reader)
    all_rows = [r for r in reader if any(r)]

col_idx = {h.strip(): i for i, h in enumerate(header)}

# 2. Update with 6th grade class CSVs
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

# 3. Reload and Re-apply Guidance Director Assignments (T1 and T2)
# This ensures that even if the class CSV says "6-1 Teacher", 
# if the Guidance CSV says "T2", we add the [T2:...] tag.
# If Guidance CSV says "T1", we overwrite.

def resolve_classes(name):
    # Expand year levels to class names
    mapping = {
        '１年': ['１年１組'],
        '２年': ['２年１組', '２年２組'],
        '３年': ['３年１組', '３年２組'],
        '４年': ['４年１組', '４年２組'],
        '５年': ['５年１組', '５年２組'],
        '６年': ['６年１組', '６年２組'],
    }
    prefix = name[:2]
    if prefix in mapping:
        return mapping[prefix]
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
                    # T2: Add tag. If subject in timetable is already updated (like 6th grade was just now), 
                    # we should probably prefer the class CSV subject but append the tag, 
                    # OR prefer the Guidance CSV subject. 
                    # Historically we preferred Guidance CSV subject for consistency.
                    
                    match = re.match(r'^(.*?)\((.*?)\)', current)
                    if match:
                        teacher = re.sub(r'\[T2:.*?\]', '', match.group(2))
                        row[ci] = f"{subj_abbr}({teacher})[T2:生徒指導主任]"
                    else:
                        row[ci] = f"{subj_abbr}[T2:生徒指導主任]"
                break

# 4. Save
with open(TIMETABLE, mode='w', encoding='utf-8', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(header)
    writer.writerows(all_rows)
    writer.writerow([]) # Keep trailing newline if it existed
