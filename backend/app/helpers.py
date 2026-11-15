from datetime import date, timedelta
import shutil

from app.settings import settings


def get_week_bounds(target_date: date):

    week_start = target_date - timedelta(days=target_date.weekday())
    week_end = week_start + timedelta(days=4)

    return week_start, week_end


def new_report_file_from_template(source: str, target: str) -> str:
    return shutil.copy(source, target)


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