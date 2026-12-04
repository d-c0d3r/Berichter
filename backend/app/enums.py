from enum import Enum


class AbsenceType(Enum, str):
    URLAUB = " - Urlaubstag."
    KRANKHEIT = "- Krankheit."
