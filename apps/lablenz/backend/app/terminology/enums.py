import enum

class LoincStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    TRIAL = "TRIAL"
    DISCOURAGED = "DISCOURAGED"
    DEPRECATED = "DEPRECATED"

class OrderObservation(str, enum.Enum):
    BOTH = "Both"
    OBSERVATION = "Observation"
    ORDER = "Order"
    SUBSET = "Subset"