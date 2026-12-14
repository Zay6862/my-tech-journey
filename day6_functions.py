# def greet(name):
#     return f"你好，{name}"

# print(greet("Zavier"))
# print(greet("Lily"))

# def profit(buy, sell, shipping):
#     return sell - buy - shipping

# print(profit(150, 280, 12))
# print(profit(190, 220, 12))
import json
def save_records():
    with open("records.json", "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False)

def load_records():
    try:
        with open("records.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []
    
records = load_records()

def add_record():
    topic = input("请输入学习主题：")
    try:
        hours = float(input("请输入学习时长（小时）："))
    except ValueError:
        print("请输入一个有效的数字。")
        return
    records.append({"topic": topic, "hours": hours})
    save_records()
    print("记录已添加。")

def show_records():
        if not records:
            print("没有学习记录。")
        else:
            for r in records:
                print(f"主题：{r['topic']}, 时长：{r['hours']}小时")

def delete_record():
    if not records:
        print("没有学习记录可以删除。")
    else:
        print("当前学习记录：")
        for i, r in enumerate(records):
            print(f"{i + 1}. 主题：{r['topic']}, 时长：{r['hours']}小时")
        try:    
            i = int(input("请输入要删除的记录编号：")) - 1
            if 0 <= i < len(records):
                del records[i]
                save_records()
                print("记录已删除。")
            else:
                print("无效的编号。")
        except ValueError:
            print("请输入一个有效的整数,不要输入字母或其他字符。")

def show_total():
    total = 0
    for r in records:
        total += r['hours']
    print(f"总学习时长：{total}小时,一共{len(records)}条记录")

while True:
    print("(请输入数字) 1.添加记录 2.查看全部 3.删除记录 4.统计 5.退出")
    try:
        choice = int(input("请选择操作："))
    except ValueError:
            print("请输入一个有效的整数,不要输入字母或其他字符。")
            continue

    if choice == 1:
        add_record()
    elif choice == 2:
        show_records()
    elif choice == 3:
        delete_record()
    elif choice == 4:
        show_total()
    elif choice == 5:
        print("已退出程序。")
        break