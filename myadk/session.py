from dataclasses import dataclass, field
from abc import ABC, abstractmethod
import threading
import sqlite3
import uuid
import json


# ==========================================================
# Session
# ==========================================================

@dataclass
class Session:
    session_id: str
    user_id: str
    state: dict = field(default_factory=dict)
    history: list = field(default_factory=list)

    # Only stores keys modified during current execution
    dirty_state: dict = field(default_factory=dict)

    def add_message(
        self,
        role: str,
        content: str
    ):
        self.history.append(
            {
                "role": role,
                "content": content
            }
        )

    def update_state(
        self,
        key,
        value
    ):
        self.state[key] = value
        self.dirty_state[key] = value

    def merge(self, other):

        # Merge only modified keys
        self.state.update(
            other.dirty_state
        )

        # Merge history without duplicates
        for message in other.history:
            if message not in self.history:
                self.history.append(message)

        return self

    def clear_dirty(self):
        self.dirty_state.clear()


# ==========================================================
# Storage Interface
# ==========================================================

class SessionStorage(ABC):

    @abstractmethod
    def save(self, session):
        pass

    @abstractmethod
    def load(
        self,
        user_id,
        session_id
    ):
        pass

    @abstractmethod
    def delete(
        self,
        user_id,
        session_id
    ):
        pass


# ==========================================================
# In Memory Storage
# ==========================================================

class InMemoryStorage(SessionStorage):

    def __init__(self):
        self.sessions = {}
        self.lock = threading.Lock()

    def save(self, session):

        key = (
            session.user_id,
            session.session_id
        )

        with self.lock:

            existing = self.sessions.get(key)

            if existing:
                existing.merge(session)
            else:
                self.sessions[key] = session

            session.clear_dirty()

    def load(
        self,
        user_id,
        session_id
    ):
        return self.sessions.get(
            (user_id, session_id)
        )

    def delete(
        self,
        user_id,
        session_id
    ):
        with self.lock:
            self.sessions.pop(
                (user_id, session_id),
                None
            )


# ==========================================================
# SQLite Storage
# ==========================================================

class SQLiteStorage(SessionStorage):

    def __init__(
        self,
        db_name="sessions.db"
    ):

        self.db_name = db_name

        self.lock = threading.Lock()

        conn = sqlite3.connect(
            self.db_name,
            check_same_thread=False
        )

        conn.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            user_id TEXT,
            session_id TEXT,
            state TEXT,
            history TEXT,
            PRIMARY KEY(user_id, session_id)
        )
        """)

        conn.commit()
        conn.close()

    def _get_connection(self):

        return sqlite3.connect(
            self.db_name,
            check_same_thread=False
        )

    def save(self, session):

        with self.lock:

            existing = self.load(
                session.user_id,
                session.session_id
            )

            if existing:
                existing.merge(session)
                session = existing

            conn = self._get_connection()

            conn.execute(
                """
                INSERT OR REPLACE INTO sessions
                (
                    user_id,
                    session_id,
                    state,
                    history
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    session.user_id,
                    session.session_id,
                    json.dumps(session.state),
                    json.dumps(session.history)
                )
            )

            conn.commit()
            conn.close()

            session.clear_dirty()

    def load(
        self,
        user_id,
        session_id
    ):

        conn = self._get_connection()

        cursor = conn.execute(
            """
            SELECT state, history
            FROM sessions
            WHERE user_id=?
            AND session_id=?
            """,
            (
                user_id,
                session_id
            )
        )

        row = cursor.fetchone()

        conn.close()

        if row is None:
            return None

        return Session(
            session_id=session_id,
            user_id=user_id,
            state=json.loads(row[0]),
            history=json.loads(row[1]),
            dirty_state={}
        )

    def delete(
        self,
        user_id,
        session_id
    ):

        with self.lock:

            conn = self._get_connection()

            conn.execute(
                """
                DELETE FROM sessions
                WHERE user_id=?
                AND session_id=?
                """,
                (
                    user_id,
                    session_id
                )
            )

            conn.commit()
            conn.close()


# ==========================================================
# Session Service
# ==========================================================

class SessionService:

    def __init__(
        self,
        storage
    ):
        self.storage = storage

    def create_session(
        self,
        user_id,
        initial_state=None
    ):

        initial_state = (
            initial_state or {}
        )

        session = Session(
            session_id=str(uuid.uuid4()),
            user_id=user_id,
            state=initial_state.copy(),
            dirty_state=initial_state.copy(),
            history=[]
        )

        self.storage.save(session)

        return session

    def get_session(
        self,
        user_id,
        session_id
    ):

        return self.storage.load(
            user_id,
            session_id
        )

    def save_session(
        self,
        session
    ):

        self.storage.save(session)

    def delete_session(
        self,
        user_id,
        session_id
    ):

        self.storage.delete(
            user_id,
            session_id
        )