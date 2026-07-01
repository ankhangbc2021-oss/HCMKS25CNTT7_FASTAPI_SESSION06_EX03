from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel
from typing import Optional

app = FastAPI()

rooms = [
    {
        "id": 1,
        "code": "R101",
        "name": "Room 101",
        "capacity": 30,
        "status": "AVAILABLE",
    },
    {
        "id": 2,
        "code": "R102",
        "name": "Room 102",
        "capacity": 20,
        "status": "AVAILABLE",
    },
    {
        "id": 3,
        "code": "R103",
        "name": "Room 103",
        "capacity": 40,
        "status": "MAINTENANCE",
    },
]

room_bookings = [
    {
        "id": 1,
        "room_id": 1,
        "class_name": "Python Basic",
        "student_count": 25,
        "date": "2026-07-01",
        "slot": "MORNING",
    }
]


class RoomCreate(BaseModel):
    code: str
    name: str
    capacity: int
    status: str


class RoomBookingCreate(BaseModel):
    room_id: int
    class_name: str
    student_count: int
    date: str
    slot: str


@app.post("/rooms", status_code=status.HTTP_201_CREATED)
def create_room(room: RoomCreate):
    # Kiểm tra trùng code
    for r in rooms:
        if r["code"] == room.code:
            raise HTTPException(status_code=400, detail="Room code already exists")
    if not room.name.strip():
        raise HTTPException(status_code=400, detail="Room name cannot be empty")
    if room.capacity <= 0:
        raise HTTPException(status_code=400, detail="Capacity must be greater than 0")
    if room.status not in ["AVAILABLE", "IN_USE", "MAINTENANCE"]:
        raise HTTPException(status_code=400, detail="Invalid room status")
    new_room = {
        "id": len(rooms) + 1,
        "code": room.code,
        "name": room.name,
        "capacity": room.capacity,
        "status": room.status,
    }
    rooms.append(new_room)
    return {"message": "Room created successfully", "data": new_room}


@app.get("/rooms")
def list_rooms(
    keyword: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    min_capacity: Optional[int] = Query(None),
):
    result = rooms
    if keyword:
        result = [
            r
            for r in result
            if keyword.lower() in r["code"].lower()
            or keyword.lower() in r["name"].lower()
        ]
    if status:
        result = [r for r in result if r["status"] == status]
    if min_capacity is not None:
        result = [r for r in result if r["capacity"] >= min_capacity]
    return {"data": result}


@app.get("/rooms/{room_id}")
def get_room(room_id: int):
    room = next((r for r in rooms if r["id"] == room_id), None)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    return {"data": room}


@app.put("/rooms/{room_id}")
def update_room(room_id: int, room: RoomCreate):
    existing_room = next((r for r in rooms if r["id"] == room_id), None)
    if not existing_room:
        raise HTTPException(status_code=404, detail="Room not found")
    for r in rooms:
        if r["code"] == room.code and r["id"] != room_id:
            raise HTTPException(status_code=400, detail="Room code already exists")
    if not room.name.strip():
        raise HTTPException(status_code=400, detail="Room name cannot be empty")
    if room.capacity <= 0:
        raise HTTPException(status_code=400, detail="Capacity must be greater than 0")
    if room.status not in ["AVAILABLE", "IN_USE", "MAINTENANCE"]:
        raise HTTPException(status_code=400, detail="Invalid room status")
    existing_room.update(
        {
            "code": room.code,
            "name": room.name,
            "capacity": room.capacity,
            "status": room.status,
        }
    )
    return {"message": "Room updated successfully", "data": existing_room}


@app.delete("/rooms/{room_id}")
def delete_room(room_id: int):
    room = next((r for r in rooms if r["id"] == room_id), None)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    rooms.remove(room)
    return {"message": "Room deleted successfully"}


@app.post("/room-bookings", status_code=status.HTTP_201_CREATED)
def create_booking(booking: RoomBookingCreate):
    room = next((r for r in rooms if r["id"] == booking.room_id), None)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    if room["status"] != "AVAILABLE":
        raise HTTPException(status_code=400, detail="Room is not available")
    if booking.student_count <= 0:
        raise HTTPException(
            status_code=400, detail="Student count must be greater than 0"
        )
    if booking.student_count > room["capacity"]:
        raise HTTPException(
            status_code=400, detail="Student count exceeds room capacity"
        )
    if booking.slot not in ["MORNING", "AFTERNOON", "EVENING"]:
        raise HTTPException(status_code=400, detail="Invalid slot")
    for rb in room_bookings:
        if (
            rb["room_id"] == booking.room_id
            and rb["date"] == booking.date
            and rb["slot"] == booking.slot
        ):
            raise HTTPException(
                status_code=400, detail="Room already booked for this date and slot"
            )
    new_booking = {
        "id": len(room_bookings) + 1,
        "room_id": booking.room_id,
        "class_name": booking.class_name,
        "student_count": booking.student_count,
        "date": booking.date,
        "slot": booking.slot,
    }
    room_bookings.append(new_booking)
    return {"message": "Booking created successfully", "data": new_booking}


@app.get("/room-bookings")
def list_bookings():
    return {"data": room_bookings}
