"""Decode eLicznik energy responses without exposing customer data."""
import json


class ResponseError(Exception):
    """Unexpected or unsuccessful provider response."""


class AuthenticationRequired(ResponseError):
    """Refresh the session before retrying."""


class ServiceUnavailable(ResponseError):
    """Stop the current batch and back off."""


def decode_energy(status: int, body: str) -> dict:
    """Return the data object only after validating the response envelope."""
    if status == 401:
        raise AuthenticationRequired()
    if status == 429 or 500 <= status < 600:
        raise ServiceUnavailable()
    if status != 200:
        raise ResponseError("Unexpected HTTP status")
    if body.lstrip().startswith("<"):
        raise ServiceUnavailable("Unexpected markup")
    try:
        payload = json.loads(body)
    except ValueError:
        raise ResponseError("Malformed JSON") from None
    if not isinstance(payload, dict) or payload.get("success") is not True:
        raise ResponseError("Unsuccessful response")
    data = payload.get("data")
    if not isinstance(data, dict):
        raise ResponseError("Missing data object")
    return data
