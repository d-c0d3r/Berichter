from datetime import date

from pydantic import BaseModel


class ReportDateResponse(BaseModel):
    report_dates: list[date]
    count: int


class ReportResponse(BaseModel):
    id: int
    report_date: date
    content: str
