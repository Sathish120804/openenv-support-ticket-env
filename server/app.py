
import os
import json

from fastapi import FastAPI, HTTPException
from env.environment import SupportEnv
from env.models import Action
from env.tasks import EasyTask, MediumTask, HardTask


# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="OpenEnv Support Ticket API",
    description="AI-powered customer support ticket environment",
    version="0.3.0"
)


# --------------------------------------------------
# GLOBAL ENVIRONMENT
# --------------------------------------------------

current_env = None
current_obs = None
current_task = None


# --------------------------------------------------
# TASK SELECTION
# --------------------------------------------------

def get_task(difficulty):
    difficulty = difficulty.lower()

    if difficulty == "easy":
        return EasyTask()
    elif difficulty == "medium":
        return MediumTask()
    elif difficulty == "hard":
        return HardTask()

    raise ValueError("Invalid difficulty. Choose easy, medium, or hard.")


# --------------------------------------------------
# AI AGENT
# --------------------------------------------------

def simple_agent(obs):

    api_base = os.environ.get("API_BASE_URL")
    api_key = os.environ.get("API_KEY")

    history = obs.history or []
    query = obs.customer_query.lower()

    # ----------------------------------------------
    # LLM AGENT
    # ----------------------------------------------

    if api_base and api_key:

        try:
            from openai import OpenAI

            client = OpenAI(
                base_url=api_base,
                api_key=api_key
            )

            prompt = f"""
You are a professional customer support agent.

Customer query:
{obs.customer_query}

Previous actions:
{history}

Choose the next useful action.

Rules:
1. Classify the ticket first.
2. Do not repeat completed actions.
3. For damaged or broken products:
   - First classify as damaged_product.
   - Then provide an empathetic response.
   - Mention replacement and refund options.
   - Ask for the order ID and photos of the damaged product.
   - Finally escalate the ticket to human support.
4. For payment issues, classify and escalate for investigation.
5. For ordinary delivery issues, classify and provide a useful response.
6. Include important ticket details in your response.

Available actions:
- classify
- respond
- escalate

Return ONLY valid JSON:
{{
    "action_type": "classify or respond or escalate",
    "content": "action details"
}}
"""

            response = client.chat.completions.create(
                model=os.environ.get("MODEL_NAME", "gpt-3.5-turbo"),
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2
            )

            output = response.choices[0].message.content.strip()

            # Handle JSON markdown fences.
            output = output.replace("```json", "").replace("```", "").strip()

            parsed = json.loads(output)

            return Action(**parsed)

        except Exception as error:
            print(f"LLM fallback: {error}", flush=True)

    # ----------------------------------------------
    # RULE-BASED FALLBACK AGENT
    # ----------------------------------------------

    classified = any(
        item.startswith("classify:")
        for item in history
    )

    responded = any(
        item.startswith("respond:")
        for item in history
    )

    escalated = any(
        item.startswith("escalate:")
        for item in history
    )

    # STEP 1: CLASSIFICATION

    if not classified:

        if "payment" in query or "deducted" in query:
            category = "payment_issue"

        elif "damaged" in query or "broken" in query:
            category = "damaged_product"

        elif "refund" in query:
            category = "refund"

        else:
            category = "delivery"

        return Action(
            action_type="classify",
            content=category
        )

    # STEP 2: PAYMENT ESCALATION

    if (
        ("payment" in query or "deducted" in query)
        and not escalated
    ):

        return Action(
            action_type="escalate",
            content=(
                "Payment was deducted but the order was not confirmed. "
                "Human investigation is required."
            )
        )

    # STEP 3: CUSTOMER RESPONSE

    if not responded:

        if "damaged" in query or "broken" in query:

            response = (
                "I am sorry your product arrived damaged. "
                "We understand the inconvenience. "
                "We can help arrange a replacement or refund. "
                "Please share your order ID and photos of the damaged product "
                "so our team can investigate and assist you."
            )

        elif "refund" in query:

            response = (
                "I understand your concern regarding the refund. "
                "Please share your order ID and transaction details. "
                "We will check the refund status and provide an update."
            )

        elif "payment" in query or "deducted" in query:

            response = (
                "We understand your payment concern. "
                "Your issue has been escalated for investigation. "
                "Please share your transaction ID so our support team can verify it."
            )

        else:

            response = (
                "I am sorry for the inconvenience caused by the delivery delay. "
                "Please share your order ID so we can check the tracking details "
                "and provide an updated delivery status."
            )

        return Action(
            action_type="respond",
            content=response
        )

    # STEP 4: ESCALATE DAMAGED PRODUCT TICKETS

    if (
        ("damaged" in query or "broken" in query)
        and not escalated
    ):

        return Action(
            action_type="escalate",
            content=(
                "The customer received a damaged product. "
                "Human support is required to review replacement or refund options."
            )
        )

    # NO ADDITIONAL ACTION

    return Action(
        action_type="respond",
        content="Please contact our support team for further assistance."
    )


# --------------------------------------------------
# ROOT ENDPOINT
# --------------------------------------------------

@app.get("/")
def root():

    return {
        "message": "OpenEnv Support Ticket API running",
        "version": "0.3.0",
        "status": "healthy"
    }


# --------------------------------------------------
# RESET ENVIRONMENT
# --------------------------------------------------

@app.post("/reset")
def reset(difficulty: str = "easy"):

    global current_env
    global current_obs
    global current_task

    try:
        current_task = get_task(difficulty)

        current_env = SupportEnv(current_task)

        current_obs = current_env.reset()

        return {
            "message": "Ticket created successfully",
            "difficulty": difficulty,
            "observation": current_obs.model_dump()
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# --------------------------------------------------
# CURRENT ENVIRONMENT STATE
# --------------------------------------------------

@app.get("/state")
def state():

    if current_env is None:

        raise HTTPException(
            status_code=400,
            detail="Environment not initialized. Call /reset first."
        )

    return current_env.state()


# --------------------------------------------------
# EXECUTE ONE ACTION
# --------------------------------------------------

@app.post("/step")
def step(action: Action):

    global current_obs

    if current_env is None:

        raise HTTPException(
            status_code=400,
            detail="Environment not initialized. Call /reset first."
        )

    try:

        current_obs, reward, done, info = current_env.step(action)

        return {
            "observation": current_obs.model_dump(),
            "reward": reward.model_dump(),
            "done": done,
            "info": info,
            "state": current_env.state()
        }

    except (RuntimeError, ValueError) as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# --------------------------------------------------
# AUTOMATIC AGENT EXECUTION
# --------------------------------------------------

@app.post("/run-agent")
def run_agent():

    global current_obs

    if current_env is None:

        raise HTTPException(
            status_code=400,
            detail="Environment not initialized. Call /reset first."
        )

    results = []

    try:

        for step_number in range(3):

            if current_env.done:
                break

            action = simple_agent(current_obs)

            current_obs, reward, done, info = current_env.step(action)

            results.append({
                "step": step_number + 1,
                "action": action.model_dump(),
                "reward": reward.model_dump(),
                "done": done,
                "info": info
            })

            if done:
                break

        return {
            "message": "Agent execution completed",
            "steps_executed": len(results),
            "results": results,
            "final_state": current_env.state()
        }

    except (RuntimeError, ValueError) as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# --------------------------------------------------
# RUN SERVER DIRECTLY
# --------------------------------------------------

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        "server.app:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )
