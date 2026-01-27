"""Bottleneck and metric tracking models for Focus Agent."""

from datetime import date as date_type, datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, field_validator, model_validator


class BottleneckCategory(str, Enum):
    """Categories for bottleneck classification."""

    TECHNICAL = "technical"
    RESOURCE = "resource"
    KNOWLEDGE = "knowledge"
    EXTERNAL = "external"
    UNCLEAR = "unclear"


class BottleneckStatus(str, Enum):
    """Status of a bottleneck."""

    ACTIVE = "active"
    RESOLVED = "resolved"
    SHIFTED = "shifted"


class DataPoint(BaseModel):
    """A single metric measurement at a point in time.

    Attributes:
        recorded_date: When the measurement was taken
        value: The measured value
    """

    recorded_date: date_type = Field(..., description="Measurement date")
    value: float = Field(..., description="Measured value")


class MetricTracker(BaseModel):
    """Tracks a metric over time for plateau detection.

    Attributes:
        name: Metric identifier (e.g., "conversion_rate", "response_time")
        unit: Unit of measurement (e.g., "percentage", "ms", "count")
        target: Success threshold value
        current: Most recent measurement
        history: Historical measurements for trend analysis
        plateau_threshold_weeks: Weeks of flat metrics before triggering shift
        plateau_threshold_percent: Percentage change considered "flat"
    """

    name: str = Field(..., min_length=1, max_length=100, description="Metric identifier")
    unit: str = Field(..., min_length=1, max_length=50, description="Unit of measurement")
    target: float = Field(..., description="Success threshold")
    current: float = Field(..., description="Most recent measurement")
    history: list[DataPoint] = Field(
        default_factory=list, description="Historical measurements"
    )
    plateau_threshold_weeks: int = Field(
        default=2, ge=1, le=4, description="Weeks before plateau detection"
    )
    plateau_threshold_percent: float = Field(
        default=5.0, ge=0, le=100, description="Percentage change considered flat"
    )

    def is_plateau(self) -> bool:
        """Check if the metric has plateaued (no significant change recently).

        Returns:
            True if metric has been flat for plateau_threshold_weeks
        """
        if len(self.history) < self.plateau_threshold_weeks:
            return False

        # Get recent data points
        recent = sorted(self.history, key=lambda x: x.recorded_date, reverse=True)[
            : self.plateau_threshold_weeks
        ]

        if len(recent) < 2:
            return False

        # Check if all recent values are within threshold of each other
        values = [dp.value for dp in recent]
        min_val, max_val = min(values), max(values)

        if min_val == 0:
            return max_val == 0

        percent_change = ((max_val - min_val) / abs(min_val)) * 100
        return percent_change <= self.plateau_threshold_percent

    def add_measurement(self, value: float, measurement_date: Optional[date_type] = None) -> None:
        """Add a new measurement to the history.

        Args:
            value: The measured value
            measurement_date: When the measurement was taken (defaults to today)
        """
        if measurement_date is None:
            measurement_date = date_type.today()

        self.current = value
        self.history.append(DataPoint(recorded_date=measurement_date, value=value))

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "name": "onboarding_conversion_rate",
                    "unit": "percentage",
                    "target": 50.0,
                    "current": 30.0,
                    "history": [
                        {"recorded_date": "2026-01-27", "value": 30.0},
                        {"recorded_date": "2026-01-30", "value": 31.0},
                    ],
                }
            ]
        }
    }


class Bottleneck(BaseModel):
    """The single limiting factor preventing project progress.

    Attributes:
        description: One-sentence bottleneck statement (max 200 chars)
        identified_at: When bottleneck was first identified
        last_validated_at: Most recent check-in confirming bottleneck still valid
        category: Classification for analysis
        metric: Associated success metric being tracked
        status: Current state (active, resolved, shifted)
        resolved_at: When the bottleneck was resolved (if applicable)
    """

    description: str = Field(
        ..., min_length=10, max_length=200, description="One-sentence bottleneck statement"
    )
    identified_at: datetime = Field(
        default_factory=datetime.now, description="When bottleneck was first identified"
    )
    last_validated_at: datetime = Field(
        default_factory=datetime.now, description="Most recent validation"
    )
    category: BottleneckCategory = Field(
        default=BottleneckCategory.UNCLEAR, description="Bottleneck classification"
    )
    metric: Optional[MetricTracker] = Field(
        default=None, description="Associated success metric"
    )
    status: BottleneckStatus = Field(
        default=BottleneckStatus.ACTIVE, description="Current state"
    )
    resolved_at: Optional[datetime] = Field(
        default=None, description="When resolved (if applicable)"
    )

    @model_validator(mode="after")
    def validate_resolved_has_timestamp(self) -> "Bottleneck":
        """Ensure resolved bottlenecks have a resolved_at timestamp."""
        if self.status == BottleneckStatus.RESOLVED and self.resolved_at is None:
            raise ValueError("Resolved bottlenecks must have a resolved_at timestamp")
        return self

    @model_validator(mode="after")
    def validate_dates_order(self) -> "Bottleneck":
        """Ensure identified_at <= last_validated_at."""
        if self.last_validated_at < self.identified_at:
            raise ValueError("last_validated_at cannot be before identified_at")
        return self

    def validate_bottleneck(self) -> None:
        """Update last_validated_at to now."""
        self.last_validated_at = datetime.now()

    def resolve(self) -> None:
        """Mark bottleneck as resolved."""
        self.status = BottleneckStatus.RESOLVED
        self.resolved_at = datetime.now()

    def shift(self) -> None:
        """Mark bottleneck as shifted (replaced by new bottleneck)."""
        self.status = BottleneckStatus.SHIFTED

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "description": "User onboarding conversion rate stuck at 30%",
                    "identified_at": "2026-01-27T10:00:00Z",
                    "last_validated_at": "2026-02-03T09:00:00Z",
                    "category": "unclear",
                    "status": "active",
                }
            ]
        }
    }
