from .executor import ToolExecutor


class Runner:

    def __init__(self, agent, session_service):
        self.agent = agent
        self.executor = ToolExecutor(agent.tools)
        self.session_service = session_service

    def run(self, message, session_id=None):

        # Get or create session
        session = self.session_service.get_session(session_id)

        # Store user message
        session.add_message({
            "role": "user",
            "content": message
        })

        while True:

            # Build messages
            messages = [
                {
                    "role": "system",
                    "content": self.agent.instruction
                }
            ]

            messages.extend(session.get_messages())

            # Call model
            response = self.agent.model.chat(
                messages=messages,
                tools=self.agent.tool_schemas if self.agent.tools else None
            )

            # -------------------------
            # Normal response
            # -------------------------
            if not getattr(response, "tool_calls", None):

                session.add_message({
                    "role": "assistant",
                    "content": response.content
                })

                return response.content

            # -------------------------
            # Store assistant tool request
            # -------------------------
            session.add_message({
                "role": "assistant",
                "content": response.content or "",
                "tool_calls": [
                    tool_call.model_dump()
                    for tool_call in response.tool_calls
                ]
            })

            # -------------------------
            # Execute every tool
            # -------------------------
            for tool_call in response.tool_calls:

                result = self.executor.execute(tool_call)

                session.add_message({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": tool_call.function.name,
                    "content": str(result)
                })
