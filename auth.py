import os
import secrets

from dotenv import load_dotenv
from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

load_dotenv()

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def require_api_key(api_key: str | None = Security(api_key_header)):
    expected = os.getenv("API_KEY")
    if (
        not expected
        or not api_key
        or not secrets.compare_digest(api_key.encode(), expected.encode())
    ):
        raise HTTPException(status_code=401, detail="Invalid or missing API key")
