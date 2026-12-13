# Democratic Shock Absorption: Historical Research Data

Research direction: **Asche Adair**. Collection, transformations, initial coding, and documentation: AI.

This repository publishes the frozen research calculations, row-level audits, source registry, adjudications, validation results, and offline reproduction code assembled for the democratic shock-absorption project. The argumentative paper is deliberately not included yet.

## Start here

- [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md) — claim-to-file map and rebuild instructions.
- [`DATA_RIGHTS.md`](DATA_RIGHTS.md) — upstream licensing and redistribution boundaries.
- [`scripts/reproduce.py`](scripts/reproduce.py) — complete offline derived-layer rebuild.
- [`audit/validation_checks.csv`](audit/validation_checks.csv) — 36 machine-readable validation checks.
- [`audit/manual_adjudication_register.csv`](audit/manual_adjudication_register.csv) — every explicit correction, with the source value retained.
- [`release/democratic-shock-absorption-derived-replication-full-20261212.zip`](release/democratic-shock-absorption-derived-replication-full-20261212.zip) — compressed derived-data release, including the 209 MB historical V-Dem multidomain panel omitted as a loose Git blob.

## Three results the argument must explain

1. **The continuity illusion.** The pre-1775 partition of Daniel S. Smith's Eurasian ruler data contains **662 domestic depositions**. Those removals disappear inside the retrospective continuity of dynasties, nations, and civilizations. Democratic constitutional interruptions are routinely denied the same continuity.

2. **The establishment phase change.** In 1914–1945, successful-coup incidence was **5.6 per 1,000 risk-years** for democracies with at least twenty observed prior democratic years, **45.0** for younger democracies, and **77.6** for nondemocratic systems.

3. **The postwar zero.** From 1950–2025, established democracies accumulated **2,450 risk-years**, experienced **five coup attempts**, and suffered **zero successful coups**. Nondemocratic systems suffered 219 successful coups in 6,694 reconstructed risk-years; the inherited reference denominator is 6,695 and the one-year boundary discrepancy remains open.

## Integrity status

The full offline rebuild completed successfully on December 13, 2026. All **36/36** package validation checks passed. The repository does not convert open research tasks into completed work: independent second coding and several broader historical collection tasks remain explicitly open in [`audit/open_research_tasks.csv`](audit/open_research_tasks.csv).

The original complete research archive has SHA-256:

`34cc1f5a8dd66288dfcc1281bb6bad798b827c8a9764de9488f1b16e242a0365`

Third-party source files are redistributed only where their licenses permit it. For other originals, the repository publishes stable acquisition locators, expected paths, and exact checksums so the bytes can be independently retrieved and verified without pretending that public availability transfers copyright.
