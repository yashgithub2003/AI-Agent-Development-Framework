from myadk.runner import Runnable
import asyncio

# =====================================================
# Sequential Workflow
# =====================================================

class SequentialWorkflow(Runnable):

    def __init__(self, steps):
        self.steps = steps

    async def run(
        self,
        user_message,
        user_id=None,
        session_id=None
    ):

        current = user_message

        for step in self.steps:

            current = await step.run(
                user_message=current,
                user_id=user_id,
                session_id=session_id
            )

        return current


# =====================================================
# Parallel Workflow
# =====================================================

class ParallelWorkflow(Runnable):

    def __init__(self, steps):
        self.steps = steps

    async def run(
        self,
        user_message,
        user_id=None,
        session_id=None
    ):

        # ------------------------------------------------
        # Broadcast mode
        # ------------------------------------------------
        if not isinstance(
            user_message,
            list
        ):
            messages = (
                [user_message]
                * len(self.steps)
            )

        # ------------------------------------------------
        # Fan-out mode
        # ------------------------------------------------
        else:

            if len(user_message) != len(
                self.steps
            ):
                raise ValueError(
                    f"Expected "
                    f"{len(self.steps)} messages "
                    f"but received "
                    f"{len(user_message)}."
                )

            messages = user_message

        tasks = [
            step.run(
                user_message=message,
                user_id=user_id,
                session_id=session_id
            )
            for step, message in zip(
                self.steps,
                messages
            )
        ]

        return await asyncio.gather(
            *tasks
        )