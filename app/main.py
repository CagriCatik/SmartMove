"""
MCP File Organizer server configuration.
"""

from fastapi import FastAPI
from loguru import logger
from app.mcp import router as mcp_router

def log_startup() -> None:
    """Log a message indicating the server has started."""
    logger.info("MCP File Organizer server started.")

app = FastAPI(
    title="Smart File Organizer MCP Server",
    description="API server for managing and organizing files via MCP"
)
app.include_router(mcp_router)
app.add_event_handler("startup", log_startup)
