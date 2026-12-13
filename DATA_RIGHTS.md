# Data rights and frozen originals

This repository distinguishes **publicly accessible** from **licensed for redistribution**.

The research archive contains government records, open datasets, public-author downloads, publisher supplements, website snapshots, and copyrighted excerpts. A file being downloadable does not transfer ownership or authorize relicensing. Accordingly:

- Clearly permissive originals are included under `frozen-originals/permissive/` with their upstream notices and attribution requirements.
- Government and public-domain records may be added with their original provenance intact.
- Sources whose redistribution terms are absent, ambiguous, account-bound, or publisher-controlled are represented by their stable URL, acquisition record, expected path, and SHA-256 checksum in `source-registry/sources.csv` and `source-registry/acquisition_log.csv`.
- Derived factual tables, project code, decisions, joins, and adjudications remain separate from upstream originals.
- No repository-level license supersedes an upstream source license.

The headline premodern source is Daniel S. Smith's 2025 Harvard Dataverse release, DOI `10.7910/DVN/D1XSBR`, licensed CC BY 4.0. Its ruler, dynasty, polity-century, README, supplement, and original replication-code files are preserved under `frozen-originals/permissive/`.

V-Dem v16 data are recorded as CC BY-SA 4.0 in the source registry. Other central sources—including BMR 4.0—were publicly downloadable but did not state redistribution terms on the acquired landing page. Those files are not silently relicensed here.

For every source, consult the `license_or_access_limits`, `stable_url`, `stored_path`, and `checksum` columns in `source-registry/sources.csv`.
