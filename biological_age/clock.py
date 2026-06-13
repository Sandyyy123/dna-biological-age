"""Epigenetic clock computation.

Biological age from DNA methylation beta values, using a Horvath-style
penalized linear model. A clock is a set of CpG coefficients plus an
intercept; the linear predictor is passed through an age transform.

Reference clocks supported:
  - horvath2013   (multi-tissue, 353 CpGs)  -- DOI:10.1186/gb-2013-14-10-r115
  - hannum2013    (blood, 71 CpGs)          -- DOI:10.1016/j.molcel.2012.10.016
  - phenoage      (Levine 2018, 513 CpGs)   -- DOI:10.18632/aging.101414

This module ships a small illustrative coefficient set so the pipeline is
runnable end-to-end. In production the coefficient tables are loaded from the
published supplementary files (CSV) shipped alongside the clock.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


# Horvath's adult age transform: ages > 20 are linear, <= 20 are log-scaled.
_ADULT_AGE = 20.0


def _anti_transform(x: float) -> float:
    """Invert Horvath's age transformation to recover age in years."""
    if x < 0:
        return (1 + _ADULT_AGE) * math.exp(x) - 1
    return (1 + _ADULT_AGE) * x + _ADULT_AGE


@dataclass
class Clock:
    name: str
    intercept: float
    coefficients: dict[str, float]
    transform: bool = True  # apply Horvath anti-transform to the linear sum

    @property
    def cpgs(self) -> list[str]:
        return list(self.coefficients)

    def predict(self, betas: dict[str, float]) -> float:
        """Predict biological age from a CpG -> beta-value mapping.

        Missing CpGs are mean-imputed to 0.5 (array midpoint) so a partial
        panel still returns a score; the caller is told the coverage.
        """
        linear = self.intercept
        for cpg, coef in self.coefficients.items():
            beta = betas.get(cpg, 0.5)
            linear += coef * beta
        return _anti_transform(linear) if self.transform else linear

    def coverage(self, betas: dict[str, float]) -> float:
        present = sum(1 for c in self.coefficients if c in betas)
        return present / len(self.coefficients)


# Illustrative coefficient set (NOT the full published tables -- demo only).
HORVATH_DEMO = Clock(
    name="horvath2013",
    intercept=0.696,
    coefficients={
        "cg00075967": 0.129,
        "cg00374717": 0.020,
        "cg01820374": 0.072,
        "cg02085507": -0.045,
        "cg02331561": 0.310,
        "cg02867102": -0.121,
        "cg03607117": 0.084,
        "cg04474832": -0.063,
        "cg05442902": 0.231,
        "cg06493994": 0.158,
    },
)


def load_clock(name: str = "horvath2013") -> Clock:
    if name == "horvath2013":
        return HORVATH_DEMO
    raise ValueError(f"unknown clock: {name!r} (demo ships horvath2013 only)")
