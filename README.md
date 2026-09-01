> **⚠️ Proprietary — All Rights Reserved.** © 2026 Sandeep Grover. This repository is licensed to Sandeep Grover and may **not** be used, run, copied, modified, distributed, or used to train models without prior written permission. Public visibility does not grant a license. See [LICENSE](LICENSE).

---

# DNA Biological-Age Pipeline (demo)

A runnable reference implementation of the core of a DNA-based biological-age
platform: take DNA-methylation data from the lab, apply a published epigenetic
clock, and return a biological-age score with age acceleration and a
plain-language summary.

This repo demonstrates the **bioinformatics core** that sits between the lab and
the user-facing report. It ships an illustrative clock so it runs end-to-end
with no external dependencies.

## What "biological age from DNA" actually means

A saliva or blood sample is run on a DNA-methylation array (e.g. Illumina EPIC)
or via targeted bisulfite sequencing. The lab returns a **beta value** (0-1) per
CpG site. An *epigenetic clock* is a weighted sum of selected CpG betas,
calibrated against chronological age:

```
biological_age = anti_transform( intercept + Σ coef_i * beta_i )
```

Well-known clocks: Horvath (2013, multi-tissue), Hannum (2013, blood),
PhenoAge (Levine 2018), GrimAge, DunedinPACE. The difference between predicted
biological age and chronological age is **age acceleration** -- the headline
number the user sees.

## Pipeline

```
saliva kit  ->  lab (methylation array)  ->  beta-value CSV
                                                  |
                                          [ this repo ]
                                                  v
                       clock scoring  ->  biological age + acceleration
                                                  v
                            results API  ->  user report (web / PDF)
```

## Run it

```bash
python main.py                         # bundled sample, chronological age 42
python main.py --betas sample_data.csv --age 35
```

Output:

```json
{
  "chronological_age": 42.0,
  "biological_age": 46.0,
  "age_acceleration": 4.0,
  "band": "accelerated",
  "coverage": 1.0,
  "summary": "Biological age 46.0 vs chronological 42.0 -- 4.0 years older ..."
}
```

## Files

| File | Role |
|------|------|
| `biological_age/clock.py`  | Epigenetic clock model + Horvath age transform |
| `biological_age/report.py` | Age-acceleration logic and user summary |
| `main.py`                  | CLI entry point: CSV in, JSON result out |
| `sample_data.csv`          | Example beta-value panel |

## Production notes

- Full clock coefficient tables load from the published supplementary CSVs.
- Quality control: detection p-values, sample-swap checks, sex prediction from
  X/Y probes, and panel-coverage gating before a score is released.
- The results API (FastAPI) and the templated report (HTML/PDF) wrap this core.

---
Dr. Sandeep Grover -- PhD Data Science, genomics & epigenetic epidemiology.
