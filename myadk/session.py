import uuid
from datetime import datetime


class InMemorySession:

    def __init__(
        self,
        session_id=None,
        state=None
    ):

        self.session_id = session_id or str(uuid.uuid4())

        # Conversation history
        self.messages = []

        # Shared variables
        self.state = state or {}

        # Metadata
        self.created_at = datetime.now()
        self.updated_at = datetime.now()

    def add_message(self, message):

        self.messages.append(message)

        self.updated_at = datetime.now()

    def get_messages(self):

        return self.messages

    def clear(self):

        self.messages.clear()

    def set_state(self, key, value):

        self.state[key] = value

    def get_state(self, key):

        return self.state.get(key)

    def __repr__(self):

        return f"InMemorySession(id={self.session_id})"

class InMemorySessionService:

    def __init__(self):

        self.sessions = {}

    def create_session(
        self,
        session_id=None,
        state=None
    ):

        session = InMemorySession(
            session_id=session_id,
            state=state
        )

        self.sessions[session.session_id] = session

        return session

    def get_session(
        self,
        session_id
    ):

        if session_id not in self.sessions:

            return self.create_session(
                session_id=session_id
            )

        return self.sessions[session_id]

    def delete_session(
        self,
        session_id
    ):

        self.sessions.pop(session_id, None)

    def list_sessions(self):
        return list(self.sessions.values())