from datetime import date

from app.schemas import ReportResponse
from pydantic import BaseModel, ConfigDict


class ReportFileWithReportsResponse(BaseModel):
    id: int
    week_start: date
    filename: str
    model_config = ConfigDict(from_attributes=True)

    reports: list[ReportResponse]
