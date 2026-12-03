from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from src.api.routers import clients, debts


def create_app(data_path: str | Path = Path("data")) -> FastAPI:
    application = FastAPI(title="Gestão de Dívidas")
    application.state.data_path = Path(data_path)

    @application.exception_handler(RequestValidationError)
    async def validation_error_handler(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content={"message": "Dados ausentes ou inválidos."},
        )

    @application.exception_handler(HTTPException)
    async def http_error_handler(
        request: Request,
        exc: HTTPException,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"message": str(exc.detail)},
            headers=exc.headers,
        )

    application.include_router(clients.router)
    application.include_router(debts.router)

    web_directory = Path(__file__).resolve().parent.parent / "web"
    application.mount(
        "/",
        StaticFiles(directory=web_directory, html=True),
        name="web",
    )
    return application


app = create_app()
