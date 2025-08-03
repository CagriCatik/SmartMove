"""
API router for Smart File Organizer MCP endpoints.
"""

import json
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException
from loguru import logger
from app.models import MCPRequest, MCPResponse
from app.ollama_backend import classify_file
from app.tools import move_file

LOG_FILE_PATH = "responses.log"
router = APIRouter()

def append_to_log(action: str, **details) -> None:
    """Append a structured entry to the log file with UTC timestamp and action details."""
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "action": action,
        **details
    }
    try:
        with open(LOG_FILE_PATH, "a", encoding="utf-8") as log_file:
            log_file.write(json.dumps(entry) + "\n")
    except Exception as err:
        logger.warning(f"Failed to write log entry: {err}")

@router.post("/mcp", response_model=MCPResponse)
async def handle_mcp_request(request: MCPRequest) -> MCPResponse:
    """Route incoming MCPRequest to the appropriate processing function."""
    request_type = request.type
    metadata = request.agent_state.metadata

    if request_type == "agent_step":
        return await _process_classification(request, metadata.get("model", "llama3"))

    if request_type == "tool_use":
        return await _process_move(request)

    raise HTTPException(status_code=400, detail="Unsupported request type")

async def _process_classification(request: MCPRequest, model_name: str) -> MCPResponse:
    """
    Classify the file specified in the latest agent message using the ollama backend.
    Logs the action and returns the category.
    """
    filename = request.agent_state.messages[-1].content
    try:
        category = await classify_file(filename, model_name)
    except Exception as err:
        logger.error(f"Classification error: {err}")
        raise HTTPException(status_code=500, detail=str(err))
    append_to_log("classify", filename=filename, category=category)
    return MCPResponse(type="agent_output", agent_message=category)

async def _process_move(request: MCPRequest) -> MCPResponse:
    """
    Move a file using the tools module based on metadata arguments.
    Logs the action and returns the new destination.
    """
    tool_info = request.agent_state.metadata.get("tool", {})
    args = tool_info.get("arguments", {})
    source_path = args.get("src")
    destination = args.get("dst")
    try:
        final_path = await move_file(source_path, destination)
    except Exception as err:
        logger.error(f"Move error from {source_path} to {destination}: {err}")
        raise HTTPException(status_code=500, detail=str(err))
    append_to_log("move", src=source_path, dst=final_path)
    return MCPResponse(type="agent_output", agent_message=f"Moved to {final_path}")
