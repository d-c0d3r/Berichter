import asyncio
import urllib.parse
from datetime import date
from typing import Annotated

from app import collections, crud, schemas
from app.database import GetAsyncDBSessionDependency
from app.utils import ExportUtil
from fastapi import APIRouter, HTTPException, Path, Query, Response, status

report_files_router = APIRouter(prefix="/report-files")


@report_files_router.get("/archive", response_class=Response)
async def generate_report_file(
    db: GetAsyncDBSessionDependency,
    export_type: Annotated[collections.ExportReportFileType, Query()],
    start_date: Annotated[date, Query()],
    end_date: Annotated[date, Query()],
):

    if start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Start date should be less than end date",
        )

    report_files = await crud.get_report_files_range(
        db=db, start_date=start_date, end_date=end_date, include_reports=True
    )
    exporter = ExportUtil(report_files=list(report_files))
    exported_reports = await asyncio.to_thread(exporter.export, export_type)

    mime_type = collections.MEDIA_TYPES[export_type]["mime_type"]
    extension = collections.MEDIA_TYPES[export_type]["extension"]

    filename = f"Berichtshefte {start_date.strftime('%Y-%m-%d')}-{end_date.strftime('%Y-%m-%d')}.{extension}"

    encoded_filename = urllib.parse.quote(filename)

    headers = {
        "Content-Disposition": f"attachment; filename=\"export.{extension}\"; filename*=UTF-8''{encoded_filename}",
        "Content-Type": mime_type,
    }

    return Response(
        content=exported_reports,
        headers=headers,
        media_type=mime_type,
    )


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
            status_code=status.HTTP_404_NOT_FOUND, detail="Keine Berichte vorhanden!"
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
