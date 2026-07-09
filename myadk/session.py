# import uuid
# from datetime import datetime


# class InMemorySession:

#     def __init__(
#         self,
#         session_id=None,
#         state=None
#     ):

#         self.session_id = session_id or str(uuid.uuid4())

#         # Conversation history
#         self.messages = []

#         # Shared variables
#         self.state = state or {}

#         # Metadata
#         self.created_at = datetime.now()
#         self.updated_at = datetime.now()

#     def add_message(self, message):

#         self.messages.append(message)

#         self.updated_at = datetime.now()

#     def get_messages(self):

#         return self.messages

#     def clear(self):

#         self.messages.clear()

#     def set_state(self, key, value):

#         self.state[key] = value

#     def get_state(self, key):

#         return self.state.get(key)

#     def __repr__(self):

#         return f"InMemorySession(id={self.session_id})"

# class InMemorySessionService:

#     def __init__(self):

#         self.sessions = {}

#     def create_session(
#         self,
#         session_id=None,
#         state=None
#     ):

#         session = InMemorySession(
#             session_id=session_id,
#             state=state
#         )

#         self.sessions[session.session_id] = session

#         return session

#     def get_session(
#         self,
#         session_id
#     ):

#         if session_id not in self.sessions:

#             return self.create_session(
#                 session_id=session_id
#             )

#         return self.sessions[session_id]

#     def delete_session(
#         self,
#         session_id
#     ):

#         self.sessions.pop(session_id, None)

#     def list_sessions(self):
#         return list(self.sessions.values())






from dataclasses import dataclass, field
import uuid
from abc import ABC, abstractmethod
import sqlite3
import json

@dataclass
class Session:
    session_id: str
    user_id: str
    state: dict = field(default_factory=dict)
    history: list = field(default_factory=list)

    def add_message(self, role: str, content: str):
        self.history.append(
            {
                "role": role,
                "content": content
            }
        )

    def update_state(self, key, value):
        self.state[key] = value





class SessionStorage(ABC):

    @abstractmethod
    def save(self, session):
        pass

    @abstractmethod
    def load(self, user_id, session_id):
        pass

    @abstractmethod
    def delete(self, user_id, session_id):
        pass


class InMemoryStorage(SessionStorage):

    def __init__(self):
        self.sessions = {}

    def save(self, session):
        key = (session.user_id, session.session_id)
        self.sessions[key] = session

    def load(self, user_id, session_id):
        return self.sessions.get(
            (user_id, session_id)
        )

    def delete(self, user_id, session_id):
        self.sessions.pop(
            (user_id, session_id),
            None
        )





class SQLiteStorage(SessionStorage):

    def __init__(self, db_name="sessions.db"):
        self.conn = sqlite3.connect(db_name)

        self.conn.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            user_id TEXT,
            session_id TEXT,
            state TEXT,
            history TEXT,
            PRIMARY KEY(user_id, session_id)
        )
        """)

        self.conn.commit()

    def save(self, session):

        self.conn.execute(
            """
            INSERT OR REPLACE INTO sessions
            (user_id, session_id, state, history)
            VALUES (?, ?, ?, ?)
            """,
            (
                session.user_id,
                session.session_id,
                json.dumps(session.state),
                json.dumps(session.history)
            )
        )

        self.conn.commit()

    def load(self, user_id, session_id):

        cursor = self.conn.execute(
            """
            SELECT state, history
            FROM sessions
            WHERE user_id=? AND session_id=?
            """,
            (user_id, session_id)
        )

        row = cursor.fetchone()

        if row is None:
            return None

        return Session(
            user_id=user_id,
            session_id=session_id,
            state=json.loads(row[0]),
            history=json.loads(row[1])
        )

    def delete(self, user_id, session_id):

        self.conn.execute(
            """
            DELETE FROM sessions
            WHERE user_id=? AND session_id=?
            """,
            (user_id, session_id)
        )

        self.conn.commit()



class SessionService:

    def __init__(self, storage):
        self.storage = storage

    def create_session(
        self,
        user_id,
        initial_state=None
    ):

        session = Session(
            session_id=str(uuid.uuid4()),
            user_id=user_id,
            state=initial_state or {}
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

    def save_session(self, session):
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