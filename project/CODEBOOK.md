# Units, variables and transformation rules

The controlling detailed ontology is in SCOPE_CONTRACT. Government, regime, constitution, state, nation/historical community, ruling dynasty, ruler, cabinet member and coalition are separate objects. Counts with different units are not summed into a single failure rate.

## Source-specific files

`02_source_registry/dataset_inventory.csv` gives record units and bounded coverage for each core table. Original codebooks, native labels and notes remain authoritative for native variables. Suffixes `native`, `source`, and source IDs identify imported values. The adjudicated coup columns preserve a second layer alongside original values. No derived agreement overwrites a source classification.

The PIPE/BMR risk set uses PIPE source-independent status1/2, nonnegative known successful-coup counts, and BMR preceding-year democracy. Native numeric country identifiers are reconciled explicitly; they are not assumed to be an identical COW system merely because a codebook names COW. Consecutive democracy age is computed in the native BMR entity series before harmonization and lagged before event-year outcomes. Left-censored ages are lower bounds. No future stability is used to classify maturity.

PIPE coups use a broad force/threat-based executive-removal definition; self-coups are separate. PIPE first entry/first exit and head counts do not enumerate every government, cabinet, or coalition. HRD termination codes0/1/2 identify military/nonmilitary/self-coup endings of named regimes;13 is right-censored ongoing, never an observed failure. Annual V-Dem named regimes may omit short within-year spells. RoW categories are0 closed autocracy,1 electoral autocracy,2 electoral democracy,3 liberal democracy, with source coverage beginning1900.

Banking onset is source banking=1 after an observed preceding0. Outcomes keep annual binary-family retention, named-regime retention, first lawful executive exits, physical integrity and source economic series distinct. Annual event dates cannot establish ordering within the onset year. Nondemocratic-family retention does not establish retention of the same authoritarian regime. GDP baseline crossing can occur in the onset year and does not measure a counterfactual loss or full recovery. Missing follow-up and source ends remain censored/unknown.

WhoGov entries are annual person-position snapshots, not individual office spells; its native id labels a record and must not be treated as a stable cross-year person identifier. H-CAB and WGEU select European democratic governments; their cabinet data are not a nondemocratic comparison group. Cabinet start, end and minister/party listings remain source-defined. Ongoing or unreported end dates are not ordinary failures.

NOAA country fields are geographic labels; linked earthquakes/tsunamis/eruptions and their combined loss fields can overlap. The volcanic native publish flag has unresolved semantics. FamineWatch is a preliminary, nonexhaustive and potentially overlapping catalogue. Stefański uses modern-territory country panels, mortality averaging and allocation; its country-year0 values do not prove an independently observed absence or sovereign state status. Brecke has nested war episodes and unfinished coverage.

NMC physical measures preserve source sources/notes/quality/anomaly fields; negative measurement values are left native in the source table and converted to missing only in the separately labeled analysis-value table. CINC is not used as a substitute for measured industrialization. V-Dem GDP/pop variables are source latent-model estimates; source education/inflation series can be interpolated/extrapolated. These are not newly fabricated project observations.

Smith rulers include same-calendar-year tenures and overlapping co-rulers. Premodern censoring occurs at1775, with calendar precision exposure bounds and the author’s zero-to-one-duration sensitivity. Domestic depositions are not total ruler exits or polity collapse. CrisisDB cases are selected crises with inferred/unknown codes, not a full polity-year population. Its crisis-century range, not polity start, sets temporal eligibility.

Manual case windows are dossiers, not event counts. Manual event records have stable IDs and source locators. A threatened coup, an organized campaign, a failed coup and a successful executive seizure are different inclusion decisions. Foreign planning, funding authorization, disbursement, implementation, actor success claims and independently established causal effects remain separate stages.
