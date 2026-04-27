# College Event Management System

A beginner-friendly project using Python (Flask) and MongoDB for managing college events.

## Features
* User Registration & Login (Student / Admin)
* View All Events
* Add New Events (Admin)
* Register for Events (Student)
* View Registered Events (Student)

## Prerequisites
1. **Python 3.x** installed.
2. **MongoDB** installed and running locally (`mongodb://localhost:27017/`).

## Setup Instructions

**1. Install Dependencies**
Open a terminal in this folder and run:
`pip install flask pymongo werkzeug`

**2. Insert Test Data (Optional)**
If you want some sample events to be present in the database before starting the app, run:
`python insert_test_data.py`

**3. Run the Application**
Start the development server by running:
`python app.py`

**4. Access the Application**
Open your web browser and navigate to:
`http://127.0.0.1:5000`

## Core Concepts (For Viva Preparation)
1. **app.py**: Contains all the backend logic and routing using Flask. We use standard `session` storage to remember if a user is logged in.
2. **MongoDB**: PyMongo is used as our driver to interact with the local DB named `college_events_db`. We have exactly three clear collections: `users`, `events`, and `registrations`.
3. **Templates**: Kept inside the `templates` folder, HTML pages use Jinja2 to dynamically render variables like `{{ event.title }}` inside loops like `{% for event in events %}`.
4. **Logic**: The system checks session roles (`admin` or `student`) to determine what features can be seen or interacted with.
