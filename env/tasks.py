
import random

from env.grader import SupportGrader


SCENARIOS = [
    {
        "id": "T001",
        "query": "My order is delayed. It was supposed to arrive yesterday.",
        "category": "delivery",
        "priority": "medium",
        "escalation_required": False,
        "key_points": ["order", "tracking", "delivery"],
    },
    {
        "id": "T002",
        "query": "I received a damaged mobile phone. The screen is broken.",
        "category": "damaged_product",
        "priority": "high",
        "escalation_required": True,
        "key_points": ["damaged", "replacement", "refund"],
    },
    {
        "id": "T003",
        "query": "Payment was deducted but my order is not confirmed.",
        "category": "payment_issue",
        "priority": "high",
        "escalation_required": True,
        "key_points": ["payment", "transaction", "order"],
    },
    {
        "id": "T004",
        "query": "I want to request a refund for my recent purchase.",
        "category": "refund",
        "priority": "medium",
        "escalation_required": False,
        "key_points": ["refund", "order", "request"],
    },
    {
        "id": "T005",
        "query": "I cannot log in to my account even with the correct password.",
        "category": "account_access",
        "priority": "medium",
        "escalation_required": False,
        "key_points": ["account", "login", "password"],
    },
    {
        "id": "T006",
        "query": "Please cancel my order. I no longer need the product.",
        "category": "cancellation",
        "priority": "low",
        "escalation_required": False,
        "key_points": ["cancel", "order"],
    },
    {
        "id": "T007",
        "query": "I received a different product from the one I ordered.",
        "category": "wrong_item",
        "priority": "medium",
        "escalation_required": False,
        "key_points": ["wrong", "product", "replacement"],
    },
    {
        "id": "T008",
        "query": "Some accessories are missing from my package.",
        "category": "missing_items",
        "priority": "medium",
        "escalation_required": False,
        "key_points": ["missing", "accessories", "package"],
    },
    {
        "id": "T009",
        "query": "I want to exchange my shirt for a different size.",
        "category": "return_exchange",
        "priority": "low",
        "escalation_required": False,
        "key_points": ["exchange", "size", "return"],
    },
    {
        "id": "T010",
        "query": "I was charged twice for the same order.",
        "category": "duplicate_charge",
        "priority": "high",
        "escalation_required": True,
        "key_points": ["charged", "duplicate", "payment"],
    },
    {
        "id": "T011",
        "query": "My invoice has the wrong billing address.",
        "category": "billing_invoice",
        "priority": "low",
        "escalation_required": False,
        "key_points": ["invoice", "billing", "address"],
    },
    {
        "id": "T012",
        "query": "My coupon code is not working during checkout.",
        "category": "discount_coupon",
        "priority": "low",
        "escalation_required": False,
        "key_points": ["coupon", "discount", "checkout"],
    },
    {
        "id": "T013",
        "query": "My account has been locked and I did not request this.",
        "category": "account_security",
        "priority": "high",
        "escalation_required": True,
        "key_points": ["account", "locked", "security"],
    },
    {
        "id": "T014",
        "query": "The website shows an error when I try to place an order.",
        "category": "technical_issue",
        "priority": "medium",
        "escalation_required": False,
        "key_points": ["website", "error", "order"],
    },
    {
        "id": "T015",
        "query": "I want to change the delivery address for my order.",
        "category": "address_change",
        "priority": "low",
        "escalation_required": False,
        "key_points": ["address", "delivery", "order"],
    },
    {
        "id": "T016",
        "query": "My order is marked delivered but I never received it.",
        "category": "delivery_not_received",
        "priority": "high",
        "escalation_required": True,
        "key_points": ["delivered", "received", "delivery"],
    },
    {
        "id": "T017",
        "query": "I was charged an unexpected subscription fee.",
        "category": "subscription_billing",
        "priority": "high",
        "escalation_required": True,
        "key_points": ["subscription", "charged", "billing"],
    },
    {
        "id": "T018",
        "query": "What is the warranty period for my recently purchased laptop?",
        "category": "warranty",
        "priority": "low",
        "escalation_required": False,
        "key_points": ["warranty", "product", "purchase"],
    },
]


class SupportTask:

    def __init__(self, scenario=None):
        self.scenario = scenario
        self.grader = SupportGrader()

    def get_ticket(self):
        selected = self.scenario or random.choice(SCENARIOS)
        return selected.copy()

    def evaluate(self, action, ticket):
        return self.grader.evaluate(action, ticket)


class EasyTask(SupportTask):

    def __init__(self):
        super().__init__(SCENARIOS[0])


class MediumTask(SupportTask):

    def __init__(self):
        super().__init__(SCENARIOS[1])


class HardTask(SupportTask):

    def __init__(self):
        super().__init__(SCENARIOS[2])
