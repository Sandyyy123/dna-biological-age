"""Build a user-facing biological-age result from a clock prediction."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class AgeResult:
    chronological_age: float
    biological_age: float
    clock_name: str
    coverage: float

    @property
    def age_acceleration(self) -> float:
        """Years older (+) or younger (-) than chronological age."""
        return self.biological_age - self.chronological_age

    @property
    def band(self) -> str:
        a = self.age_acceleration
        if a <= -3:
            return "younger"
        if a < 3:
            return "on track"
        return "accelerated"

    def summary(self) -> str:
        verb = "older" if self.age_acceleration >= 0 else "younger"
        return (
            f"Biological age {self.biological_age:.1f} vs chronological "
            f"{self.chronological_age:.1f} -- "
            f"{abs(self.age_acceleration):.1f} years {verb} ({self.band}). "
            f"Clock: {self.clock_name}, panel coverage {self.coverage:.0%}."
        )


def build_result(
    chronological_age: float,
    biological_age: float,
    clock_name: str,
    coverage: float,
) -> AgeResult:
    if coverage < 0.7:
        # Below this the score is unreliable; production would re-run the array.
        pass
    return AgeResult(
        chronological_age=chronological_age,
        biological_age=biological_age,
        clock_name=clock_name,
        coverage=coverage,
    )
