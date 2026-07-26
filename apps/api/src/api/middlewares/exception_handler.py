import logging
from fastapi import Request, status
from fastapi.responses import JSONResponse
from src.domain.exceptions import DomainException, ServiceUnavailableException
from src.application.dtos.response_dto import StandardAPIResponse

logger = logging.getLogger(__name__)


async def domain_exception_handler(request: Request, exc: DomainException) -> JSONResponse:
    http_status = status.HTTP_400_BAD_REQUEST

    if isinstance(exc, ServiceUnavailableException):
        http_status = status.HTTP_503_SERVICE_UNAVAILABLE

    response_payload = StandardAPIResponse.fail(
        code=exc.code,
        message=exc.message,
        details=getattr(exc, "details", None),
    )

    return JSONResponse(status_code=http_status, content=response_payload.model_dump(mode="json"))


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception(f"Unhandled server error on path {request.url.path}: {str(exc)}")
    
    response_payload = StandardAPIResponse.fail(
        code="INTERNAL_SERVER_ERROR",
        message="An unexpected system error occurred.",
    )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=response_payload.model_dump(mode="json"),
    )
