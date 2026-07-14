import asyncio
import json
from abc import ABC, abstractmethod
from .executor import ToolExecutor


# =====================================================
# Runnable Interface
# =====================================================

class Runnable(ABC):

    @abstractmethod
    async def run(
        self,
        user_message,
        user_id=None,
        session_id=None
    ):
        pass




class Runner(Runnable):

    def __init__(
        self,
        agent,
        session_service=None
    ):
        self.agent = agent
        self.session_service = session_service

        self.executor = (
            ToolExecutor(agent.tools)
            if getattr(agent, "tools", None)
            else None
        )

    async def run(
        self,
        user_message,
        user_id=None,
        session_id=None
    ):
        return await asyncio.to_thread(
            self._run_sync,
            user_message,
            user_id,
            session_id
        )

    def _run_sync(
        self,
        user_message,
        user_id=None,
        session_id=None
    ):

        session = None

        if user_id and session_id:

            session = self.session_service.get_session(
                user_id=user_id,
                session_id=session_id
            )

            if session is None:
                raise Exception(
                    "Session not found"
                )

        # ---------------------------------
        # Build instruction
        # ---------------------------------

        if session:
            instruction = self.agent.instruction.format(
                **session.state
            )
        else:
            instruction = self.agent.instruction

        if not isinstance(user_message, str):
            user_message = json.dumps(
                user_message,
                indent=2
            )

        tools = (
            self.agent.tool_schemas
            if getattr(
                self.agent,
                "tools",
                None
            )
            else None
        )

        json_mode = (
            getattr(
                self.agent,
                "output_json",
                False
            )
            and not tools
        )

        # ---------------------------------
        # Conversation Messages
        # ---------------------------------

        messages = [
            {
                "role": "system",
                "content": instruction
            }
        ]

        if session and getattr(
            session,
            "history",
            None
        ):
            messages.extend(
                session.history
            )

        messages.append(
            {
                "role": "user",
                "content": user_message
            }
        )

        # ---------------------------------
        # Main Agent Loop
        # ---------------------------------

        while True:

            response = self.agent.model.chat(
                messages=messages,
                tools=tools,
                json_mode=json_mode
            )

            # ---------------------------------
            # Tool Calls
            # ---------------------------------

            if getattr(
                response,
                "tool_calls",
                None
            ):

                assistant_message = {
                    "role": "assistant",
                    "content":
                        response.content or "",
                    "tool_calls": [
                        tool_call.model_dump()
                        for tool_call in
                        response.tool_calls
                    ]
                }

                messages.append(
                    assistant_message
                )

                if session:
                    session.history.append(
                        assistant_message
                    )

                for tool_call in response.tool_calls:

                    result = self.executor.execute(
                        tool_call
                    )

                    tool_message = {
                        "role": "tool",
                        "tool_call_id":
                            tool_call.id,
                        "content":
                            str(result)
                    }

                    messages.append(
                        tool_message
                    )

                    if session:
                        session.history.append(
                            tool_message
                        )

                continue

            # ---------------------------------
            # Final Response
            # ---------------------------------

            content = response.content or ""

            parsed_json = None

            if json_mode:
                try:
                    parsed_json = json.loads(
                        content
                    )
                except json.JSONDecodeError:
                    pass

            if session:

                session.history.append(
                    {
                        "role": "assistant",
                        "content": content
                    }
                )

                session.update_state(
                    "last_question",
                    user_message
                )

                if (
                    parsed_json and
                    isinstance(
                        parsed_json,
                        dict
                    )
                ):
                    for key, value in (
                        parsed_json.items()
                    ):
                        session.update_state(
                            key,
                            value
                        )

                self.session_service.save_session(
                    session
                )

            return (
                parsed_json
                if parsed_json is not None
                else content
            )