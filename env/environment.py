
from itertools import count

from env.models import Observation, Action, Reward
from env.tasks import EasyTask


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

        self.ticket_category = None
        self.classified = False
        self.responded = False
        self.escalated = False
        self.status = "not_started"

    def reset(self):
        """Start a new ticket episode."""

        self.ticket = self.task.get_ticket()
        self.ticket_id = next(_ticket_id_generator)

        self.done = False
        self.history = []
        self.steps = 0

        self.ticket_category = None
        self.classified = False
        self.responded = False
        self.escalated = False
        self.status = "open"

        return self._observation()

    def _observation(self):
        return Observation(
            ticket_id=self.ticket_id,
            customer_query=self.ticket["query"],
            history=self.history.copy(),
            category=self.ticket_category,
            priority=self.ticket.get("priority"),
            status=self.status
        )

    def _complete(self):
        """Check whether the required workflow is completed."""

        if not self.classified:
            return False

        escalation_required = bool(
            self.ticket.get("escalation_required", False)
        )

        if escalation_required:
            return self.escalated

        return self.responded

    def step(self, action: Action):
        """Execute one action and calculate its reward."""

        if self.ticket is None:
            raise RuntimeError(
                "Environment not initialized. Call reset() first."
            )

        if self.done:
            raise RuntimeError(
                "Episode already completed. Call reset() to start again."
            )

        action_type = str(action.action_type).lower().strip()

        if action_type not in self.VALID_ACTIONS:
            raise ValueError(
                f"Invalid action type: {action_type}. "
                f"Allowed actions: {self.VALID_ACTIONS}"
            )

        # Support structured classification fields as well as content.
        content = action.content or ""

        if action_type == "classify":
            content = content or action.category or ""

        elif action_type == "escalate":
            content = content or action.escalation_reason or ""

        self.steps += 1

        score = 0.0
        details = {}
        feedback = ""

        # Prevent duplicate classification rewards.
        if action_type == "classify" and self.classified:
            feedback = "Duplicate classification. No additional reward."
            details = {"duplicate": True, "action": action_type}

        # Prevent repeated successful responses from earning rewards.
        elif action_type == "respond" and self.responded:
            feedback = "Response already completed. No additional reward."
            details = {"duplicate": True, "action": action_type}

        # Prevent repeated escalation.
        elif action_type == "escalate" and self.escalated:
            feedback = "Ticket already escalated. No additional reward."
            details = {"duplicate": True, "action": action_type}

        else:
            # Create a normalized action for the existing grader.
            evaluated_action = Action(
                action_type=action_type,
                content=content
            )

            score, details, feedback = self.task.evaluate(
                evaluated_action,
                self.ticket
            )

            if action_type == "classify":
                if score > 0:
                    self.classified = True
                    self.ticket_category = content.strip().lower().replace(
                        " ", "_"
                    )
                else:
                    feedback += " Please try the correct category."

            elif action_type == "respond":
                # A sufficiently good response counts as completed.
                if score >= 0.5:
                    self.responded = True

            elif action_type == "escalate":
                required = bool(
                    self.ticket.get("escalation_required", False)
                )

                if required and score > 0:
                    self.escalated = True
                elif not required:
                    # Penalize unnecessary escalation.
                    score = 0.0
                    feedback = (
                        "Unnecessary escalation. "
                        "This ticket should be handled normally."
                    )

        # Store action history.
        self.history.append(
            f"{action_type}: {content}"
        )

        # Check successful completion.
        if self._complete():
            self.done = True
            self.status = (
                "escalated"
                if self.escalated
                else "resolved"
            )
            feedback += " Required workflow completed."

        # Stop an episode that exceeds its step budget.
        if self.steps >= self.max_steps and not self.done:
            self.done = True
            self.status = "incomplete"
            feedback += " Maximum step limit reached."

        reward = Reward(
            score=round(float(score), 2),
            feedback=feedback,
            breakdown=details
        )

        observation = self._observation()

        info = {
            "classified": self.classified,
            "responded": self.responded,
            "escalated": self.escalated,
            "status": self.status
        }

        return observation, reward, self.done, info

    def state(self):
        """Return the current environment state."""

        if self.ticket is None:
            return {"status": "not_initialized"}

        return {
            "ticket_id": self.ticket_id,
            "ticket": self.ticket,
            "steps": self.steps,
            "max_steps": self.max_steps,
            "history": self.history.copy(),
            "classified": self.classified,
            "responded": self.responded,
            "escalated": self.escalated,
            "status": self.status,
            "done": self.done
        }
