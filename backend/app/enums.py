from enum import StrEnum


class AbsenceType(StrEnum, str):
    URLAUB = "Urlaubstag"
    KRANKHEIT = "Krankheit"
