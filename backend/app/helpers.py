import asyncio
import logging
from datetime import date, timedelta

import ollama

from app import models
from app.settings import settings

logger = logging.getLogger(__name__)
sem = asyncio.Semaphore(1)


def get_new_apprenticeship_week_number(target_date: date):
    """
    Get the week number for a given target date.

    :param target_date: The target date
    :return: The week number for the target date
    """

    first_monday, _ = get_week_bounds(settings.AUSBILDUNG_START_DATE)
    week_start, _ = get_week_bounds(target_date=target_date)

    return ((week_start - first_monday).days // 7) + 1


def get_week_bounds(target_date: date):
    """
    Get the start and end dates of the week containing the target date.

    :param target_date: The target date
    :return: A tuple containing the start and end dates of the week
    """

    week_start = target_date - timedelta(days=target_date.weekday())
    week_end = week_start + timedelta(days=4)

    return week_start, week_end


def build_report_file_name(report_file_number: int, target_date: date) -> str:
    """
    Build a report file name from the report file number and the target date.
    The report file name is formatted as follows:

    Berichtsheft Woche {report_file_number} ({week_start}-{week_end})

    where:
    - report_file_number is the number of the report file
    - week_start is the start date of the week
    - week_end is the end date of the week

    :param report_file_number: The number of the report file
    :param target_date: The target date for the report file
    :return: The built report file name
    """

    week_start, week_end = get_week_bounds(target_date)

    target_report_file_name = settings.BERICHTSHEFT_BASE_FILENAME.format(
        report_file_number=report_file_number,
        week_start=week_start.strftime("%d.%m.%Y"),
        week_end=week_end.strftime("%d.%m.%Y"),
    )

    return target_report_file_name


def get_dictionary_with_reports_from_report_file(
    report_file: models.ReportFile,
):
    """
    Fill the report file dictionary with the given report file reports.
    If the fill_empty parameter is True, the missing reports will be filled with empty values.

    :param report_file_dict: The dictionary to fill with the report file
    :param report_file: The report file to fill the dictionary with
    :param fill_empty: Whether to fill the dictionary with empty values
    :return: The filled report file dictionary
    """

    reports_dict = {}

    for report in report_file.reports:
        reports_dict[report.report_date.weekday()] = report.content

    return reports_dict


async def __generate_report_with_ai(
    llm: ollama.AsyncClient, notes: str, chunks: list[str]
):

    message = {"role": "user", "content": notes}

    # Generate report using LLM
    async for part in await llm.chat(
        model=settings.BERICHTER_MODEL,
        messages=[message],
        stream=True,
        think=False,
    ):
        chunk = part["message"]["content"]
        chunks.append(chunk)
        yield chunk


async def generate_and_stream_report(use_ai: bool, llm: ollama.AsyncClient, notes: str):
    chunks = []

    if notes.lower() in ("urlaub", "krankmeldung"):
        use_ai = False

    try:
        if use_ai:
            async with sem:
                async for chunk in __generate_report_with_ai(
                    llm=llm, notes=notes, chunks=chunks
                ):
                    yield chunk
        else:
            yield notes

    except Exception as ex:
        logging.exception(f"Failed generating report: {ex}")
        yield notes
