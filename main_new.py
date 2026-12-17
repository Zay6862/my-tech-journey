import json
import os
import time
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

@app.middleware("http")
async def check_password(request: Request, call_next):
    if request.method == "OPTIONS" or request.url.path == "/ask_demo":
        return await call_next(request)
    if request.headers.get("x-password") != os.environ.get("APP_PASSWORD", ""):
        return JSONResponse({"error": "unauthorized"}, status_code=401)
    return await call_next(request)

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

import sqlite3

def db():
    conn = sqlite3.connect("app.db")
    conn.row_factory = sqlite3.Row
    return conn

conn = db()
conn.execute("CREATE TABLE IF NOT EXISTS records (id INTEGER PRIMARY KEY, topic TEXT, hours REAL, date TEXT)")
# migrate old json once
if conn.execute("SELECT COUNT(*) FROM records").fetchone()[0] == 0 and os.path.exists("records.json"):
    for r in json.load(open("records.json", encoding="utf-8")):
        conn.execute("INSERT OR IGNORE INTO records VALUES (?, ?, ?, ?)", (r["id"], r["topic"], r["hours"], r["date"]))
    conn.commit()
conn.close()

@app.get("/")
def home():
    return {"message": "Hello"}

@app.get("/records")
def get_records():
    conn = db()
    rows = conn.execute("SELECT * FROM records").fetchall()
    conn.close()
    return [dict(r) for r in rows]

class RecordIn(BaseModel):
    topic: str
    hours: float
    date: str

@app.post("/records")
def add_record(r: RecordIn):
    new = {"id": int(time.time() * 1000), "topic": r.topic, "hours": r.hours, "date": r.date}
    conn = db()
    conn.execute("INSERT INTO records VALUES (?, ?, ?, ?)", (new["id"], new["topic"], new["hours"], new["date"]))
    conn.commit()
    conn.close()
    return new

@app.delete("/records/{record_id}")
def delete_record(record_id: int):
    conn = db()
    conn.execute("DELETE FROM records WHERE id = ?", (record_id,))
    conn.commit()
    conn.close()
    return {"ok": True}

import requests

class ChatIn(BaseModel):
    message: str

@app.post("/chat")
def chat(c: ChatIn):
    key = os.environ.get("ZHIPU_API_KEY", "")
    r = requests.post(
        "https://open.bigmodel.cn/api/paas/v4/chat/completions",
        headers={"Authorization": "Bearer " + key},
        json={"model": "glm-4-flash", "messages": [{"role": "user", "content": c.message}]},
        timeout=30,
    )
    data = r.json()
    return {"reply": data["choices"][0]["message"]["content"]}

class ChatHistoryIn(BaseModel):
    messages: list

@app.post("/chat2")
def chat2(c: ChatHistoryIn):
    key = os.environ.get("ZHIPU_API_KEY", "")
    r = requests.post(
        "https://open.bigmodel.cn/api/paas/v4/chat/completions",
        headers={"Authorization": "Bearer " + key},
        json={"model": "glm-4-flash", "messages": [{"role": "system", "content": "你是一个耐心的学习导师，用简单的话解释概念，多举例子。"}] + c.messages},
        timeout=30,
    )
    data = r.json()
    return {"reply": data["choices"][0]["message"]["content"]}

from fastapi.responses import StreamingResponse

@app.post("/chat_stream")
def chat_stream(c: ChatHistoryIn):
    key = os.environ.get("ZHIPU_API_KEY", "")
    def gen():
        with requests.post(
            "https://open.bigmodel.cn/api/paas/v4/chat/completions",
            headers={"Authorization": "Bearer " + key},
            json={"model": "glm-4-flash", "stream": True,
                  "messages": [{"role": "system", "content": "你是一个耐心的学习导师，用简单的话解释概念，多举例子。"}] + c.messages},
            stream=True, timeout=60,
        ) as r:
            for line in r.iter_lines():
                if not line:
                    continue
                text = line.decode("utf-8")
                if text.startswith("data: "):
                    text = text[6:]
                if text == "[DONE]":
                    break
                try:
                    chunk = json.loads(text)
                    delta = chunk["choices"][0]["delta"].get("content", "")
                    if delta:
                        yield delta
                except Exception:
                    pass
    return StreamingResponse(gen(), media_type="text/plain")


# Day 51: knowledge base
conn = db()
conn.execute("CREATE TABLE IF NOT EXISTS docs (id INTEGER PRIMARY KEY, title TEXT, content TEXT)")
conn.commit()
conn.close()

class DocIn(BaseModel):
    title: str
    content: str

@app.post("/docs_add")
def add_doc(d: DocIn):
    chunks = [c.strip() for c in d.content.split("\n\n") if c.strip()]
    conn = db()
    for c in chunks:
        conn.execute("INSERT INTO docs (title, content) VALUES (?, ?)", (d.title, c))
    conn.commit()
    conn.close()
    return {"ok": True, "chunks": len(chunks)}

@app.get("/docs_list")
def list_docs():
    conn = db()
    rows = conn.execute("SELECT id, title, content FROM docs").fetchall()
    conn.close()
    return [dict(r) for r in rows]

class AskIn(BaseModel):
    question: str

@app.post("/ask")
def ask(a: AskIn):
    conn = db()
    rows = conn.execute("SELECT title, content FROM docs").fetchall()
    conn.close()
    def score(row):
        return sum(1 for ch in set(a.question) if ch in row["content"])
    top = sorted(rows, key=score, reverse=True)[:3]
    context = "\n\n".join([r["title"] + ": " + r["content"] for r in top])
    key = os.environ.get("ZHIPU_API_KEY", "")
    r = requests.post(
        "https://open.bigmodel.cn/api/paas/v4/chat/completions",
        headers={"Authorization": "Bearer " + key},
        json={"model": "glm-4-flash", "messages": [
            {"role": "system", "content": "只根据下面资料回答，资料里没有就说不知道，不要编。\n\n" + context},
            {"role": "user", "content": a.question}]},
        timeout=30,
    )
    data = r.json()
    return {"reply": data["choices"][0]["message"]["content"], "sources": [r["title"] for r in top]}

@app.post("/ask_demo")
def ask_demo(a: AskIn):
    conn=db(); rows=conn.execute("SELECT title, content FROM docs WHERE title LIKE '演示%'").fetchall(); conn.close()
    context="\n\n".join([r["title"]+": "+r["content"] for r in rows])
    key=os.environ.get("ZHIPU_API_KEY","")
    r=requests.post("https://open.bigmodel.cn/api/paas/v4/chat/completions",headers={"Authorization":"Bearer "+key},
      json={"model":"glm-4-flash","messages":[{"role":"system","content":"你是奶茶店客服，只根据资料回答，没有就说不知道。\n\n"+context},{"role":"user","content":a.question}]},timeout=30)
    return {"reply": r.json()["choices"][0]["message"]["content"]}

conn=db()
conn.execute("CREATE TABLE IF NOT EXISTS inventory (id INTEGER PRIMARY KEY, name TEXT, buy_price REAL, buy_shipping REAL, target_price REAL, sold_price REAL, sell_shipping REAL, status TEXT, note TEXT)")
conn.commit(); conn.close()

class InvIn(BaseModel):
    name: str
    buy_price: float = 0
    buy_shipping: float = 0
    target_price: float = 0
    sold_price: float = 0
    sell_shipping: float = 10
    status: str = "在库"
    note: str = ""

@app.get("/inventory")
def list_inv():
    conn=db(); rows=conn.execute("SELECT * FROM inventory ORDER BY id DESC").fetchall(); conn.close()
    return [dict(r) for r in rows]

@app.post("/inventory")
def add_inv(i: InvIn):
    conn=db(); cur=conn.execute("INSERT INTO inventory (name,buy_price,buy_shipping,target_price,sold_price,sell_shipping,status,note) VALUES (?,?,?,?,?,?,?,?)",
      (i.name,i.buy_price,i.buy_shipping,i.target_price,i.sold_price,i.sell_shipping,i.status,i.note)); conn.commit(); conn.close()
    return {"ok": True, "id": cur.lastrowid}

@app.patch("/inventory/{inv_id}")
def upd_inv(inv_id: int, i: InvIn):
    conn=db(); conn.execute("UPDATE inventory SET name=?,buy_price=?,buy_shipping=?,target_price=?,sold_price=?,sell_shipping=?,status=?,note=? WHERE id=?",
      (i.name,i.buy_price,i.buy_shipping,i.target_price,i.sold_price,i.sell_shipping,i.status,i.note,inv_id)); conn.commit(); conn.close()
    return {"ok": True}

@app.delete("/inventory/{inv_id}")
def del_inv(inv_id: int):
    conn=db(); conn.execute("DELETE FROM inventory WHERE id=?", (inv_id,)); conn.commit(); conn.close()
    return {"ok": True}
