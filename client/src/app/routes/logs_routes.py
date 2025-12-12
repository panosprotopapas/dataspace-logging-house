"""The router for handling keys."""

import uuid
from datetime import datetime, timedelta, timezone
from enum import Enum
from logging import getLogger
from typing import Optional

import jwt
import requests
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse, Response
from src.app.config import config

logger = getLogger(__name__)
router = APIRouter()


class Choices(Enum):
    """Represents the possible types of log entries to be returned."""

    requests = "requests"
    responses = "responses"
    all = "all"


def get_token():
    """Requests and returns an access token from DAPS"""

    # Build client_asssertion
    now = datetime.now(timezone.utc)
    payload = {
        "sub": config.connector_client_id,
        "iss": config.connector_client_id,
        "aud": config.token_url,
        "exp": now + timedelta(minutes=5),
        "iat": now,
        "jti": str(uuid.uuid4()),
    }
    client_assertion = jwt.encode(payload, config.private_key, algorithm="RS256")

    # Obtain access token
    raw_token = requests.post(
        config.token_url,
        data={
            "grant_type": "client_credentials",
            "client_id": config.connector_client_id,
            "client_assertion_type": "urn:ietf:params:oauth:client-assertion-type:jwt-bearer",
            "client_assertion": client_assertion,
        },
        timeout=10,
    )
    return raw_token.json().get("access_token", str())


@router.post("/logs", tags=["Logs"])
async def add_log(request: Request) -> JSONResponse:
    """
    Add a new log
    """

    input_logs = await request.json()
    output_logs_body = [
        {"request": log.get("request", dict()), "response": log.get("response", dict())}
        for log in input_logs
    ]
    headers = {"authorization": get_token()}

    requests.post(
        config.lhs_hostname, json=output_logs_body, headers=headers, timeout=10
    )

    return Response(status_code=200)


@router.get("/logs")
async def get_logs(
    include: Choices,
    from_time: int,
    to_time: int,
    connector_ids: Optional[str] = None,
) -> JSONResponse:
    """Query the log entries."""

    headers = {"authorization": get_token()}
    params = {"include": include.value, "from_time": from_time, "to_time": to_time}
    if connector_ids is not None:
        params["connector_ids"] = connector_ids
    response = requests.get(
        config.lhs_hostname, params=params, headers=headers, timeout=10
    )
    return JSONResponse(content=response.json(), status_code=200)
