import json
import os
import time
from fastapi import FastAPI
from pydantic import BaseModel

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

DATA_FILE = "records.json"

def load_records():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, encoding="utf-8") as f:
            return json.load(f)
    return []

def save_records():
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False)

records = load_records()

@app.get("/")
def home():
    return {"message": "Hello"}

@app.get("/records")
def get_records():
    return records

class RecordIn(BaseModel):
    topic: str
    hours: float
    date: str

@app.post("/records")
def add_record(r: RecordIn):
    new = {"id": int(time.time() * 1000), "topic": r.topic, "hours": r.hours, "date": r.date}
    records.append(new)
    save_records()
    return new

@app.delete("/records/{record_id}")
def delete_record(record_id: int):
    global records
    records = [r for r in records if r["id"] != record_id]
    save_records()
    return {"ok": True}
