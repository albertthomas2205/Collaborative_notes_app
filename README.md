Realtime Collaborative Notes App

Author: Albert Thomas | Role: Python Fullstack Developer

A real-time collaborative notes application that allows multiple users to create, edit, and share notes simultaneously with version control, live updates via WebSockets, and Redis caching for optimal performance.

Features

User Authentication: Secure login and registration with JWT (access & refresh tokens).

Real-time Collaboration: WebSocket-powered live editing and typing indicators.

Notes & Versioning:

Create, update, and delete notes.

Automatic versioning on updates.

Paginated version history.

Collaborators: Add collaborators to share notes and manage permissions.

Optimized Performance:

Redis caching for version history and live updates.

ASGI + Uvicorn for high-performance real-time handling.

Tech Stack

Backend: Django, Django REST Framework, Django Channels

Frontend: HTML, CSS, Vanilla JS

Database: PostgreSQL (or default SQLite)

Cache / PubSub: Redis

Real-time Server: ASGI + Uvicorn

Setup Instructions
Prerequisites

Python 3.10+

Redis server running locally

PostgreSQL (or SQLite for testing)

Installation

Clone the repository

git clone https://github.com/albertthomas2205/Collaborative_notes_app.git
cd Collaborative_notes_app


Create virtual environment & activate

python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate


Install dependencies

pip install -r requirements.txt


If requirements.txt is missing, generate it after installation:

pip freeze > requirements.txt


Apply migrations

python manage.py migrate


Create superuser (optional)

python manage.py createsuperuser


Run the server

uvicorn collab_notes.asgi:application --reload


The app will be accessible at http://127.0.0.1:8000/.

Usage

Open the frontend in a browser.

Register and login to create notes.

Click a note to open it in the editor.

Add collaborators to share notes.

View version history and restore previous versions.

Collaborators can edit notes simultaneously in real-time.

WebSocket

URL: /ws/notes/<note_id>/?username=<username>

Handles real-time content updates and typing indicators.

Project Structure
collab_notes/
│
├── collab_notes/       # Django project settings, ASGI config
├── notes/              # Notes app: models, views, serializers
├── templates/          # HTML templates
├── static/             # JS, CSS files
├── manage.py
└── requirements.txt

License

MIT License © Albert Thomas
