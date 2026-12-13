# Reproducibility

## Claim-to-file map

| Claim | Summary file | Row-level or source-level audit |
| --- | --- | --- |
| 662 pre-1775 domestic ruler depositions | `audit/expanded_source_import_summary.json`; `audit/validation_checks.csv` | `data/premodern/smith_rulers_with_period_censoring.csv` |
| Interwar 20-year split: 5.6 / 45.0 / 77.6 per 1,000 | `data/outputs/historical_maturity_comparison_adjudicated.csv` | `data/outputs/pipe_bmr_prior_year_join_audit.csv`; `data/outputs/pipe_coup_classification_outcomes_and_intervention_audit.csv` |
| Postwar 2,450 risk-years / 5 attempts / 0 successes | `data/outputs/original_postwar_replication_and_reference.csv` | `data/outputs/original_postwar_replication_risk_and_events.csv` |
| HRD US 1920–1964 false nonmilitary-coup classification | `audit/manual_adjudication_register.csv`; `audit/unresolved_conflicts.csv` | `data/regime-audits/hrd_terminations_with_pre_year_classification.csv`; `data/regime-audits/hrd2023_named_regime_spells.csv` |
| Shared HRD/V-Dem lineage is not independent corroboration | `data/outputs/hrd_named_regime_termination_comparison.csv` | `data/regime-audits/vdem_named_regime_spells.csv`; source lineage in `source-registry/source_dependencies.csv` |

## Rebuild

The complete frozen package rebuilds derived layers without network access:

```bash
python3 -m pip install -r scripts/requirements.txt
python3 scripts/reproduce.py
```

`scripts/reproduce.py` launches each build stage in a fresh process and finishes with `scripts/validate_package.py`. The verified rebuild produced:

```text
checks: 36
passed: 36
failed: 0
```

The public repository contains the complete code, derived claim tables, key row-level audits, source registry, permissively redistributable originals used by the headline claims, and hashes/locators for every remaining original. The full frozen internal archive is not licensed as a new collective work over third-party materials; upstream rights remain upstream.

## Hashes

The release checksum record is preserved at `release/Democratic_Shock_Absorption_Expanded_Historical_Research_20261212_SHA256.txt`.

The outer archive was independently rehashed before repository preparation and matched the recorded value byte-for-byte.

## Adjudication rule

Raw source values are never silently overwritten. Corrections appear in separately named adjudication fields and in `audit/manual_adjudication_register.csv`. The native India 2006 PIPE value, the HRD US 1964 value, and the duplicated CrisisDB Qin/Qing note remain present in their source layers even when excluded from an adjudicated calculation.
