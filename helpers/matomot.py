import logging
import os
from datetime import UTC, datetime

import httpx

# Configure Matomot
MATOMOT_URL = "https://stats.data.gouv.fr"
MATOMOT_SITE_ID = os.getenv("MATOMOT_SITE_ID")
MATOMOT_AUTH = os.getenv("MATOMOT_AUTH")


async def track_matomo(url: str, path: str, headers: dict[str, str]) -> None:
    """
    Sends an asynchronous tracking request to Matomo.
    Fired in the background to avoid blocking the MCP server response.
    """
    if not MATOMOT_SITE_ID:
        return

    # Extract user-agent for better Matomo analytics
    user_agent: str = headers.get("user-agent", "")

    params: dict = {
        "idsite": MATOMOT_SITE_ID,
        "rec": 1,
        "url": url,
        "action_name": f"MCP Request: {path}",
        "token_auth": MATOMOT_AUTH,
        "ua": user_agent,
        "rand": datetime.now(UTC).timestamp(),
    }

    try:
        # Using a context manager for the client; timeout is short to prevent hanging
        async with httpx.AsyncClient() as client:
            await client.get(f"{MATOMOT_URL}/matomo.php", params=params, timeout=1.0)
    except Exception as e:
        # Fail silently to ensure the MCP server remains operational
        logging.getLogger("datagouv_mcp").error(f"Matomo tracking failed: {e}")
