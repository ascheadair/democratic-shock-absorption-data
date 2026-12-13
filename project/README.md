# Expanded historical research release

The research population remains1775–2025, divided into M1–M5, with premodern evidence in a separate layer. Read `14_outputs/research_handoff.md` for findings and exact limits. This release preserves the original postwar result and adds substantive political, cabinet/coalition, contention, conflict, economic, disaster, epidemic, foreign-action, cost, recovery and material evidence before1946.

This is not a completed global census or an independently second-coded final research package. Source-native records, target research population and actual analytical risk sets are distinct. Gate status and ten open research tasks are explicit. No missing early observation is filled by a postwar outcome or an assumed zero.

## Navigation

- `prior_release/Democratic_Shock_Absorption_Research.zip`: original byte-identical release, including its raw sources and scripts. New scripts read original BMR and NMC bytes directly from this archive. The duplicate extracted90MB V-Dem raw ZIP is omitted from the outer archive; its exact original remains inside the frozen ZIP and the offline loader reads it there.
- `00_project/SCOPE_CONTRACT.md`: unchanged controlling research specification.
- `01_raw_sources`: unchanged acquired datasets, original coding documents, public documents and web snapshots, with response sidecars. `readable_text` is a derived searchable layer, not original bytes.
- `02_source_registry`: source IDs/URLs/checksums, acquisition audit, bibliography, source dependencies, claims and table inventory.
- `03_entity_crosswalk`: explicit native identifiers and year-specific political-status evidence. Source political units are not automatically nations or sovereign states.
- `04`–`10`: source-native and explicitly transformed institutional, shock, external, cost, recovery, context and premodern tables.
- `11_narrative_corpus`:30 purpose-selected passages; no representative prevalence claim.
- `12_case_dossiers`:18 new comparative profiles plus the frozen original dossiers in `prior_release`.
- `13_quality_control`: coverage by variable/period/entity, join exceptions, source conflicts, source checks, independent-review status, readiness gates and remaining research tasks.
- `14_outputs`: calculations, row-level audit files, figure and research handoff. Filenames identify bounded source-based outputs rather than pretending an incompletely researched worldwide dataset is fully analysis-ready.

## Rebuild

Run `python scripts/reproduce.py` from any working directory after extracting the complete package. It uses preserved files offline and starts each stage in a fresh process. Python dependencies are in `scripts/requirements.txt`; readable PDF extraction additionally uses `pdftotext`. Optional acquisition scripts document retrieval and follow only publicly identified links; they are not part of an offline rebuild.

Source-native uncertainty and mistakes are retained. Corrections live in adjudication columns and the decision log. All new manual coding is single-analyst work pending independent review. Source author checks are not represented as a second coder for this project.
