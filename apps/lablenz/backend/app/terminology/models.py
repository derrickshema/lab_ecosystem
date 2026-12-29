from datetime import datetime, timezone

from sqlmodel import SQLModel, Field, Column
from sqlalchemy import DateTime, func, Enum as SAEnum

from .enums import LoincStatus, OrderObservation


class LoincTerm(SQLModel, table=True):
    """
        This is a model from which lab test can be constructed.
    """
    __tablename__ = "loinc_term" # for table custom naming. Overrides default (loincterm)

    loinc_code: str = Field(primary_key=True)
    component: str = Field(index=True)
    loinc_property: str
    time_aspect: str
    system: str = Field(index=True)
    scale_type: str
    method_type: str | None = Field(default=None)
    long_common_name: str
    short_name: str | None = Field(default=None)
    display_name: str | None = Field(default=None)
    related_names: str
    status: LoincStatus = Field(
        sa_column=Column(
            SAEnum(LoincStatus, 
                   name="loinc_status", 
                   create_type=True,
                   values_callable=lambda e: [member.value for member in e]), 
            nullable=False)
    )
    loinc_class: str
    class_type: int = Field(index=True)
    order_observation: OrderObservation | None = Field(
        default=None,
        sa_column=Column(
            SAEnum(
                OrderObservation,
                name="loinc_order_observation",
                create_type=True,
                values_callable=lambda e: [member.value for member in e]
            ),
            nullable=True
        )
    )
    example_ucum_units: str | None = Field(default=None)
    common_test_rank: int = Field(default=0)
    version_last_changed: str
    loinc_version: str
    external_copyright_notice: str | None = Field(default=None)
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