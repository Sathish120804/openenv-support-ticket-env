
import unittest

from env.environment import SupportEnv
from env.models import Action
from env.tasks import (
    SCENARIOS,
    EasyTask,
    MediumTask,
    HardTask
)


class TestSupportEnvironment(unittest.TestCase):

    def test_scenario_count(self):
        self.assertGreaterEqual(len(SCENARIOS), 15)

    def test_scenario_fields(self):

        required = {
            "id", "query", "category",
            "priority", "escalation_required", "key_points"
        }

        for scenario in SCENARIOS:
            self.assertTrue(required.issubset(scenario.keys()))

    def test_reset(self):

        env = SupportEnv(task=EasyTask())
        observation = env.reset()

        self.assertEqual(
            observation.customer_query,
            SCENARIOS[0]["query"]
        )

        self.assertGreater(observation.ticket_id, 0)

    def test_unique_ticket_ids(self):

        env = SupportEnv(task=EasyTask())

        first = env.reset()
        second = env.reset()

        self.assertNotEqual(first.ticket_id, second.ticket_id)

    def test_correct_classification(self):

        task = EasyTask()
        ticket = task.get_ticket()

        action = Action(
            action_type="classify",
            content="delivery"
        )

        score, details, feedback = task.evaluate(action, ticket)

        self.assertEqual(score, 1.0)
        self.assertTrue(details["correct"])

    def test_incorrect_classification(self):

        task = EasyTask()
        ticket = task.get_ticket()

        action = Action(
            action_type="classify",
            content="payment_issue"
        )

        score, details, feedback = task.evaluate(action, ticket)

        self.assertEqual(score, 0.0)
        self.assertFalse(details["correct"])

    def test_response_evaluation(self):

        task = EasyTask()
        ticket = task.get_ticket()

        action = Action(
            action_type="respond",
            content=(
                "Sorry for the inconvenience. "
                "I will check your order tracking and delivery "
                "details and provide an update."
            )
        )

        score, details, feedback = task.evaluate(action, ticket)

        self.assertGreater(score, 0.0)
        self.assertLessEqual(score, 1.0)

    def test_required_escalation(self):

        task = MediumTask()
        ticket = task.get_ticket()

        action = Action(
            action_type="escalate",
            content="The damaged product needs support review."
        )

        score, details, feedback = task.evaluate(action, ticket)

        self.assertEqual(score, 1.0)
        self.assertTrue(details["correct"])

    def test_unnecessary_escalation(self):

        task = EasyTask()
        ticket = task.get_ticket()

        action = Action(
            action_type="escalate",
            content="Escalating this ticket."
        )

        score, details, feedback = task.evaluate(action, ticket)

        self.assertEqual(score, 0.0)
        self.assertFalse(details["correct"])

    def test_episode_completion(self):

        env = SupportEnv(task=EasyTask(), max_steps=2)
        env.reset()

        action = Action(
            action_type="classify",
            content="delivery"
        )

        _, _, done, _ = env.step(action)
        self.assertFalse(done)

        _, _, done, _ = env.step(action)
        self.assertTrue(done)

    def test_step_after_completion(self):

        env = SupportEnv(task=EasyTask(), max_steps=1)
        env.reset()

        action = Action(
            action_type="classify",
            content="delivery"
        )

        env.step(action)

        with self.assertRaises(RuntimeError):
            env.step(action)

    def test_legacy_task_classes(self):

        self.assertEqual(EasyTask().get_ticket()["id"], "T001")
        self.assertEqual(MediumTask().get_ticket()["id"], "T002")
        self.assertEqual(HardTask().get_ticket()["id"], "T003")


if __name__ == "__main__":
    unittest.main()
