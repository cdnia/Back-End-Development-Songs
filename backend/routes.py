from . import app
import os
import json
import pymongo
from flask import jsonify, request, make_response, abort, url_for  # noqa; F401
from pymongo import MongoClient
from bson import json_util
from pymongo.errors import OperationFailure
from pymongo.results import InsertOneResult
from bson.objectid import ObjectId
import sys

SITE_ROOT = os.path.realpath(os.path.dirname(__file__))
json_url = os.path.join(SITE_ROOT, "data", "songs.json")
songs_list: list = json.load(open(json_url))

# client = MongoClient(
#     f"mongodb://{app.config['MONGO_USERNAME']}:{app.config['MONGO_PASSWORD']}@localhost")
mongodb_service = os.environ.get('MONGODB_SERVICE')
mongodb_username = os.environ.get('MONGODB_USERNAME')
mongodb_password = os.environ.get('MONGODB_PASSWORD')
mongodb_port = os.environ.get('MONGODB_PORT')

print(f'The value of MONGODB_SERVICE is: {mongodb_service}')

if mongodb_service == None:
    app.logger.error('Missing MongoDB server in the MONGODB_SERVICE variable')
    # abort(500, 'Missing MongoDB server in the MONGODB_SERVICE variable')
    sys.exit(1)

if mongodb_username and mongodb_password:
    url = f"mongodb://{mongodb_username}:{mongodb_password}@{mongodb_service}"
else:
    url = f"mongodb://{mongodb_service}"


print(f"connecting to url: {url}")

try:
    client = MongoClient(url)
except OperationFailure as e:
    app.logger.error(f"Authentication error: {str(e)}")

db = client.songs
db.songs.drop()
db.songs.insert_many(songs_list)

def parse_json(data):
    return json.loads(json_util.dumps(data))

######################################################################
# INSERT CODE HERE
######################################################################

@app.route("/health", methods=["GET"])
def healthz():
    """Report service liveness."""
    return jsonify(status="OK"), 200


@app.route("/count", methods=["GET"])
def count():
    """Return the number of songs in the collection."""
    return {"count": db.songs.count_documents({})}, 200


@app.route("/song", methods=["GET"])
def songs():
    """Return all songs in the collection."""
    results = list(db.songs.find({}))
    return {"songs": parse_json(results)}, 200

@app.route("/song/<int:id>", methods=["GET"])
def get_song_by_id(id):
    """Retrieve a song by its public integer identifier."""
    song = db.songs.find_one({"id": id})

    if song is None:
        return {"message": f"song with id {id} not found"}, 404

    return parse_json(song), 200


@app.route("/song", methods=["POST"])
def create_song():
    """Create a song and reject a duplicate public identifier."""
    song_in = request.get_json(silent=True)

    if (
        not isinstance(song_in, dict)
        or set(song_in) != {"id", "title", "lyrics"}
        or type(song_in["id"]) is not int
        or song_in["id"] < 0
        or not isinstance(song_in["title"], str)
        or not isinstance(song_in["lyrics"], str)
    ):
        return {"message": "invalid song"}, 400

    duplicate_response = {
        "Message": f"song with id {song_in['id']} already present"
    }

    if db.songs.find_one({"id": song_in["id"]}) is not None:
        return duplicate_response, 302

    try:
        result = db.songs.insert_one(song_in)

    except DuplicateKeyError:
        return duplicate_response, 302

    return {"inserted id": parse_json(result.inserted_id)}, 201

@app.route("/song/<int:id>", methods=["PUT"])
def update_song(id):
    """Update song title or lyrics without changing its identifier."""
    song = db.songs.find_one({"id": id})

    if song is None:
        return {"message": "song not found"}, 404

    song_in = request.get_json(silent=True)

    if (
        not isinstance(song_in, dict)
        or not song_in
        or not set(song_in).issubset({"title", "lyrics"})
        or any(not isinstance(value, str) for value in song_in.values())
    ):
        return {"message": "invalid song"}, 400

    result = db.songs.update_one({"id": id}, {"$set": song_in})

    if result.matched_count == 0:
        return {"message": "song not found"}, 404

    if result.modified_count == 0:
        return {"message": "song found, but nothing updated"}, 200

    updated_song = db.songs.find_one({"id": id})

    if updated_song is None:
        return {"message": "song not found"}, 404

    return parse_json(updated_song), 201

@app.route("/song/<int:id>", methods=["DELETE"])
def delete_song(id):
    """Delete a song by its public identifier."""
    result = db.songs.delete_one({"id": id})

    if result.deleted_count == 0:
        return {"message": "song not found"}, 404

    return "", 204

