import csv

with open("外国語専科_配置表.csv", "r") as f:
    lines = f.readlines()

new_lines = [lines[0]]
for line in lines[1:]:
    parts = line.split(",")
    if len(parts) >= 4:
        subject = parts[3].strip()
        if subject == "外":
            new_lines.append(line)
        else:
            # Output empty line for that day/period
            day = parts[0]
            period = parts[1]
            new_lines.append(f"{day},{period},,,\n")

with open("外国語専科_配置表.csv", "w") as f:
    f.writelines(new_lines)
