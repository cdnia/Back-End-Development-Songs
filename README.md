# Back-End-Development-Songs

A MongoDB-backed Flask RESTful microservice for managing song records and
lyrics for the IBM Back-end Application Development Capstone Project.

## Environment Setup

- Repository created from the provided IBM starter template.
- Development environment initialized using `bin/setup.sh`.
- Python version: 3.9.x.
- Virtual environment: `~/backend-songs-venv`.
- Database: MongoDB.
- Database driver: PyMongo.

## Overview

The service provides endpoints for listing, retrieving, creating, updating,
and deleting song records. Each song contains a public integer identifier,
a title, and lyrics.

Song records are stored in the `songs` collection of the `songs` MongoDB
database. The initial dataset is provided in `backend/data/songs.json`.

## API Endpoints

| Method | Endpoint | Description | Success status |
|--------|----------|-------------|----------------|
| GET | `/health` | Check application liveness | 200 OK |
| GET | `/count` | Count song documents | 200 OK |
| GET | `/song` | List all songs | 200 OK |
| GET | `/song/<id>` | Retrieve a song by ID | 200 OK |
| POST | `/song` | Create a song record | 201 Created |
| PUT | `/song/<id>` | Update song title or lyrics | 201 Created / 200 OK |
| DELETE | `/song/<id>` | Delete a song record | 204 No Content |

The API preserves the course-specific HTTP 302 response for duplicate
song identifiers and its HTTP 201 response when an existing song is
modified.

## MongoDB Configuration

Configure the following environment variables before starting the
application:

| Variable | Description |
|----------|-------------|
| `MONGODB_SERVICE` | MongoDB hostname |
| `MONGODB_PORT` | MongoDB port, defaulting to 27017 |
| `MONGODB_USERNAME` | Database username |
| `MONGODB_PASSWORD` | Database password |

Database credentials must be supplied through the execution environment
and must never be committed to the repository.

## Running the Service

After configuring MongoDB and activating the Python virtual environment,
start the Flask development server from the project root:

```bash
FLASK_APP=app python -m flask run --debugger --reload
```

The service is available locally on port 5000.

## Testing

Run the supplied health endpoint test:

```bash
python -m pytest
```

The remaining REST API operations can be verified through HTTP requests
using curl.

## Data Persistence

Unlike an in-memory dataset, song records persist in MongoDB across
application restarts.

The initial dataset is inserted when the songs collection does not yet
exist. Existing records are preserved when the application reloads or
restarts.

A unique index on the public integer identifier prevents duplicate song
records.
