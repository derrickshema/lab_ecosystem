from datetime import datetime, timezone

from sqlmodel import SQLModel, Field, Column
from sqlalchemy import DateTime, func

from .enums import LoincStatus, OrderObservation


class LoincTerm(SQLModel, table=True):
    """
        This is a model from which lab test can be constructed.
    """
    __tablename__ = "loinc_term" # for table custom naming. Overrides default (loincterm)

    loinc_code: str = Field(index=True, primary_key=True)
    component: str
    loinc_property: str
    time_aspect: str
    system: str = Field(index=True)
    scale_type: str
    method_type: str | None = Field(index=True, default=None)
    long_common_name: str
    short_name: str | None = Field(default=None)
    display_name: str | None = Field(default=None)
    related_names: str
    status: LoincStatus
    loinc_class: str
    class_type: int
    order_observation: OrderObservation | None = Field(default=None)
    version_last_changed: str
    example_ucum_units: str | None = Field(default=None)
    common_test_rank: int = Field(default=0)
    external_copyright_notice: str | None = Field(default=None)
    loinc_version: str
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(DateTime(timezone=True), server_default=func.now()),
        )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(
            DateTime(timezone=True),
            server_default=func.now(),
            onupdate=lambda: datetime.now(timezone.utc),
            ),
        )   