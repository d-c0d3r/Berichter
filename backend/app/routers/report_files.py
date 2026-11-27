from datetime import date
from typing import Annotated, Literal
import os
import urllib.parse

from fastapi import (
    Depends,
    APIRouter,
    HTTPException,
    Response,
    status,
    Request,
    Query,
    Path
)
from fastapi.responses import Response

from app import crud, schemas, helpers, collections
from app.utils import ExportUtil, docxutil
from app.database import GetAsyncDBSessionDependency


report_files_router = APIRouter(prefix="/report-files")


@report_files_router.get(
    "/{target_date}", response_model=schemas.ReportFileWithReportsResponse
)
async def get_reports_for_week(
    db: GetAsyncDBSessionDependency,
    target_date: Annotated[date, Path()],
):

    report_file = await crud.get_report_file_by_date(
        db=db, target_date=target_date, include_reports=True
    )

    if not report_file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Keine Berichte vorhanden!"
        )

    return report_file


@report_files_router.get(
    "/", response_model=list[schemas.ReportFileWithReportsResponse]
)
async def get_reports_for_weeks(
    db: GetAsyncDBSessionDependency,
    limit: Annotated[int, Query()] = 10,
    offset: Annotated[int, Query()] = 0,
):

    report_files = await crud.get_report_files(
        db=db, limit=limit, offset=offset, include_reports=True
    )

    return report_files

@report_files_router.post("/archive", response_class=Response)
async def generate_report_file(
    db: GetAsyncDBSessionDependency,
    export_type: Annotated[collections.ExportReportFileType, Query()],
    start_date: Annotated[date, Query()],
    end_date: Annotated[date, Query()],
):

    files = []


    if start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Start date should be less than end date",
        )

    report_files = await crud.get_report_files_range(
        db=db,
        start_date=start_date,
        end_date=end_date,
        include_reports=True
    )
    exporter = ExportUtil(report_files=list(report_files))

    exported_reports = exporter.export(export_type=export_type)
    mime_type = collections.MEDIA_TYPES[export_type]["mime_type"]
    extension = collections.MEDIA_TYPES[export_type]["extension"]

    filename = f"Berichtshefte {start_date.strftime('%Y-%m-%d')}-{end_date.strftime('%Y-%m-%d')}.{extension}"

    encoded_filename = urllib.parse.quote(filename)

    headers = {
        "Content-Disposition": f"attachment; filename=\"{encoded_filename}\"",
        "Content-Type": mime_type
    }

    return Response(
        content=exported_reports,
        headers=headers,
        media_type=mime_type,
    )
