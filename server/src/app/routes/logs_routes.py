"""The router for handling keys."""

from logging import getLogger
from time import time
from typing import List, Optional

import jwt
from fastapi import APIRouter, Header
from fastapi.responses import JSONResponse
from src.app.config import config
from src.app.controllers import tinydb
from src.app.schemas.log_schemas import Choices, LogEntry

logger = getLogger(__name__)
router = APIRouter()


@router.post("/logs")
async def add_logs(
    log_entries: List[LogEntry], authorization: str = Header(None)
) -> JSONResponse:
    """Add new log entries."""

    # Check receiving connector's token
    res_decoded_tkn = check_and_decode_token(authorization)
    if res_decoded_tkn:
        responder = res_decoded_tkn.get("referringConnector")
    else:
        return JSONResponse(
            status_code=500, content={"error": "Failed to insert entries in DB"}
        )

    # Check requesting connectors' tokens and prepare entries
    epoch_time = int(time())
    new_entries = list()
    for entry in log_entries:
        requestor_authorization = entry.request["headers"]["authorization"]
        req_decoded_tkn = check_and_decode_token(requestor_authorization)
        if req_decoded_tkn:
            requestor = req_decoded_tkn.get("referringConnector")

            new_entries.append(
                {
                    "responder": responder,
                    "requestor": requestor,
                    "entry": entry.model_dump(),
                    "timestamp": epoch_time,
                }
            )
        else:
            return JSONResponse(
                status_code=500, content={"error": "Failed to insert entries in DB"}
            )

    ok = tinydb.insert_entries(new_entries)
    if not ok:
        return JSONResponse(
            status_code=500, content={"error": "Failed to insert entries in DB"}
        )

    return JSONResponse(status_code=200, content={"message": "OK"})


@router.get("/logs")
async def get_logs(
    include: Choices,
    from_time: int,
    to_time: int,
    connector_ids: Optional[str] = None,
    authorization: str = Header(...),
) -> JSONResponse:
    """Query the log entries."""

    # Check client's token
    decoded_tkn = check_and_decode_token(authorization)
    client = decoded_tkn.get("referringConnector")

    # Check if clientis allowed to ask for logs outside their own
    # or if client asked for specific logs in the first place
    if client not in config.admin_ids or connector_ids is None:
        connector_ids = client
    # Make connector ids into a list
    connector_list = connector_ids.split(",")
    # Get entries from DB and return
    return JSONResponse(
        status_code=200,
        content=tinydb.get_entries(from_time, to_time, include, connector_list),
    )


def check_and_decode_token(tkn: str) -> tuple[dict, bool]:
    """Checks the validity of a given token and decode it when valid."""

    tkn_kid = jwt.get_unverified_header(tkn)["kid"]
    decoded_tkn = decode_token(tkn)
    tkn_iss = decoded_tkn.get("iss")

    if tkn_kid in config.keys and tkn_iss == config.iss:
        return decoded_tkn

    print("Failed to verify token authenticity.")
    return False


def decode_token(jwt_tkn):
    """Decodes token after checking the time-related validity of it"""
    try:
        return jwt.decode(
            jwt_tkn,
            options={
                "verify_signature": False,
                "require": ["exp", "iat", "nbf"],
                "verify_exp": "verify_signature",
                "verify_nbf": "verify_signature",
            },
        )
    except jwt.DecodeError as e:
        logger.error("Failed to decode token: %s", e)
        return None
