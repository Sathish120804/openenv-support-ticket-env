
import re


class SupportGrader:

    def normalize(self, value):
        value = str(value or "").lower().strip()
        value = re.sub(r"[^a-z0-9_ ]", " ", value)
        return " ".join(value.split())

    def evaluate(self, action, ticket):

        action_type = self.normalize(action.action_type)
        content = self.normalize(action.content)

        if action_type == "classify":
            return self.evaluate_classification(content, ticket)

        if action_type == "respond":
            return self.evaluate_response(content, ticket)

        if action_type == "escalate":
            return self.evaluate_escalation(content, ticket)

        return (
            0.0,
            {"correct": False},
            "Unsupported action type."
        )

    def evaluate_classification(self, content, ticket):

        expected = self.normalize(ticket["category"])
        predicted = content.replace(" ", "_")

        correct = predicted == expected
        score = 1.0 if correct else 0.0

        feedback = (
            f"Correct classification: {expected}."
            if correct
            else f"Incorrect. Expected {expected}, received {predicted}."
        )

        details = {
            "action": "classify",
            "expected_category": expected,
            "predicted_category": predicted,
            "correct": correct
        }

        return score, details, feedback

    def evaluate_response(self, content, ticket):

        if not content:
            return (
                0.0,
                {"action": "respond", "quality_score": 0.0},
                "Response is empty."
            )

        score = 0.0

        # Empathy
        empathy_words = [
            "sorry", "apologize", "understand",
            "inconvenience", "thank you"
        ]

        empathy = any(word in content for word in empathy_words)

        if empathy:
            score += 0.20

        # Ticket relevance
        key_points = ticket.get("key_points", [])

        matched = [
            point for point in key_points
            if self.normalize(point) in content
        ]

        relevance = len(matched) / len(key_points) if key_points else 0

        score += 0.40 * relevance

        # Actionability
        action_words = [
            "check", "review", "verify", "investigate",
            "track", "contact", "share", "provide",
            "update", "assist", "help", "confirm"
        ]

        actionable = any(word in content for word in action_words)

        if actionable:
            score += 0.25

        # Response length
        word_count = len(content.split())
        clear_length = 5 <= word_count <= 100

        if clear_length:
            score += 0.15

        score = round(min(score, 1.0), 2)

        details = {
            "action": "respond",
            "quality_score": score,
            "empathy": empathy,
            "relevance": round(relevance, 2),
            "actionable": actionable,
            "clear_length": clear_length,
            "matched_key_points": matched
        }

        feedback = (
            f"Response quality: {score}/1.0. "
            f"Matched {len(matched)} of {len(key_points)} key points."
        )

        return score, details, feedback

    def evaluate_escalation(self, content, ticket):

        required = bool(ticket.get("escalation_required", False))

        score = 1.0 if required else 0.0

        feedback = (
            "Escalation is appropriate."
            if required
            else "Escalation is not required for this ticket."
        )

        details = {
            "action": "escalate",
            "escalation_required": required,
            "correct": required,
            "reason": content
        }

        return score, details, feedback
