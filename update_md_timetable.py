import csv
import os

BASE_DIR = '/Users/iemoto/Desktop/Antigravity/時間割/'
CSV_FILE = os.path.join(BASE_DIR, '全校時間割一覧.csv')
MD_FILE = os.path.join(BASE_DIR, '全校時間割一覧.md')

def update_md():
    if not os.path.exists(CSV_FILE):
        print(f"Error: {CSV_FILE} not found.")
        return

    with open(CSV_FILE, mode='r', encoding='utf-8') as f:
        reader = csv.reader(f)
        header = next(reader)
        rows = list(reader)

    # Convert to Markdown table
    md_lines = ["# 全校時間割一覧", ""]
    
    # Header
    md_header = "| " + " | ".join(header) + " |"
    md_separator = "| " + " | ".join(["---"] * len(header)) + " |"
    md_lines.append(md_header)
    md_lines.append(md_separator)
    
    # Data rows
    for row in rows:
        if not any(row): continue
        # Escape any pipe symbols or handle empty cells nicely if needed
        # but the current data seems standard
        md_row = "| " + " | ".join(row) + " |"
        md_lines.append(md_row)

    with open(MD_FILE, mode='w', encoding='utf-8') as f:
        f.write("\n".join(md_lines) + "\n")

    print(f"Successfully updated: {MD_FILE}")

if __name__ == '__main__':
    update_md()
