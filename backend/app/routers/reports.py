from datetime import date, timedelta
from typing import Annotated

from fastapi import APIRouter, Body, HTTPException, Path, Query, Request, status
from fastapi.responses import StreamingResponse

from app import aliases, crud, enums, helpers, schemas
from app.database import GetAsyncDBSessionDependency
from app.helpers import generate_and_stream_report
from app.settings import settings

reports_router = APIRouter(prefix="/reports", tags=["Reports"])


@reports_router.get("/absence-types")
async def get_absence_types():
    absence_types = [absence_type for absence_type in enums.AbsenceType]

    return {
        "absence_types": absence_types
    }


@reports_router.post("/generate", response_class=StreamingResponse)
async def generate_report(
    notes: Annotated[str, Body(max_length=400)],
    use_ai: Annotated[bool, Query()],
    request: Request,
):

    return StreamingResponse(
        generate_and_stream_report(
            use_ai=use_ai, llm=request.app.state.ollama, notes=notes
        ),
        status_code=status.HTTP_206_PARTIAL_CONTENT,
        media_type="text/plain",
    )


@reports_router.post(
    "/",
    response_model=schemas.ReportResponse,
    status_code=status.HTTP_200_OK,
)
async def accept_created_report(
    db: GetAsyncDBSessionDependency,
    content: Annotated[str, Body(max_length=400)],
    target_date: Annotated[date, Query()],
    request: Request,
    absense_type: Annotated[enums.AbsenceType | None, Query()] = None,
):

    # Check if target date is a valid workday
    if target_date.weekday() > 4:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Report can be created only on Mo-Fr!",
        )

    if absense_type is None:
        content = content.strip()

        # Check if content contains any text
        if not content:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Content must not be empty",
            )

    else:
        content = aliases.ABSENCE_ALIASES[absense_type]

    # Request report file
    report_file = await crud.get_report_file_by_date(db=db, target_date=target_date)

    # Create report file if it doesn't exist
    if not report_file:
        report_file_number = helpers.get_new_apprenticeship_week_number(
            target_date=target_date
        )

        report_file = await crud.create_new_report_file(
            db=db, target_date=target_date, report_file_number=report_file_number
        )

    # Request report
    report = await crud.get_report_by_date(db=db, report_date=target_date)

    if not report:
        # Create report if it doesn't exist
        report = await crud.create_new_report(
            db=db, report_file=report_file, report_date=target_date, content=content
        )

    else:
        # Update report
        report = await crud.update_report_by_date(
            db=db, report_date=target_date, new_content=content
        )

    return report


@reports_router.get("/missing", response_model=schemas.ReportDateResponse)
async def get_missing_reports(db: GetAsyncDBSessionDependency):

    all_reports_dates = set()
    start_date = settings.AUSBILDUNG_START_DATE
    end_date = date.today()
    current_date = start_date

    while current_date <= end_date:
        if current_date.weekday() in range(5):
            all_reports_dates.add(current_date)
        current_date += timedelta(days=1)

    existing_report_dates = set(await crud.get_reports_dates(db=db, limit=None))

    missing_report_dates = all_reports_dates - existing_report_dates
    count = len(missing_report_dates)

    return schemas.ReportDateResponse(
        report_dates=list(missing_report_dates), count=count
    )


@reports_router.get("/{report_date}", response_model=schemas.ReportResponse)
async def get_report_by_date(
    db: GetAsyncDBSessionDependency, report_date: Annotated[date, Path()]
):

    report = await crud.get_report_by_date(db=db, report_date=report_date)

    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Keine Berichte für {report_date.strftime('%d %B')} vorhanden!",
        )

    return report
