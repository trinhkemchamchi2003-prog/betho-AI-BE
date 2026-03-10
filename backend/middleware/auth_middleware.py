from dataclasses import dataclass
from typing import Optional

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response, JSONResponse

from backend.config.jwt import _decode


@dataclass
class CurrentUser:
    user_id: int
    email: Optional[str] = None


class AuthMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, exempt_paths=None, protected_prefixes=None):
        super().__init__(app)
        self.exempt_paths = exempt_paths or set()
        self.protected_prefixes = protected_prefixes or tuple()

    async def dispatch(self, request: Request, call_next) -> Response:
        path = request.url.path

        if path in self.exempt_paths:
            return await call_next(request)

        if self.protected_prefixes and not path.startswith(self.protected_prefixes):
            return await call_next(request)

        auth = request.headers.get("Authorization")
        if not auth or not auth.startswith("Bearer "):
            return JSONResponse(
                status_code=401,
                content={"detail": "Missing Authorization Bearer token"},
            )

        token = auth.split(" ", 1)[1].strip()
        payload = _decode(token)

        if not payload or payload.get("typ") != "access":
            return JSONResponse(
                status_code=401,
                content={"detail": "Invalid or expired access token"},
            )

        try:
            user_id = int(payload["sub"])
        except Exception:
            return JSONResponse(
                status_code=401,
                content={"detail": "Invalid token subject"},
            )

        request.state.user = CurrentUser(user_id=user_id, email=payload.get("email"))
        return await call_next(request)
