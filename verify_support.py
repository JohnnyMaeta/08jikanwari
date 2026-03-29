import csv
import os

BASE_DIR = '/Users/iemoto/Desktop/Antigravity/時間割/'
CLASSES = ['１年１組', '２年１組', '２年２組', '３年１組', '３年２組', '４年１組', '４年２組', '５年１組', '５年２組', '６年１組', '６年２組']

def check_verification():
    # Load support staff data
    support1 = []
    with open(os.path.join(BASE_DIR, '支援員１配置表.csv'), encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get('学級') and not row.get('学級').startswith(('あすなろ', 'すずかけ')):
                support1.append(row)
    
    support2 = []
    with open(os.path.join(BASE_DIR, '支援員２配置表.csv'), encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get('学級') and not row.get('学級').startswith(('あすなろ', 'すずかけ')):
                support2.append(row)

    # Load output data
    output = []
    with open(os.path.join(BASE_DIR, '全校時間割一覧.csv'), encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            output.append(row)

    print(f"Source Support 1 entries (excluding special classes): {len(support1)}")
    print(f"Source Support 2 entries (excluding special classes): {len(support2)}")
    
    # Check Support 1 in output
    missing1 = []
    for s in support1:
        d, p, ci = s['曜日'], s['校時'], s['学級']
        found = False
        for o in output:
            if o['曜日'] == d and o['校時'] == p and o['学級'] == ci and o['支援員１'] == '支援員１':
                found = True
                break
        if not found and ci in CLASSES:
            missing1.append(f"{d}{p} {ci}")
            
    # Check Support 2 in output
    missing2 = []
    for s in support2:
        d, p, ci = s['曜日'], s['校時'], s['学級']
        found = False
        for o in output:
            if o['曜日'] == d and o['校時'] == p and o['学級'] == ci and o['支援員２'] == '支援員２':
                found = True
                break
        if not found and ci in CLASSES:
            missing2.append(f"{d}{p} {ci}")

    print(f"Missing Support 1 in output: {missing1}")
    print(f"Missing Support 2 in output: {missing2}")

if __name__ == '__main__':
    check_verification()
