from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")
db = client["college_events_db"]

# Clear existing events
db.events.drop()

events = [
    {
        "title": "Tech Symposium 2026",
        "description": "Annual college technology symposium featuring coding competitions.",
        "date": "2026-05-15T10:00",
        "location": "Main Auditorium"
    },
    {
        "title": "Cultural Fest - Rhythm",
        "description": "Music, dance, and drama performances by the college societies.",
        "date": "2026-05-20T17:00",
        "location": "Open Air Theatre"
    },
    {
        "title": "Career Fair Setup",
        "description": "Meet and network with top companies for placements.",
        "date": "2026-06-05T09:00",
        "location": "College Ground"
    }
]

# Insert records
db.events.insert_many(events)
print("Sample events inserted successfully!")
