
from itertools import count

from env.models import Observation, Action, Reward
from env.tasks import EasyTask


# Generate unique ticket IDs within the running process
_ticket_id_generator = count(1)


class SupportEnv:

    VALID_ACTIONS = {"classify", "respond", "escalate"}

    def __init__(self, task=None, max_steps=3):
        self.task = task if task is not None else EasyTask()
        self.max_steps = max_steps

        self.ticket = None
        self.ticket_id = None
        self.done = False
        self.history = []
        self.steps = 0

    def reset(self):
        """Start a new support ticket episode."""

        self.ticket = self.task.get_ticket()
        self.ticket_id = next(_ticket_id_generator)

        self.done = False
        self.history = []
        self.steps = 0

        return Observation(
            ticket_id=self.ticket_id,
            customer_query=self.ticket["query"],
            history=[]
        )

    def step(self, action: Action):
        """Process one agent action and return the updated environment."""

        if self.ticket is None:
            raise RuntimeError("Environment not initialized. Call reset() first.")

        if self.done:
            raise RuntimeError("Episode already completed. Call reset() to start again.")

        if action.action_type not in self.VALID_ACTIONS:
            raise ValueError(
                f"Invalid action type: {action.action_type}. "
                f"Allowed actions: {self.VALID_ACTIONS}"
            )

        self.steps += 1

        content = action.content or ""

        # Store both action type and content
        self.history.append(
            f"{action.action_type}: {content}"
        )

        score, _, feedback = self.task.evaluate(action, self.ticket)

        reward = score

        # Complete the episode when the maximum step count is reached
        if self.steps >= self.max_steps:
            self.done = True
            feedback = f"{feedback} Maximum step limit reached."

        observation = Observation(
            ticket_id=self.ticket_id,
            customer_query=self.ticket["query"],
            history=self.history
        )

        return (
            observation,
            Reward(score=reward, feedback=feedback),
            self.done,
            {}
        )

    def state(self):
        """Return the current environment state."""

        return {
            "ticket_id": self.ticket_id,
            "ticket": self.ticket,
            "steps": self.steps,
            "max_steps": self.max_steps,
            "history": self.history.copy(),
            "done": self.done
        }
