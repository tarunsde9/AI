import json
import logging
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ResourceNotFoundError
from mcp.server.mcpserver.exceptions import ToolError

from typing import Annotated
from pydantic import Field
from mcp.types import ToolAnnotations

# Create MCP server
mcp = MCPServer(
    "Training Management Server",
    log_level="INFO")

# Dataset location
DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "trainings.json"

# Configure logging
logger = logging.getLogger(__name__)

LOG_FILE = Path(__file__).resolve().parent.parent / "server.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    filename=LOG_FILE,
    filemode="a",
    force=True
)

logger.info("Training MCP server logging initialized")

# Load training data
def load_trainings():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            trainings = json.load(file)

        if not isinstance(trainings, list):
            raise ValueError("Dataset must be a list")

        required_fields = {
            "id", "name", "duration", "level", "status"
        }

        for training in trainings:
            if not isinstance(training, dict):
                raise ValueError("Invalid training record")

            if not required_fields.issubset(training.keys()):
                raise ValueError("Missing training fields")

        return trainings

    except (FileNotFoundError, json.JSONDecodeError, ValueError):
        logger.exception("Training dataset is unavailable or invalid")
        raise RuntimeError("Training data is currently unavailable.")


# Resource 1: Get all trainings
@mcp.resource("training://catalog")
def get_training_catalog():
    """Returns the complete training catalog."""
    return load_trainings()


# Resource 2: Get training details by ID
@mcp.resource("training://details/{training_id}")
def get_training_details(training_id: str):
    """Returns details of a specific training."""

    if not training_id.isdigit():
        logger.warning("Invalid resource training ID")
        raise ResourceNotFoundError("Training resource not found.")

    trainings = load_trainings()

    for training in trainings:
        if str(training["id"]) == training_id:
            logger.info("Training resource accessed: %s", training_id)
            return training

    logger.warning("Training resource not found: %s", training_id)
    raise ResourceNotFoundError("Training resource not found.")

@mcp.tool(
    annotations=ToolAnnotations(
        read_only_hint=True,
        open_world_hint=False
    )
)
def list_trainings() -> dict:
    """Returns all available training records."""

    logger.info("Tool called: list_trainings")

    trainings = load_trainings()

    logger.info("Successfully retrieved %d trainings", len(trainings))

    return {
        "count": len(trainings),
        "trainings": trainings
    }

@mcp.tool(
    annotations=ToolAnnotations(
        read_only_hint=True,
        open_world_hint=False
    )
)
def get_training(
    training_id: Annotated[int, Field(ge=1)]
) -> dict:
    """Returns a training record using its ID."""

    logger.info("Tool called: get_training, ID: %d", training_id)

    trainings = load_trainings()

    for training in trainings:
        if training["id"] == training_id:
            return {
                "success": True,
                "training": training
            }

    logger.warning("Training not found: %d", training_id)

    raise ToolError("Requested training was not found.")

@mcp.tool(
    annotations=ToolAnnotations(
        read_only_hint=True,
        open_world_hint=False
    )
)
def search_trainings(
    keyword: Annotated[str, Field(min_length=2, max_length=50)]
) -> dict:
    """Searches training records by name or level."""

    logger.info("Tool called: search_trainings")

    keyword = keyword.strip()

    if len(keyword) < 2:
        logger.warning("Search rejected: keyword too short")
        raise ToolError("Search keyword must contain at least 2 characters.")

    trainings = load_trainings()

    results = [
        training for training in trainings
        if keyword.lower() in training["name"].lower()
        or keyword.lower() in training["level"].lower()
    ]

    logger.info("Search completed. Matches: %d", len(results))

    return {
        "keyword": keyword,
        "count": len(results),
        "results": results
    }



# Start server
if __name__ == "__main__":
    mcp.run()
