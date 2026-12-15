# import os
# import requests

# api_key = os.environ.get("ZHIPU_API_KEY")

# r = requests.post(
#     "https://open.bigmodel.cn/api/paas/v4/chat/completions",
#     headers={"Authorization": f"Bearer {api_key}"},
#     json={
#         "model": "glm-4-flash",
#         "messages": [{"role": "user", "content": "你好，用一句话介绍你自己"}],
#     },
# )
# print(r.status_code)
# data = r.json()
# print(data)

import os
import requests

api_key = os.environ.get("ZHIPU_API_KEY")
messages = [{"role": "system", "content": "你是一个简洁的助手，回答不超过三句话。"}]

while True:
    q = input("你：")
    if q == "q":
        break
    if not q.strip():
        continue
    messages.append({"role": "user", "content": q})
    try:
        r = requests.post(
            "https://open.bigmodel.cn/api/paas/v4/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={"model": "glm-4-flash", "messages": messages},
            timeout=30,
        )
        data = r.json()
        reply = data["choices"][0]["message"]["content"]
    except Exception as e:
        print("出错了：", e)
        continue
    print("AI:", reply)
    messages.append({"role": "assistant", "content": reply})    