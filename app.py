from fastapi import FastAPI
from pydantic import BaseModel
from my_guardrails import run_guardrails
import os
from fastapi import FastAPI, Header, HTTPException
from langfuse import get_client
from langfuse import observe
import gradio as gr
import requests
import re
from gradio.routes import mount_gradio_app
from fastapi import Depends




langfuse = get_client()
print(dir(langfuse))



app = FastAPI()

API_KEY = os.getenv("API_KEY")

def verify_key(x_api_key: str = Header(None)):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized")

class FeedbackRequest(BaseModel):
    feedback: str

@app.post("/guardrails")
@app.post("/guardrails")
async def guardrails(
    request: FeedbackRequest,
    _: None = Depends(verify_key)
):
    result = run_guardrails(request.feedback)
    return {"result": result}

class ReviewRequest(BaseModel):
    feedback: str
    sentiment: str
    topic: str
    modelname: str

@app.post("/feedbacktrace")

@observe()
async def feedbacktrace(request: ReviewRequest):

    return {
        "feedback": request.feedback,
        "sentiment": request.sentiment,
        "topics": request.topic,
       
    }


N8N_WEBHOOK = "https://glorious-space-invention-6v9rpvvjg7ggf494j-5678.app.github.dev/webhook-test/test"
def submit_feedback(email,rating,category,feedback):

    # Validate Email
    if not email.strip():
        raise gr.Error("Customer Email ID is mandatory")

    email_pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

    if not re.match(email_pattern, email):
        raise gr.Error("Please enter a valid email address")

    if rating is None:
      raise gr.Error("Please provide a rating.")

    if not category:
        raise gr.Error("Please select a Product Category.")

    if not feedback.strip():
        raise gr.Error("Feedback cannot be empty")

    payload = {
        "email": email,
        "rating":rating,
        "feedback": feedback,
        "category":category
    }

    response = requests.post(
        N8N_WEBHOOK,
        json=payload,
        timeout=30
    )

    if response.status_code == 200:
        return "✅ Feedback submitted successfully"
    else:
        raise gr.Error(f"Failed to submit feedback. Status: {response.status_code}")

with gr.Blocks(title="Customer Feedback Portal") as demo:

    gr.Markdown("# Customer Feedback Portal")

    email = gr.Textbox(
        label="Customer Email ID *",
        placeholder="customer@example.com"
    )

    category = gr.Dropdown(
            choices=[
                "home_improvement",
                "musical_instruments",
                "digital_ebook_purchase",
                "Childrens play toys",
                "automotive",
                "baby_product",
                "Books",
                "Clothings",
                "digital_ebook_purchase",
                "drugstore",
                "Electronics",
                "office_products",
                "personal_care_appliances",
                "Sports",
                "Others"
            ],
            label="Product Category",
            value=None
        )
    rating = gr.Radio(
    choices=[
        ("⭐", 1),
        ("⭐⭐", 2),
        ("⭐⭐⭐", 3),
        ("⭐⭐⭐⭐", 4),
        ("⭐⭐⭐⭐⭐", 5)
    ],
    label="Rating *",
    value=None
)

    feedback = gr.Textbox(
              label="Customer Feedback *",
              placeholder="Enter your feedback here...",
              lines=5
          )

    submit_btn = gr.Button("Submit Feedback")

    result = gr.Textbox(
        label="Submission Status",
        interactive=False
    )

    submit_btn.click(
        fn=submit_feedback,
        inputs=[email,rating,category,feedback],
        outputs=result
    )

app = mount_gradio_app(app, demo, path="/")