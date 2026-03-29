import csv

input_file = '/Users/iemoto/Desktop/Antigravity/時間割/全校時間割一覧.csv'
output_file = '/Users/iemoto/Desktop/Antigravity/時間割/生徒指導主任配置表.csv'

results = []

with open(input_file, mode='r', encoding='utf-8') as f:
    reader = csv.reader(f)
    header = next(reader)
    
    classes = header[2:] # 1年1組, 2年1組, ...
    
    for row in reader:
        if not row:
            continue
        day = row[0]
        period = row[1]
        
        for i, cell in enumerate(row[2:]):
            if '生徒指導主任' in cell:
                # Extract subject from "Subject(Teacher)"
                subject = cell.split('(')[0] if '(' in cell else cell
                results.append({
                    '曜日': day,
                    '校時': period,
                    '学級': classes[i],
                    '科目': subject
                })

with open(output_file, mode='w', encoding='utf-8', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=['曜日', '校時', '学級', '科目'])
    writer.writeheader()
    writer.writerows(results)

print(f"Results saved to {output_file}")
