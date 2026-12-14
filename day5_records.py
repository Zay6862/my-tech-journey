# topics = ["Git", "Markdown", "Python入门", "条件和循环"]
# print(topics)
# print(topics[0])
# print(topics[-1])
# print(len(topics))
# topics.append("列表和字典")
# print(topics)
# topics[1] = "Markdown笔记"
# topics.remove("Git")
# print(topics)
# for t in topics:
#     print("学过：", t)
# record = {"topic": "列表和字典", "hours": 2, "day": 5}
# print(record)
# print(record["topic"])
# print(record["hours"])
# record["hours"] = 3  
# record["note"] = "有点难"
# print(record)
# records = [
#     {"topic": "Git", "hours": 1},
#     {"topic": "Python入门", "hours": 2},
#     {"topic": "列表和字典", "hours": 3},
# ]
# print(records[0])
# print(records[0]["topic"])
# total = 0
# for r in records:
#     total += r["hours"]
# print("总时长：", total)

records = []

while True:
    print("(请输入数字) 1.添加记录 2.查看全部 3.删除记录 4.统计 5.退出")
    try:
        choice = int(input("请选择操作："))
    except ValueError:
            print("请输入一个有效的整数,不要输入字母或其他字符。")
            continue

    if choice == 1:
       topic = input("请输入学习主题：")
       try:
           hours = float(input("请输入学习时长（小时）："))
       except ValueError:
            print("请输入一个有效的数字。")
            continue
       records.append({"topic": topic, "hours": hours})
       print("记录已添加。")

    elif choice == 2:
        if not records:
            print("没有学习记录。")
        else:
            for r in records:
                print(f"主题：{r['topic']}, 时长：{r['hours']}小时")

    elif choice == 3:
        if not records:
            print("没有学习记录可以删除。")
        else:
            print("当前学习记录：")
            for i, r in enumerate(records):
                print(f"{i + 1}. 主题：{r['topic']}, 时长：{r['hours']}小时")
            try:    
                i = int(input("请输入要删除的记录编号：")) - 1
            except ValueError:
                print("请输入一个有效的整数,不要输入字母或其他字符。")
                continue
            if 0 <= i < len(records):
                    removed = records.pop(i)
                    print(f"已删除记录：主题：{removed['topic']}, 时长：{removed['hours']}小时")
            else:
                    print("无效的编号。")

    elif choice == 4:
        total = 0
        if not records:
            print("没有学习记录。")
        else:
            for r in records:
                total += r["hours"]
            print(f"总时长：{total}小时", f"一共{len(records)}条记录")

    elif choice == 5:
        print("已退出程序。")
        break
    else:
        print("无效的选择，请重新输入。")