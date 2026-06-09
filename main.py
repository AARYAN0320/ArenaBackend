from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import json
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_FILE = "database.json"

def load_db():
    if not os.path.exists(DB_FILE):
        return {"users": [], "bookings": []}
    with open(DB_FILE, "r") as f:
        return json.load(f)

def save_db(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=2)

class User(BaseModel):
    name: str
    phone: str
    password: str

class LoginData(BaseModel):
    phone: str
    password: str

class Booking(BaseModel):
    user_phone: str
    arena_name: str
    arena_emoji: str
    slot: str
    price: str

@app.get("/")
def root():
    return {"message": "ArenaBook API is running!"}

@app.post("/signup")
def signup(user: User):
    db = load_db()
    for u in db["users"]:
        if u["phone"] == user.phone:
            raise HTTPException(status_code=400, detail="Phone already registered!")
    db["users"].append(user.dict())
    save_db(db)
    return {"message": "Account created!", "name": user.name, "phone": user.phone}

@app.post("/login")
def login(data: LoginData):
    db = load_db()
    for u in db["users"]:
        if u["phone"] == data.phone and u["password"] == data.password:
            return {"message": "Login successful!", "name": u["name"], "phone": u["phone"]}
    raise HTTPException(status_code=401, detail="Wrong phone or password!")

@app.post("/book")
def book_slot(booking: Booking):
    db = load_db()
    for b in db["bookings"]:
        if b["arena_name"] == booking.arena_name and b["slot"] == booking.slot:
            raise HTTPException(status_code=400, detail="Slot already booked!")
    import random
    booking_data = booking.dict()
    booking_data["booking_id"] = f"AB{random.randint(1000,9999)}"
    db["bookings"].append(booking_data)
    save_db(db)
    return {"message": "Booking confirmed!", "booking_id": booking_data["booking_id"]}

@app.get("/bookings/{phone}")
def get_bookings(phone: str):
    db = load_db()
    user_bookings = [b for b in db["bookings"] if b["user_phone"] == phone]
    return {"bookings": user_bookings}

@app.get("/slots/{arena_name}")
def get_slots(arena_name: str):
    db = load_db()
    booked = [b["slot"] for b in db["bookings"] if b["arena_name"] == arena_name]
    return {"booked_slots": booked}