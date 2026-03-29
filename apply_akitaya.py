import re

with open("全校時間割一覧.md", "r") as f:
    lines = f.readlines()

def update_cell(day, period, class_name, replace_func):
    global lines
    classes = ["曜日", "校時", "１年１組", "２年１組", "２年２組", "３年１組", "３年２組", 
               "４年１組", "４年２組", "５年１組", "５年２組", "６年１組", "６年２組"]
    idx = classes.index(class_name)
    
    for i, line in enumerate(lines):
        if line.startswith(f"| {day} | {period} |"):
            parts = line.split("|")
            parts[idx+1] = f" {replace_func(parts[idx+1].strip())} "
            lines[i] = "|".join(parts)

# 1. Add Akitaya to 5th grade Math on Mon 2, Tue 4, Wed 2, Thu 2, Fri 3
periods5 = [("月", "2"), ("火", "4"), ("水", "2"), ("木", "2"), ("金", "3")]
def add_akitaya_5(cell):
    return cell.replace("習熟度・板谷", "習熟度・板谷・秋田谷")

for d, p in periods5:
    update_cell(d, p, "５年１組", add_akitaya_5)
    update_cell(d, p, "５年２組", add_akitaya_5)

# 2. Remove Akitaya from ALL 3rd grade math periods
# I'll just do a global replace for this.
for i in range(len(lines)):
    lines[i] = lines[i].replace("算(３年１組担任)[T2:習熟度・秋田谷]", "算(３年１組担任)")
    lines[i] = lines[i].replace("算(３年２組担任)[T2:習熟度・秋田谷]", "算(３年２組担任)")

# 3. Swap Mon 2 and Wed 1 for 4-1 and 4-2
def t_mon2_41(c): return c.replace("合体(生徒指導主任)", "国(４年１組担任)")
def t_wed1_41(c): return c.replace("国(４年１組担任)", "合体(生徒指導主任)")
def t_mon2_42(c): return c.replace("合体(生徒指導主任)", "国(４年２組担任)")
def t_wed1_42(c): return c.replace("国(４年２組担任)", "合体(生徒指導主任)")

update_cell("月", "2", "４年１組", t_mon2_41)
update_cell("水", "1", "４年１組", t_wed1_41)
update_cell("月", "2", "４年２組", t_mon2_42)
update_cell("水", "1", "４年２組", t_wed1_42)

# 4. Swap Thu 2 and Thu 4 for 3-1 and 3-2
def t_thu2_31(c): return c.replace("体(生徒指導主任)", "算(３年１組担任)")
def t_thu4_31(c): return c.replace("算(３年１組担任)", "体(生徒指導主任)")
def t_thu2_32(c): return c.replace("体(生徒指導主任)", "算(３年２組担任)")
def t_thu4_32(c): return c.replace("算(３年２組担任)", "体(生徒指導主任)")

update_cell("木", "2", "３年１組", t_thu2_31)
update_cell("木", "4", "３年１組", t_thu4_31)
update_cell("木", "2", "３年２組", t_thu2_32)
update_cell("木", "4", "３年２組", t_thu4_32)

with open("全校時間割一覧.md", "w") as f:
    f.writelines(lines)
