"""Custom middleware for request logging and error handling."""

import logging
import time
from typing import Callable
from fastapi import Request, Response, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.exceptions import AppException

logger = logging.getLogger(__name__)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware for logging incoming requests and responses."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Log request details and response time.

        Args:
            request: Incoming request
            call_next: Next middleware or route handler

        Returns:
            Response from the route handler
        """
        start_time = time.time()

        # Log request
        logger.info(
            f"Request started: {request.method} {request.url.path}",
            extra={
                "method": request.method,
                "path": request.url.path,
                "client_ip": request.client.host if request.client else None,
            },
        )

        # Process request
        response = await call_next(request)

        # Calculate processing time
        process_time = time.time() - start_time

        # Log response
        logger.info(
            f"Request completed: {request.method} {request.url.path} - "
            f"Status: {response.status_code} - Time: {process_time:.3f}s",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "process_time": process_time,
            },
        )

        # Add processing time to response headers
        response.headers["X-Process-Time"] = str(process_time)

        return response


class ErrorHandlerMiddleware(BaseHTTPMiddleware):
    """Middleware for handling exceptions and returning proper error responses."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Handle exceptions and return proper error responses.

        Args:
            request: Incoming request
            call_next: Next middleware or route handler

        Returns:
            Response from the route handler or error response
        """
        try:
            return await call_next(request)
        except AppException as exc:
            # Handle custom application exceptions
            logger.error(
                f"Application error: {exc.message}",
                extra={
                    "status_code": exc.status_code,
                    "path": request.url.path,
                    "method": request.method,
                },
                exc_info=True,
            )
            return JSONResponse(
                status_code=exc.status_code,
                content={"detail": exc.message, "error_type": exc.__class__.__name__},
            )
        except Exception as exc:
            # Handle unexpected exceptions
            logger.error(
                f"Unexpected error: {str(exc)}",
                extra={"path": request.url.path, "method": request.method},
                exc_info=True,
            )
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={
                    "detail": "An unexpected error occurred",
                    "error_type": "InternalServerError",
                },
            )
