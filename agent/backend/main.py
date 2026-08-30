from typing import Any
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from dotenv import load_dotenv
import asyncio
import os
import uuid
from datetime import datetime
import logging
import sys

from agent.backend.agents.orchestrator.agent import call_agent
from agent.backend.types.types import AgentCallRequest, AgentCallResponse, FunctionPayload, QueryRequest, QueryResponse


# Configure logging to stdout
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

# Bounded retry configuration for empty agent responses.
MAX_AGENT_ATTEMPTS = 3
AGENT_RETRY_DELAY_SECONDS = 1.0

# Default CORS origins for local development (Vite dev server).
DEFAULT_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

# Load environment variables
logger.info("Loading environment variables")
load_dotenv()
logger.info("Environment variables loaded")

logger.info("Initializing FastAPI application")
app = FastAPI(
    title="Shopping Agent API",
    description="HTTP API for the AI Shopping Assistant Agent",
    version="1.0.0",
)
logger.info("FastAPI application initialized")


def get_allowed_origins() -> list[str]:
    """Read the allowed CORS origins from the environment.

    `ALLOWED_ORIGINS` is a comma-separated list of explicit origins. An
    explicit list is required because credentialed requests cannot be combined
    with a wildcard origin.
    """
    raw = os.getenv("ALLOWED_ORIGINS", "")
    origins = [origin.strip() for origin in raw.split(",") if origin.strip()]
    return origins or list(DEFAULT_ALLOWED_ORIGINS)


# Add CORS middleware
logger.info("Adding CORS middleware")
allowed_origins = get_allowed_origins()
logger.info(f"Allowed CORS origins: {allowed_origins}")
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)
logger.info("CORS middleware added successfully")


async def call_agent_with_retry(
    question: str,
    session_id: str,
    max_attempts: int = MAX_AGENT_ATTEMPTS,
    delay_seconds: float = AGENT_RETRY_DELAY_SECONDS,
) -> AgentCallResponse:
    """Call the agent, retrying a bounded number of times on empty responses.

    The agent occasionally returns neither an answer nor function payloads. A
    bounded retry keeps that recoverable without spinning forever, and the
    delay is awaited so the event loop is not blocked. The last response is
    returned even when every attempt came back empty, so the caller keeps its
    existing "no response generated" behaviour.
    """
    attempts = max(1, max_attempts)
    agent_resp: AgentCallResponse | None = None

    for attempt in range(1, attempts + 1):
        logger.info(f"Invoking call_agent function (attempt {attempt}/{attempts})")
        agent_resp = await call_agent(
            req=AgentCallRequest(
                question=question,
                session_id=session_id,
            ),
        )

        if agent_resp.answer or agent_resp.function_payloads:
            logger.info("Agent returned a valid response")
            return agent_resp

        if attempt < attempts:
            logger.warning(
                "Agent returned no answer and no function payloads, "
                f"retrying in {delay_seconds}s..."
            )
            await asyncio.sleep(delay_seconds)
        else:
            logger.error(
                f"Agent returned an empty response after {attempts} attempt(s); giving up"
            )

    return agent_resp  # type: ignore[return-value]


@app.post("/query", response_model=QueryResponse)
async def query_agent(request: QueryRequest):
    """
    Send a query to the shopping agent and get a response.

    Args:
        request: QueryRequest containing the user's question, optional session_id, and chat_history

    Returns:
        QueryResponse with the agent's answer and updated chat history and products details
    """
    logger.info("="*60)
    logger.info("Query endpoint called")
    logger.info(f"Question: {request.question}")
    
    try:
        # Generate session ID if not provided
        session_id = request.session_id or str(uuid.uuid4())
        logger.info(f"Session ID: {session_id}")

        logger.info("Calling agent with question, context, and products data")
        agent_resp = await call_agent_with_retry(
            question=request.question,
            session_id=session_id,
        )

        logger.info("Agent response received")
        logger.info(f"Agent answer: {agent_resp.answer if agent_resp else 'No response'}")
        logger.info(f"Function payloads count: {len(agent_resp.function_payloads) if agent_resp.function_payloads else 0}")

        logger.info("Creating widgets from function payloads")
        widgets = extract_widgets_from_function_payloads(agent_resp.function_payloads) if agent_resp else []
        logger.info(f"Created {len(widgets)} widget(s)")

        # Update session with new messages
        current_time = datetime.now().isoformat()
        logger.info(f"Updating session at {current_time}")

        logger.info("Building query response")
        response = QueryResponse(
            response=agent_resp.answer if agent_resp else "No response generated",
            status="success",
            session_id=session_id,
            widgets=widgets,
        )
        logger.info("Query completed successfully")
        logger.info("="*60)
        
        return response
        
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")


def extract_widgets_from_function_payloads(function_payloads: list[FunctionPayload]):
    """Extract widgets from function payloads
    
    NOTE: This function is tied to the specific function names used in the agent tools.
    """
    widgets: list[Any] = []
    logger.info(f"Extracting widgets from {len(function_payloads)} function payloads")
    for payload in function_payloads:
        logger.info(f"Processing payload: {payload.name} --> {payload.payload}")
        if payload.name == "create_products_widgets":
            logger.info(f"Adding product widgets from payload: {payload.name} -- {len(payload.payload) if payload.payload else 0} items")
            widgets.extend(payload.payload) # type: ignore
        elif payload.name == "create_cart_widget":
            logger.info(f"Adding cart widget from payload: {payload.name}")
            widgets.append(payload.payload)
        elif payload.name == "create_products_section_widget":
            logger.info(f"Adding product section widget from payload: {payload.name}")
            widgets.append(payload.payload)
    logger.info(f"Widget extraction completed -- {len(widgets)} widget(s) extracted -- {widgets}")
    return widgets


if __name__ == "__main__":
    logger.info("="*60)
    logger.info("Starting Shopping Agent API Server")
    logger.info("="*60)
    logger.info("Running server on http://0.0.0.0:8001")
    # Run the server
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
