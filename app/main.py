import logging
import os

from fastapi import FastAPI, HTTPException

from .models import EnquiryRequest, AIResponse
from .workflow import generate_reply

from dotenv import load_dotenv


load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("customer-enquiry-ai")

app = FastAPI(title="customer-enquiry-ai")


@app.post("/enquiry", response_model=AIResponse)
async def handle_enquiry(req: EnquiryRequest):
    """Endpoint to process a customer enquiry and return an AI-crafted reply."""
    try:
        result = generate_reply(req.message)
        return AIResponse(intent=result.get("intent", "unknown"), reply=result.get("reply", ""))
    except EnvironmentError as ee:
        logger.error("Configuration error: %s", ee)
        raise HTTPException(status_code=500, detail=str(ee))
    except Exception as e:
        logger.exception("Unhandled error while handling enquiry: %s", e)
        raise HTTPException(status_code=500, detail="Internal server error")
