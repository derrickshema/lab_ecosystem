from enum import StrEnum

class LoincStatus(StrEnum):
    ACTIVE = "ACTIVE"
    TRIAL = "TRIAL"
    DISCOURAGED = "DISCOURAGED"
    DEPRECATED = "DEPRECATED"

class OrderObservation(StrEnum):
    BOTH = "Both"
    OBSERVATION = "Observation"
    ORDER = "Order"
    SUBSET = "Subset"