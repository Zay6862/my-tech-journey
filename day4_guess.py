# score = int(input("请输入你的分数："))

# if score >= 90:
#     print("优秀")
# elif score >= 60:
#     print("及格")
# else:
#     print("不及格")

# count = 0
# while count < 3:
#     print(f"这是第{count + 1}次循环")
#     count = count + 1
# print("循环结束")

# for i in range(1, 6):
#     print(i)

# total = 0
# for i in range(1, 101):
#     total += i
# print(f"1到100的和为：{total}")

import random

answer = random.randint(1, 100)
tries = 0

# print("我想到一个 1 到 100 的数字，你来猜猜看吧！")

# while True:
#     guess = int(input("请输入你的猜测："))
#     tries = tries + 1
#     if guess > answer:
#         print("太大了，请再试一次。")
#     elif guess < answer:
#         print("太小了，请再试一次。")
#     else:
#         print(f"恭喜你，猜对了！答案就是 {answer}。你总共猜了 {tries} 次。")
#         break

print("我想到一个 1 到 100 的数字，你来猜猜看吧！")

while True:
    try:
        guess = int(input("请输入你的猜测："))
    except ValueError:
        print("请输入一个有效的整数,不要输入字母或其他字符。")
        continue
    tries = tries + 1
    
    if guess > answer:
        print("太大了，请再试一次。")
    elif guess < answer:
        print("太小了，请再试一次。")
    else:
        print(f"恭喜你，猜对了！答案就是 {answer}。你总共猜了 {tries} 次。")
        break
    if tries >= 7:
            print(f"你已经猜了 {tries} 次，游戏结束。正确答案是 {answer}。")
            break