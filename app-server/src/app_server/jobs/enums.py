from enum import StrEnum


class Modality(StrEnum):
    ONSITE = "onsite"
    HYBRID = "hybrid"
    REMOTE = "remote"


class SalaryPeriod(StrEnum):
    HOUR = "hour"
    DAY = "day"
    WEEK = "week"
    MONTH = "month"
    YEAR = "year"


class JobStatus(StrEnum):
    NEW = "new"
    INTERESTED = "interested"
    APPLIED = "applied"
    DISCARDED = "discarded"


class RiskOverride(StrEnum):
    TRUSTED = "trusted"
    SUSPICIOUS = "suspicious"
