import json
from .executor import ToolExecutor


class Runner:

    def __init__(self, agent, session_service):
        self.agent = agent
        self.session_service = session_service

        self.executor = (
            ToolExecutor(agent.tools)
            if getattr(agent, "tools", None)
            else None
        )

    def run(
        self,
        user_message,
        user_id=None,
        session_id=None
    ):
        if user_id and session_id:
            session = self.session_service.get_session(
                user_id=user_id,
                session_id=session_id
            )
            if session is None:
                raise Exception("Session not found")

            session.add_message(
                "user",
                user_message
            )

        while True:

            instruction = self.agent.instruction.format(
                **session.state
            )

            messages = [
                {
                    "role": "system",
                    "content": instruction
                }
            ]

            messages.extend(session.history[-1])

            tools = (
                self.agent.tool_schemas
                if getattr(self.agent, "tools", None)
                else None
            )

            # Groq JSON mode cannot be used with tools
            json_mode = (
                getattr(self.agent, "output_json", False)
                and not tools
            )

            response = self.agent.model.chat(
                messages=messages,
                tools=tools,
                json_mode=json_mode
            )

            # ---------------------------------
            # Tool calls
            # ---------------------------------
            if getattr(response, "tool_calls", None):
                if session:
                    session.history.append(
                        {
                            "role": "assistant",
                            "content": response.content or "",
                            "tool_calls": [
                                tool_call.model_dump()
                                for tool_call in response.tool_calls
                            ]
                        }
                    )

                for tool_call in response.tool_calls:

                    result = self.executor.execute(
                        tool_call
                    )
                    if session:
                        session.history.append(
                            {
                                "role": "tool",
                                "tool_call_id": tool_call.id,
                                "name": tool_call.function.name,
                                "content": str(result)
                            }
                        )

                        self.session_service.save_session(
                            session
                        )

                continue

            # ---------------------------------
            # Normal response
            # ---------------------------------

            content = response.content or ""
            if session:
                session.add_message(
                    "assistant",
                    content
                )

                session.update_state(
                    "last_question",
                    user_message
                )

                # Automatically merge JSON responses
                if json_mode:
                    try:
                        data = json.loads(content)

                        if isinstance(data, dict):
                            session.state.update(data)

                    except json.JSONDecodeError:
                        print(
                            "Warning: Expected JSON "
                            "but received invalid JSON."
                        )

                self.session_service.save_session(
                    session
                )

            return content