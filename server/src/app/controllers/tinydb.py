"""TinyDB controlling functions."""

from logging import getLogger

from tinydb import Query, TinyDB

logger = getLogger(__name__)


# Initialize the TinyDB database
db = TinyDB("/tinydb/db.json")
table = db.table("logs")


def insert_entries(logs) -> bool:
    """Insert multiple entries in TinyDB"""
    try:
        table.insert_multiple(logs)
    except Exception as e:
        logger.error("Failed to insert new logs in DB: %s", e)
        return False
    return True


def get_entries(from_time, to_time, include, connector_ids):
    """Search DB for entries"""
    query = Query()
    conditions = (query.timestamp > from_time) & (query.timestamp < to_time)
    print("include value", include.value)
    print("connector ids", connector_ids)
    if include.value == "all":
        conditions &= (query.responder.one_of(connector_ids)) | (
            query.requestor.one_of(connector_ids)
        )
    elif include.value == "requests":
        conditions &= query.requestor.one_of(connector_ids)
    elif include.value == "responses":
        conditions &= query.responder.one_of(connector_ids)

    print("conditions", conditions)

    results = table.search(conditions)
    return results
