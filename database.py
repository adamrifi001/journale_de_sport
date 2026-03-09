import sqlite3
from datetime import datetime

class Database:
    def __init__(self):
        try:
            self.conn = sqlite3.connect('sports_journal.db', check_same_thread=False)
            self.create_tables()
        except Exception as e:
            print(f"Database initialization error: {e}")
            raise

    def create_tables(self):
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS activities (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    exercise_type TEXT NOT NULL,
                    duration INTEGER NOT NULL,
                    distance REAL,
                    calories INTEGER,
                    notes TEXT
                )
            ''')
            self.conn.commit()
        except Exception as e:
            print(f"Table creation error: {e}")
            raise

    def add_activity(self, date, exercise_type, duration, distance=None, calories=None, notes=None):
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                INSERT INTO activities (date, exercise_type, duration, distance, calories, notes)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (date, exercise_type, duration, distance, calories, notes))
            self.conn.commit()
            return cursor.lastrowid
        except Exception as e:
            print(f"Add activity error: {e}")
            self.conn.rollback()
            raise

    def update_activity(self, id, date, exercise_type, duration, distance=None, calories=None, notes=None):
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                UPDATE activities 
                SET date=?, exercise_type=?, duration=?, distance=?, calories=?, notes=?
                WHERE id=?
            ''', (date, exercise_type, duration, distance, calories, notes, id))
            self.conn.commit()
        except Exception as e:
            print(f"Update activity error: {e}")
            self.conn.rollback()
            raise

    def delete_activity(self, id):
        try:
            cursor = self.conn.cursor()
            cursor.execute('DELETE FROM activities WHERE id=?', (id,))
            self.conn.commit()
        except Exception as e:
            print(f"Delete activity error: {e}")
            self.conn.rollback()
            raise

    def get_all_activities(self):
        try:
            cursor = self.conn.cursor()
            cursor.execute('SELECT * FROM activities ORDER BY date DESC')
            return cursor.fetchall()
        except Exception as e:
            print(f"Get all activities error: {e}")
            raise

    def get_filtered_activities(self, start_date=None, end_date=None, exercise_type=None):
        try:
            cursor = self.conn.cursor()
            query = 'SELECT * FROM activities WHERE 1=1'
            params = []

            if start_date:
                query += ' AND date >= ?'
                params.append(start_date)
            if end_date:
                query += ' AND date <= ?'
                params.append(end_date)
            if exercise_type:
                query += ' AND exercise_type = ?'
                params.append(exercise_type)

            query += ' ORDER BY date DESC'
            cursor.execute(query, params)
            return cursor.fetchall()
        except Exception as e:
            print(f"Get filtered activities error: {e}")
            raise

    def get_exercise_types(self):
        try:
            cursor = self.conn.cursor()
            cursor.execute('SELECT DISTINCT exercise_type FROM activities')
            return [row[0] for row in cursor.fetchall()]
        except Exception as e:
            print(f"Get exercise types error: {e}")
            raise

    def __del__(self):
        if hasattr(self, 'conn'):
            self.conn.close()