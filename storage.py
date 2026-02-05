"""
Local storage layer using SQLite - used when AWS credentials are not configured.
Mimics DynamoDB-style interface so app.py can use the same code path.
"""
import sqlite3


class ConditionalCheckFailedException(Exception):
    """Raised when condition check fails (local storage)."""
    pass
import json
import os
from contextlib import contextmanager

DB_PATH = os.path.join(os.path.dirname(__file__), 'movie_magic_local.db')

SAMPLE_MOVIES = [
    {'movie_id': 'MOV001', 'title': 'The Dark Knight', 'genre': 'Action', 'city': 'New York',
     'language': 'English', 'rating': 'PG-13', 'showtimes': ['10:00 AM', '2:00 PM', '6:00 PM', '9:30 PM'],
     'total_seats': 100, 'available_seats': [f'R{i}C{j}' for i in range(1, 11) for j in range(1, 11)]},
    {'movie_id': 'MOV002', 'title': 'Inception', 'genre': 'Sci-Fi', 'city': 'New York',
     'language': 'English', 'rating': 'PG-13', 'showtimes': ['11:00 AM', '3:00 PM', '7:00 PM', '10:30 PM'],
     'total_seats': 100, 'available_seats': [f'R{i}C{j}' for i in range(1, 11) for j in range(1, 11)]},
    {'movie_id': 'MOV003', 'title': 'The Matrix', 'genre': 'Sci-Fi', 'city': 'Los Angeles',
     'language': 'English', 'rating': 'R', 'showtimes': ['12:00 PM', '4:00 PM', '8:00 PM'],
     'total_seats': 100, 'available_seats': [f'R{i}C{j}' for i in range(1, 11) for j in range(1, 11)]},
    {'movie_id': 'MOV004', 'title': 'Interstellar', 'genre': 'Sci-Fi', 'city': 'Los Angeles',
     'language': 'English', 'rating': 'PG-13', 'showtimes': ['1:00 PM', '5:00 PM', '9:00 PM'],
     'total_seats': 100, 'available_seats': [f'R{i}C{j}' for i in range(1, 11) for j in range(1, 11)]},
    {'movie_id': 'MOV005', 'title': 'Pulp Fiction', 'genre': 'Crime', 'city': 'Chicago',
     'language': 'English', 'rating': 'R', 'showtimes': ['2:00 PM', '6:00 PM', '10:00 PM'],
     'total_seats': 100, 'available_seats': [f'R{i}C{j}' for i in range(1, 11) for j in range(1, 11)]},
    {'movie_id': 'MOV006', 'title': 'The Godfather', 'genre': 'Crime', 'city': 'Chicago',
     'language': 'English', 'rating': 'R', 'showtimes': ['3:00 PM', '7:00 PM', '11:00 PM'],
     'total_seats': 100, 'available_seats': [f'R{i}C{j}' for i in range(1, 11) for j in range(1, 11)]},
]


@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    """Create tables and seed sample movies if empty."""
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                email TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                password TEXT NOT NULL,
                created_at TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS movies (
                movie_id TEXT PRIMARY KEY,
                title TEXT,
                genre TEXT,
                city TEXT,
                language TEXT,
                rating TEXT,
                showtimes TEXT,
                total_seats INTEGER,
                available_seats TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                booking_id TEXT PRIMARY KEY,
                user_email TEXT,
                movie_id TEXT,
                movie_name TEXT,
                date TEXT,
                time TEXT,
                seat_numbers TEXT,
                total_amount INTEGER,
                booking_date TEXT
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_bookings_user ON bookings(user_email)")
        # Seed movies if empty
        cur = conn.execute("SELECT COUNT(*) FROM movies")
        if cur.fetchone()[0] == 0:
            for m in SAMPLE_MOVIES:
                conn.execute(
                    """INSERT INTO movies (movie_id, title, genre, city, language, rating, showtimes, total_seats, available_seats)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (m['movie_id'], m['title'], m['genre'], m['city'], m['language'], m['rating'],
                     json.dumps(m['showtimes']), m['total_seats'], json.dumps(m['available_seats']))
                )
            print("[Local mode] Sample movies seeded.")


def _row_to_item(row, table):
    if row is None:
        return None
    d = dict(row)
    if table == 'movies' and 'showtimes' in d and isinstance(d['showtimes'], str):
        d['showtimes'] = json.loads(d['showtimes'])
    if table == 'movies' and 'available_seats' in d and isinstance(d['available_seats'], str):
        d['available_seats'] = json.loads(d['available_seats'])
    if table == 'bookings' and 'seat_numbers' in d and isinstance(d['seat_numbers'], str):
        d['seat_numbers'] = json.loads(d['seat_numbers'])
    return d


class LocalUsersTable:
    def get_item(self, Key):
        with get_conn() as conn:
            row = conn.execute("SELECT * FROM users WHERE email = ?", (Key['email'],)).fetchone()
            item = _row_to_item(row, 'users')
            return {'Item': item} if item else {}

    def put_item(self, Item):
        with get_conn() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO users (email, name, password, created_at) VALUES (?, ?, ?, ?)",
                (Item['email'], Item['name'], Item['password'], Item.get('created_at'))
            )


class LocalMoviesTable:
    def get_item(self, Key):
        with get_conn() as conn:
            row = conn.execute("SELECT * FROM movies WHERE movie_id = ?", (Key['movie_id'],)).fetchone()
            item = _row_to_item(row, 'movies')
            return {'Item': item} if item else {}

    def scan(self, FilterExpression=None, ExpressionAttributeValues=None, ExpressionAttributeNames=None,
             ProjectionExpression=None):
        with get_conn() as conn:
            rows = conn.execute("SELECT * FROM movies").fetchall()
        items = [_row_to_item(dict(r), 'movies') for r in rows]
        if FilterExpression and ExpressionAttributeValues:
            # Simple filter: city = :city and/or genre = :genre
            if ':city' in ExpressionAttributeValues:
                items = [i for i in items if i.get('city') == ExpressionAttributeValues[':city']]
            if ':genre' in ExpressionAttributeValues:
                items = [i for i in items if i.get('genre') == ExpressionAttributeValues[':genre']]
        if ProjectionExpression:
            # e.g. 'city, #g' -> keep only city and genre
            keys = [k.strip().strip('#') for k in ProjectionExpression.split(',')]
            keys = [k if k != 'g' else 'genre' for k in keys]
            items = [{k: i.get(k) for k in keys if k in i} for i in items]
        return {'Items': items}

    def update_item(self, Key, UpdateExpression, ConditionExpression, ExpressionAttributeValues):
        # Condition: available_seats = :old_seats; Update: SET available_seats = :seats
        old_seats_set = set(ExpressionAttributeValues[':old_seats'])
        new_seats_list = ExpressionAttributeValues[':seats']
        new_seats_json = json.dumps(new_seats_list)
        with get_conn() as conn:
            cur = conn.execute(
                "SELECT available_seats FROM movies WHERE movie_id = ?", (Key['movie_id'],)
            )
            row = cur.fetchone()
            if not row:
                raise Exception("Movie not found")
            current = set(json.loads(row[0]))
            if current != old_seats_set:
                raise ConditionalCheckFailedException()
            conn.execute(
                "UPDATE movies SET available_seats = ? WHERE movie_id = ?",
                (new_seats_json, Key['movie_id'])
            )


class LocalBookingsTable:
    def get_item(self, Key):
        with get_conn() as conn:
            row = conn.execute(
                "SELECT * FROM bookings WHERE booking_id = ?", (Key['booking_id'],)
            ).fetchone()
            item = _row_to_item(dict(row), 'bookings') if row else None
            return {'Item': item} if item else {}

    def put_item(self, Item):
        with get_conn() as conn:
            conn.execute(
                """INSERT INTO bookings (booking_id, user_email, movie_id, movie_name, date, time, seat_numbers, total_amount, booking_date)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (Item['booking_id'], Item['user_email'], Item['movie_id'], Item['movie_name'],
                 Item['date'], Item['time'], json.dumps(Item['seat_numbers']),
                 Item['total_amount'], Item['booking_date'])
            )

    def query(self, IndexName=None, KeyConditionExpression=None, ExpressionAttributeValues=None):
        if IndexName == 'user-email-index' and ExpressionAttributeValues:
            email = ExpressionAttributeValues.get(':email')
            with get_conn() as conn:
                rows = conn.execute("SELECT * FROM bookings WHERE user_email = ?", (email,)).fetchall()
            items = [_row_to_item(dict(r), 'bookings') for r in rows]
            return {'Items': items}
        return {'Items': []}

    def scan(self, FilterExpression=None, ExpressionAttributeValues=None):
        with get_conn() as conn:
            rows = conn.execute("SELECT * FROM bookings").fetchall()
        items = [_row_to_item(dict(r), 'bookings') for r in rows]
        if FilterExpression and ExpressionAttributeValues and ':email' in ExpressionAttributeValues:
            items = [i for i in items if i.get('user_email') == ExpressionAttributeValues[':email']]
        return {'Items': items}
