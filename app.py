import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from pymongo import MongoClient
from bson.objectid import ObjectId
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "super_secret_key")  # Needed for flash messages and sessions

# --- Database Setup ---
# Connect to MongoDB
MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017/")
client = MongoClient(MONGO_URI)
db = client["college_events_db"]

# Collections
users_col = db["users"]
events_col = db["events"]
registrations_col = db["registrations"]

# --- Routes ---

@app.route("/")
def index():
    # If already logged in, go directly to dashboard
    if "user_id" in session:
        return redirect(url_for("events"))
    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")
        role = request.form.get("role")  # student or admin

        # Check if user already exists
        if users_col.find_one({"email": email}):
            flash("Email already registered!", "error")
            return redirect(url_for("register"))

        # Hash password for simple security
        hashed_password = generate_password_hash(password)

        # Insert new user into the database
        users_col.insert_one({
            "name": name,
            "email": email,
            "password": hashed_password,
            "role": role
        })
        flash("Registration successful! Please login.", "success")
        return redirect(url_for("index"))

    return render_template("register.html")

@app.route("/login", methods=["POST"])
def login():
    email = request.form.get("email")
    password = request.form.get("password")

    # Find the user by email
    user = users_col.find_one({"email": email})
    
    # Check if user exists and password is correct
    if user and check_password_hash(user["password"], password):
        # Store user info in session
        session["user_id"] = str(user["_id"])
        session["name"] = user["name"]
        session["role"] = user["role"]
        return redirect(url_for("events"))
    else:
        flash("Invalid email or password", "error")
        return redirect(url_for("index"))

@app.route("/logout")
def logout():
    # Clear the session memory
    session.clear()
    return redirect(url_for("index"))

@app.route("/events")
def events():
    # Ensure user is logged in
    if "user_id" not in session:
        return redirect(url_for("index"))
    
    # Fetch all events from DB
    all_events = list(events_col.find())
    
    user_registrations = []
    
    # If a student, check which events they have registered for
    if session.get("role") == "student":
        # Get registration entries for the student
        regs = list(registrations_col.find({"user_id": session["user_id"]}))
        registered_event_ids = [r["event_id"] for r in regs]
        
        # Get actual event documents for the student's registered events
        user_registrations = list(events_col.find({"_id": {"$in": [ObjectId(eid) for eid in registered_event_ids]}}))
        
        # Tag events that are already registered so we can disable the register button
        for event in all_events:
            event["is_registered"] = str(event["_id"]) in registered_event_ids

    return render_template("dashboard.html", events=all_events, registered_events=user_registrations)

@app.route("/add_event", methods=["GET", "POST"])
def add_event():
    # Extra protection to ensure only admins can access
    if "user_id" not in session or session.get("role") != "admin":
        flash("Access denied! Admins only.", "error")
        return redirect(url_for("events"))

    if request.method == "POST":
        title = request.form.get("title")
        description = request.form.get("description")
        date = request.form.get("date")
        location = request.form.get("location")

        # Insert new event into the database
        events_col.insert_one({
            "title": title,
            "description": description,
            "date": date,
            "location": location
        })
        flash("Event added successfully!", "success")
        return redirect(url_for("events"))

    return render_template("add_event.html")

@app.route("/register_event/<event_id>")
def register_event(event_id):
    # Only students should register for events
    if "user_id" not in session or session.get("role") != "student":
        flash("Only students can register for events.", "error")
        return redirect(url_for("events"))

    user_id = session["user_id"]

    # Check if the student hasn't already registered
    if registrations_col.find_one({"user_id": user_id, "event_id": event_id}):
        flash("You are already registered for this event.", "info")
    else:
        # Create a new registration document linking the user and event
        registrations_col.insert_one({
            "user_id": user_id,
            "event_id": event_id
        })
        flash("Successfully registered for the event!", "success")

    return redirect(url_for("events"))

if __name__ == "__main__":
    app.run(debug=True)
