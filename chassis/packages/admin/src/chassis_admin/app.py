from __future__ import annotations

from chassis_repo.session import get_session
from fastapi import FastAPI, Form, Query, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from jinja2 import Environment, PackageLoader
from sqlalchemy import func, select
from sqlalchemy.orm import DeclarativeBase

from chassis_admin.auth import AdminAuthConfig, require_auth, sign_session

_templates: Environment = Environment(
    loader=PackageLoader("chassis_admin", "templates"),
    autoescape=True,
)


def _get_columns(model: type[DeclarativeBase]) -> list[str]:
    return [c.name for c in model.__table__.columns]


def _row_to_dict(row: object, columns: list[str]) -> dict[str, object]:
    return {col: getattr(row, col, None) for col in columns}


def create_admin_app(
    *,
    models: dict[str, type[DeclarativeBase]],
    auth: AdminAuthConfig,
) -> FastAPI:
    app: FastAPI = FastAPI()

    @app.get("/login", response_model=None)
    async def login_page(_request: Request) -> Response:
        return HTMLResponse(_templates.get_template("login.html").render(error=False))

    @app.post("/login", response_model=None)
    async def login_submit(
        _request: Request,
        username: str = Form(...),
        password: str = Form(...),
    ) -> Response:
        if username == auth.username and password == auth.password:
            token: str = sign_session(auth)
            response: RedirectResponse = RedirectResponse(url="/", status_code=302)
            response.set_cookie("session", token, httponly=True)
            return response
        return HTMLResponse(
            _templates.get_template("login.html").render(error=True),
            status_code=200,
        )

    @app.get("/logout", response_model=None)
    async def logout() -> Response:
        response: RedirectResponse = RedirectResponse(url="/login", status_code=302)
        response.delete_cookie("session")
        return response

    @app.get("/", response_model=None)
    async def dashboard(request: Request) -> Response:
        redirect: RedirectResponse | None = require_auth(request, auth)
        if redirect is not None:
            return redirect

        model_list: list[dict[str, object]] = []
        async for session in get_session():
            for name, model in models.items():
                result = await session.execute(select(func.count()).select_from(model))
                count: int = result.scalar_one()
                model_list.append({"name": name, "count": count})

        return HTMLResponse(_templates.get_template("dashboard.html").render(models=model_list))

    @app.get("/{model_name}/", response_model=None)
    async def table_view(
        request: Request,
        model_name: str,
        page: int = Query(default=1, ge=1),
    ) -> Response:
        redirect: RedirectResponse | None = require_auth(request, auth)
        if redirect is not None:
            return redirect

        if model_name not in models:
            return HTMLResponse("<h1>Not Found</h1>", status_code=404)

        model: type[DeclarativeBase] = models[model_name]
        columns: list[str] = _get_columns(model)
        per_page: int = 20

        async for session in get_session():
            count_result = await session.execute(select(func.count()).select_from(model))
            total: int = count_result.scalar_one()
            total_pages: int = max(1, (total + per_page - 1) // per_page)

            offset_val: int = (page - 1) * per_page
            stmt = select(model).offset(offset_val).limit(per_page)
            result = await session.execute(stmt)
            rows: list[object] = list(result.scalars().all())
            row_dicts: list[dict[str, object]] = [_row_to_dict(r, columns) for r in rows]

        return HTMLResponse(
            _templates.get_template("table.html").render(
                model_name=model_name,
                columns=columns,
                rows=row_dicts,
                page=page,
                total_pages=total_pages,
            )
        )

    @app.get("/{model_name}/{record_id}/", response_model=None)
    async def record_detail(
        request: Request,
        model_name: str,
        record_id: str,
    ) -> Response:
        redirect: RedirectResponse | None = require_auth(request, auth)
        if redirect is not None:
            return redirect

        if model_name not in models:
            return HTMLResponse("<h1>Not Found</h1>", status_code=404)

        model: type[DeclarativeBase] = models[model_name]
        columns: list[str] = _get_columns(model)

        async for session in get_session():
            entity: object | None = await session.get(model, record_id)
            if entity is None:
                return HTMLResponse("<h1>Record Not Found</h1>", status_code=404)
            fields: dict[str, object] = _row_to_dict(entity, columns)

        return HTMLResponse(
            _templates.get_template("detail.html").render(
                model_name=model_name,
                record_id=record_id,
                fields=fields,
            )
        )

    return app
