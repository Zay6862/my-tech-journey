import requests

r = requests.get("https://jsonplaceholder.typicode.com/users/1")
print(r.status_code)
date = r.json()
print(date["name"])
print(date["email"])

users = requests.get("https://jsonplaceholder.typicode.com/users").json()
for u in users:
    print(u["name"], u["address"]["city"])