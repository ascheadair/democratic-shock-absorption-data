"""Write findings and readiness from the imported, source-bounded evidence."""
from pathlib import Path
import json,platform
import pandas as pd
from build_historical_layers import ROOT
from analyze_historical_cohorts import read

def load(name):return json.loads((ROOT/'13_quality_control'/name).read_text())
def mtable(df):
    # Avoid a tabulate dependency in the offline rebuild.
    cols=list(df.columns);rows=['| '+' | '.join(cols)+' |','| '+' | '.join(['---']*len(cols))+' |']
    rows+=['| '+' | '.join(str(x).replace('|','/') for x in row)+' |' for row in df.itertuples(index=False,name=None)]
    return '\n'.join(rows)

def main():
    build=load('historical_build_summary.json');expanded=load('expanded_source_import_summary.json');omg=load('omg_import_summary.json')
    gov=load('government_hazard_import_summary.json');material=load('material_context_summary.json')
    rates=read('14_outputs/historical_coup_comparison_adjudicated_and_FIRC_sensitivity.csv')
    maturity=read('14_outputs/historical_maturity_comparison_adjudicated.csv')
    rows=[]
    windows={'M1':'1801–1847 observed within 1775–1847 target','M2':'1848–1913','M3':'1914–1945','M4':'1946–1990','M5':'1991–2008 observed within 1991–2025 target'}
    for per in ['M1','M2','M3','M4','M5']:
        d=rates[(rates.period==per)&rates.pre_regime.eq('democratic_BMR')].iloc[0]
        n=rates[(rates.period==per)&rates.pre_regime.eq('nondemocratic_BMR')].iloc[0]
        e=maturity[(maturity.period==per)&maturity.maturity.eq('democratic_observed20plus')].iloc[0]
        rows.append({'Stratum / observed window':per+': '+windows[per],
          'All democratic years: coups / years; rate':f'{int(d.adjudicated_successful_coups)} / {int(d.risk_years):,}; {d.adjudicated_rate_per1000:.1f}',
          'Democratic ≥20 years: coups / years; rate':f'{int(e.adjudicated_coups)} / {int(e.risk_years):,}; {e.adjudicated_rate_per1000:.1f}',
          'Nondemocratic years: coups / years; rate':f'{int(n.adjudicated_successful_coups)} / {int(n.risk_years):,}; {n.adjudicated_rate_per1000:.1f}'})
    table=mtable(pd.DataFrame(rows))
    pre=rates[rates.period.isin(['M1','M2','M3'])].groupby('pre_regime').agg(risk=('risk_years','sum'),coups=('adjudicated_successful_coups','sum'))
    dpre=pre.loc['democratic_BMR'];npre=pre.loc['nondemocratic_BMR'];ratio=(npre.coups/npre.risk)/(dpre.coups/dpre.risk)
    pr=read('14_outputs/original_postwar_replication_and_reference.csv')
    findings=f'''# Democracy, Conflict, and Continuity: Expanded Historical Research Handoff

Research direction: Asche Adair. Collection, transformations and initial coding: AI.

Research population:1775–2025, with separate premodern comparisons. Research date:December12,2026, America/Chicago. Machine acquisition timestamps are retained in UTC.

**The historical expansion supports the central research argument. Successful coups are markedly less frequent in democratic risk years in every observed modern stratum, and the difference becomes especially large for established democracies. The pattern is present before1946.** In the interwar comparison, the rates are5.6 coups per1,000 years for democracies with at least20 observed prior democratic years,45.0 for younger democracies, and77.6 for nondemocratic years.

This is an expanded evidence release with a documented research queue. It is not a completed worldwide census of every required object and event from1775 onward. In particular, no global pre1950 failed-attempt census, worldwide early cabinet/coalition census, representative narrative sample or independent second historical coding has been completed. Those gaps remain assigned research tasks. They do not change the1775 starting population or convert the earlier period into background material.

## 1. The main quantitative finding now extends into the nineteenth century

The new comparison joins **PIPE2013 source-native successful-coup counts** to **BMR4.0 democracy classifications from the preceding calendar year**. Only source-independent political units with known coup counts and known prior classifications enter the risk set. Zero is used only where the source supplies a researched zero. Identity mappings, source sovereignty status and excluded joins remain visible.

Rates below are successful coups per1,000 eligible risk years. Each cell gives the numerator, denominator and rate. The final historical stratum ends in2008 for this particular source, while the research population continues through2025 using separately labeled sources.

{table}

Across the observed pre1946 risk sets, democratic years contain **{int(dpre.coups)} coups in{int(dpre.risk)} years**, versus **{int(npre.coups)} in{int(npre.risk)} nondemocratic years**:15.5 versus86.7 per1,000, a **{ratio:.2f}-fold nondemocratic/democratic rate ratio**. The earlier evidence therefore does not justify treating lower democratic coup incidence as merely a postwar artifact.

The establishment comparison is stronger than treating all democracies as one group. Before1946, the20-plus cohort has3 coups in598 observed risk years, while younger democratic years have14 in501. During1914–1945 alone, the established cohort has2/358, compared with13/289 for the younger cohort and81/1,044 nondemocratic years. This directly addresses the distinction between a democracy’s initial establishment and its subsequent ability to absorb conflict.

**The earliest quantitative democratic cell is narrow:** all47 classified democratic risk years in M1 are US years1801–1847. It is not a worldwide estimate of democratic behavior throughout1775–1847. Earlier modern political events, wars, disasters, constitutional changes and intervention have been collected separately; their absence from this particular joint risk set has not been recoded as an absence of events.

**These source definitions remain distinct.** PIPE includes successful executive removals by domestic or foreign armed force or its threat; a recorded coup is not automatically the end of a democratic family, state, nation or constitution. BMR’s historical competition/suffrage rule differs from the Regimes of the World categories used in the original postwar table. The BMR20-plus historical list includes Greece1909 and1915 and France1940 before1946, and additional postwar cases. Those records are retained for case-level interpretation. They are not deleted to extend the original zero mechanically to a different definition.

The native PIPE India2006 coup value is preserved, but the adjudicated layer sets it to zero under correction QC-PIPE-IND2006. The native file reports one head spell; the official prime-minister chronology shows continuous Manmohan Singh tenure. This changes the1991–2008 democratic numerator from12 to11 and the20-plus numerator from3 to2. All raw values, locators and the adjudication remain available.

The calculation files are `historical_coup_comparison_adjudicated_and_FIRC_sensitivity.csv`, `historical_maturity_comparison_adjudicated.csv` and their row-level audit. The figure is `historical_coup_rates_by_establishment.png`/`.svg`.

## 2. The original established-democracy zero is preserved and reproduced

The frozen1950–2025 P&T/RoW-based subset reproduces **5 attempts and0 successful coups across2,450 established-democracy risk years** exactly. It also reproduces54 attempts/23 successes for all democratic-family years and434/219 for nondemocratic years.

The democratic denominator4,379 also reproduces under the preceding-year membership/classification clock. The nondemocratic denominator reconstructs as6,694 rather than the copied6,695; all coup event counts and the displayed32.7 per1,000 rate are unchanged. Requiring an event-year row also to exist in the frozen expanded panel yields4,378 and6,692, demonstrating a separate boundary convention. The one-year discrepancy under the principal clock remains open rather than being silently repaired. See `original_postwar_replication_and_reference.csv` and its risk-year audit.

Hand-coded case records that cite P&T are not counted again as new attempts. The successful/failed event catalogue uses the original PT-* identifiers. The distinction prevents Spain1981 and Ghana1979/1981 case dossiers from duplicating dataset events.

## 3. What the expanded evidence contains

### Regimes, constitutions, governments and coalitions

The retained original release contains the CCP-derived constitutional chronology and chief-executive spell data. The expansion adds{build['hrd_spells']:,} source-defined HRD regime spells and current V-Dem named-regime records through2025, while preserving their shared lineage. Annual V-Dem coverage contains{build['vdem_rows']:,} observations across{build['vdem_countries']} source political units, with substantial historical variables from1789. Annual RoW categories start in1900; earlier observations are not assigned those categories by backfilling.

Actual cabinet records now supplement chief executives. H-CAB provides{gov['hcab']['cabinet_spells']} cabinets in20 European democratic systems and{gov['hcab']['coalition_party_spells']:,} cabinet-party spell rows, principally1919–1945 with a1918 boundary observation and the French extension through1958. The Who Governs Europe source provides{gov['wgeu']['country_start_records']:,} identified cabinet starts across48 country chronologies beginning1848, plus{gov['wgeu']['detail_government_records']:,} acquired detailed government records and{gov['wgeu']['member_records']:,} portfolio/member rows at this release. Source country coverage and missing details are listed individually; the collection does not become a global cabinet census by virtue of its early date.

WhoGov4.0 adds{gov['whogov']['country_years']:,} country-year cabinet snapshots in177 countries and{gov['whogov']['person_position_years']:,} person-position-year records,1966–2025 plus US1963–1965. Its CSV bytes match the official Dataverse MD5 values. Native record IDs are not stable person IDs across years. The imported files contain60,348 nonmissing country/person-name pairs, matching the May update note, while the current README reports60,458 individuals. That source count discrepancy remains explicit. Annual snapshots do not enumerate all changes between snapshots. HistGov’s planned worldwide1789–1966 extension was located, but the project states it remains in development.

The source-defined cabinet change rules include changes of prime minister, governing parties or a general election. A cabinet change is not automatically a regime failure; a ministerial reshuffle is not automatically a new cabinet under these definitions. H-CAB and WGEU select democratic systems, so their cabinet counts alone cannot supply a democratic/nondemocratic turnover contrast.

### Contention, violence and attempts

OMGv1 supplies{omg['native_phases']:,} opposition campaign phases,{omg['unique_campaign_ids']:,} native campaign IDs and{omg['country_years_in_file']:,} researched country-years in151 stated coverage windows,1789–2019 with one native phase starting1787. **381 phases begin before1900.** These are substantive contention records with demands, tactics, organization and sources, not merely old country labels. Original country coding documents and their references are preserved.

The release’s codebook and downloaded phase files report different totals. The native files are retained unchanged; the count discrepancy is recorded rather than repaired by dropping rows. A86-phase text-based coup/putsch/conspiracy candidate queue is an adjudication aid, not a complete pre1950 coup-attempt census. Movement phases, failed coups, riots and regime-ending uprisings remain different objects.

Brecke contributes3,708 conflict records spanning1400–2000, including1,723 overlapping1775 onward. Native nested wars and subepisodes are preserved. Neither their counts nor their estimated deaths are summed as if every row were independent. COW war-participation records, Downes civil-war onset observations and the original organized-violence sources remain available alongside this longer catalogue.

The new modern dossiers include Decembrists1825, Kapp1920, Beer Hall1923 and Japan1936, alongside the US revolutionary/confederal period, Dutch1787, Switzerland1798–1848, the US Civil War, Portugal1975–1976 and Serbia2000. Kapp shows a concrete absorption mechanism: civil-service noncooperation and mass labor action helped defeat a coup. Weimar’s later destruction does not retroactively make the1920 putsch successful. Japan1936 shows why defeating one attempt is a different outcome from preserving civilian control over time. Newburgh1783 is retained as military discontent and a threat requiring attempt-inclusion adjudication; it has not been turned into a confirmed executed coup attempt.

### Economic, natural and public-health shocks

The Reinhart/Rogoff source supplies15,190 territorial country-years for70 countries/territories,1800–2016. Its7,802 positive crisis-year/type records are not7,802 separate crises: definitions, durations and concurrent crisis types overlap. A reproducible onset rule identifies303 banking onsets following an observed preceding zero. Response records keep binary-family continuity, named-regime continuity, constitutional first executive exits, physical integrity and economic threshold crossings separate at1/5/10-year horizons.

NOAA’s preserved snapshot contains{gov['hazards']['earthquakes']['imported_records']:,} significant earthquake records,{gov['hazards']['tsunamis_events']['imported_records']:,} tsunami source events and{gov['hazards']['volcanoes']['imported_records']:,} volcanic-event records. Of these,5,267 earthquake,2,555 tsunami and701 volcanic records fall in1775–2025. Older events are retained in premodern tables and2026 records remain raw observations outside the analysis window. Original death, damage, injury and combined-total fields and native cross-hazard links remain intact. Modern geographic country labels have not been projected backward into historical sovereignty. The volcanic API’s all-false native publish field is retained with its unresolved semantics, rather than silently changed or used to discard the catalogue.

Stefański’s original pandemic workbook provides25,245 territorial country-years across33 countries,1252–2016. It contains562 positive mortality/binary records,272 in the modern window. These are country-year observations, not562 independent epidemic outbreaks. Original mortality estimates can be averaged across reported estimates and allocated across multiyear episodes, as the paper documents. Native zero and onset/binary conventions are retained, with no independent historical absence claim added. FamineWatch contributes721 catalogue records,178 overlapping the modern period, with its versioned references, regional data and preliminary-entry labels retained.

### Foreign action and support

The research treats external production of failure and external support for persistence as parallel explanatory variables. The Downes country-year source identifies112 foreign-imposed regime-change target-years over1816–2008. These are not the entire action count in the book or a census of all covert influence. O’Rourke’s covert-operation appendix, declassified prior dossiers and target-country sources remain separate rather than being collapsed into one undifferentiated intervention dummy.

The new action table includes the1778 French alliance and sovereignty guarantee, Prussian intervention in the Dutch Republic in1787, French imposition and Swiss adoption of constitutional arrangements in1798, and US covert political/labor support in Portugal1975–1976. The Portuguese documents distinguish approvals, actual partial spending, reprogramming and proposed new funds; redacted dollar amounts remain redacted unknowns.

US congressional testimony explicitly describes USAID assistance to Serbian opposition coordination, media networks, parallel vote counts and judges in2000. The same testimony describes electoral monitoring, media/party assistance and civic organization in Georgia2003, Ukraine2004 and Kyrgyzstan2005; it states that USAID-trained Ukrainian civic activists helped organize the mass demonstrations. These are preserved agency accounts of implemented activity and claimed contributions. Actor testimony, domestic agency, exact resources and counterfactual causal necessity are coded separately. The unavailable USAID Serbia evaluation PDF is listed as located but unacquired, not cited as if its full contents were read.

### Human costs, rights and recovery

Downes’ civilian-victimization source adds323 belligerent-war records,1823–2003. Victims are attributed to a perpetrating belligerent; they are not automatically deaths within that belligerent’s own population. Annual political killing, torture, physical-integrity and association/freedom records accompany named-regime persistence. A surviving regime with increasing repression is not coded as equivalent to a low-cost constitutional response.

The Civil War dossier retains the2024 full-census research estimate of698,000 war-related excess deaths, with its reported647,439–748,561 bounding interval, separately from the National Park Service’s public-history750,000-dead framing. The study uses census mortality comparisons and explicit author adjustments, rather than an exact military casualty register. Neither figure sums every direct and indirect civilian, military and slavery-related loss. The US revolutionary dossier also records the1779 destruction of more than40 Haudenosaunee villages by US forces: resilience for one institutional order does not remove costs imposed on another population.

GDP-per-capita values imported through V-Dem are Fariss et al. latent-model estimates, with source uncertainty fields preserved. Their return to a pre-onset value is labeled a modeled economic threshold crossing, not observed comprehensive recovery. Banking-source exit, democratic-family retention, named-regime retention and rights outcomes are separate. Restoration records identify99 BMR democratic interruptions with67 later restorations observed; the remaining cases are censored or at an entity-series boundary, not proven never to restore democracy.

### Material and administrative conditions

The expanded context retains source GDP/population models, education and urbanization series and historical state-institution indicators. COW NMCv7 adds17,121 source state-years,1816–2022, with iron/steel output, primary energy use, urban/total population and military resources. Its original per-variable citations, notes, quality and anomaly codes are retained. These measures permit material comparisons without treating a nineteenth-century country as industrial merely because of its calendar period. Production, urbanization, census institutions and military resources measure different dimensions; fiscal/administrative capacity is not inferred wholesale from any one of them.

## 4. Premodern evidence is an independent comparative layer

Daniel S. Smith’s original2025 replication release contains3,015 rulers in156 Eurasian polities,311 dynasties and719 polity-century observations,1000–1799. The pre1775 partition retains **662 domestic depositions**, including98 among same-calendar-year rulers. Dropping all zero-duration spells would erase real removals. Calendar-year precision yields a pre1775 ruler-exposure interval of38,762–44,467 ruler-years; the resulting14.9–17.1 depositions per1,000 ruler-years is a measurement-bound description, not a confidence interval and not a modern country-year coup-rate comparison. Co-ruler years can overlap. The author’s zero-duration-to-one sensitivity is also retained.

Dynastic succession and conquest are recorded separately from polity or civilization extinction. This directly addresses the continuity accounting problem: centuries attributed to a nation or civilization cannot be treated as the uninterrupted life of one ruling house, regime or governing coalition. The source also supports comparisons of succession institutions within monarchical systems, rather than treating all nondemocratic rule as a single unchanging order.

CrisisDB provides169 selected crisis cases in155 polities and13 separate outcome fields, including conquest, civil war, displacement, depopulation, assassination and deposition. Its original0/1/inferred/unknown codes and historical references are preserved. **134 crisis-century intervals lie strictly before1775.** A pre1775 polity founding date is not used to assign a nineteenth-century crisis to the premodern period. Century intervals straddling1775 remain straddling. The selected-crisis sample has no noncrisis risk denominator. A duplicated Qin/Qing note and a contradictory Mamluk crisis-period label are retained as source conflicts.

The comparative dossiers cover Athens, the Roman Republic, the Icelandic Commonwealth, Venice, the English Commonwealth/Protectorate and Haudenosaunee institutions, with Achaemenid and Eurasian dynastic comparators. They distinguish participation, oligarchic exclusions, mixed offices, lawful removals, internal seizures, external defeat, conquest and restoration. Athens411/404 oligarchic installations,403 restoration and later Macedonian interventions are separate events. Venice is not recoded as modern mass democracy, and a disputed confederacy founding date is not supplied as an exact year.

## 5. Narrative framing and relevant prior scholarship

The preserved narrative pilot now has30 purpose-selected passages across archival/public history, government statements, museums, Indigenous institutional accounts and academic/popular scholarship. It includes an explicit civilizational-continuity claim in a Chinese diplomatic speech, Swiss continuity/interruption language, the US Civil War’s national-survival framing, restoration language from Parliament and the Haudenosaunee account of continuing Confederacy legitimacy alongside an imposed elective system. These are examples of different continuity objects; they are not a representative estimate of narrative bias.

The authorized Levitsky–Ziblatt excerpt contains the general claim that democracies are always fragile, and also addresses gradual subversion by elected leaders. The research preserves both. A coup-only result directly tests coup fragility; the wider argument requires the regime, rights, constitutional and other shock evidence assembled here.

Cornell, Møller and Skaaning’s2020 *Democratic Stability in an Age of Crisis* is directly relevant prior work. Its introduction explicitly challenges the common interwar fragility analogy and emphasizes the resilience of long-established democracies with institutionalized parties and civil society. The available publisher preview is preserved; the full book has not been acquired. This scholarship supports the research direction and must be credited. The project’s potential contribution lies in the broader comparative accounting of continuity, shocks, coercion, costs, external action and public framing, not a claim that the established/new-democracy distinction has never been studied.

## 6. What has been checked, and what remains open

The frozen prior ZIP remains byte-identical. Original new source bytes, codebooks, metadata, version differences, source URLs, timestamps and SHA256 hashes are preserved. Each import retains native row/member locators. The WhoGov CSV mirror checks match official Dataverse metadata; CrisisDB member hashes match Dryad’s published file metadata. Source disagreements remain visible, including1,169 contemporary BMR/RoW classification disagreements in the joined source-year records.

One consequential source error is explicit: HRD codes the US1920–1964 regime ending as a nonmilitary coup while citing a Chilean history. The underlying Stata value/code association was checked; the same error in later V-Dem is shared lineage, not corroboration. The primary1964 Civil Rights Act record does not support calling this a coup. The invalid coup code is excluded from adjudicated coup-termination counts while the source record and dates remain unchanged.

Robustness outputs retain native versus adjudicated outcomes, alternate identity links, prior-year classifications, maturity cutoffs5/10/20/30, and a limited same-year foreign-imposed-regime-change exclusion. A within-entity sensitivity restricted to countries that switch between democracy and nondemocracy during a stratum gives a different interwar contrast:66.0 versus64.7 per1,000. That restriction selects regime-changing countries and excludes the stable democratic cohort central to the establishment hypothesis. It is shown openly and is not a causal democratization estimate. Same-year FIRC exclusion likewise does not control the whole history of foreign action or support.

The remaining work is specified in `13_quality_control/open_research_tasks.csv`: early population reconstruction; pre1950 failed-attempt adjudication; historical non-European and authoritarian cabinet/coalition histories; event-date territorial linkage; matched recovery/cost measurement; intervention and support action/resource coverage; representative narrative sampling; matched premodern comparisons; statistical identification; and independent historical review. The86 OMG seizure candidates are a concrete starting queue. None of these tasks is closed by writing a schema or by assigning an earlier year to a later dataset.

The completed calculations establish the descriptive coup and establishment patterns stated above. They do not yet establish a single250-year adjusted causal coefficient, a census of every failed attempt, worldwide cabinet comparisons, or a representative frequency of narrative asymmetry. The source-preserved release is substantial enough to assess the central findings and continue the exact research design without repeating the previous postwar substitution.

## Reading and reproduction

Start with this handoff and `00_project/README.md`. The source registry and bibliography are in `02_source_registry`; native and derived tables are indexed in `dataset_inventory.csv`. Readiness and open tasks are explicit. `scripts/reproduce.py` rebuilds derived layers offline from the frozen originals and logged manual codings. It does not require downloading current replacements. The package manifest and validation report identify what was actually verified. Raw archives are not altered by corrections.
'''
    # Keep ordinary prose typography readable without merging numbers with words.
    findings=reformat(findings)
    (ROOT/'14_outputs/research_handoff.md').write_text(findings)
    (ROOT/'RESEARCH_FINDINGS.md').write_text(findings)
    write_docs()
    print('wrote research handoff',len(findings.split()),'words')

def reformat(s):
    import re
    # Manuscript prose in the template uses adjacent digits to make source values
    # exact; add conventional spaces outside backtick paths and table cells.
    lines=[]
    for line in s.splitlines():
        if not line.startswith('|'):
            pieces=line.split('`')
            for i in range(0,len(pieces),2):
                part=pieces[i]
                part=re.sub(r'(?<=[a-uw-z])(?=\d)', ' ',part)
                part=re.sub(r'(?<=\d)(?=[A-Za-z])',' ',part)
                part=re.sub(r':(?=[A-Za-z0-9])',': ',part)
                part=re.sub(r'(?<=[A-Za-z]),(?=\d)',', ',part)
                part=re.sub(r'(?<=\d),(?=\d{4}\b)',', ',part)
                part=re.sub(r'\b(PIPE|BMR|WhoGov|US)(?=\d)',r'\1 ',part)
                pieces[i]=part
            line='`'.join(pieces)
        lines.append(line)
    return '\n'.join(lines)+'\n'

def write_docs():
    project=ROOT/'00_project'
    (project/'README.md').write_text('''# Expanded historical research release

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
''')
    (project/'PERIODIZATION.md').write_text('''# Periodization

Primary modern population1775–2025 inclusive: M1 1775–1847; M2 1848–1913; M3 1914–1945; M4 1946–1990; M5 1991–2025. Earlier evidence is premodern. Later records in current sources are preserved raw but excluded from this primary window. Source calendars and BCE notation remain explicit; no year-zero duration assumption is added.

Dates in this partition are organizational strata. Industrialization, administrative institutions, education and coercive resources are measured separately. Dataset first years are not research-population start years. An observation starting before1775 can overlap the modern period; an old polity can experience a modern crisis. Partition the event or spell, not the founding date of the current geographic label.
''')
    (project/'CODEBOOK.md').write_text('''# Units, variables and transformation rules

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
''')
    (project/'CONTROLLED_VOCABULARIES.md').write_text('''# Controlled vocabulary

Period: M1,M2,M3,M4,M5,premodern,outside_window,unknown.

Missing fields: `NA_unresolved` is the CSV representation of a normalized missing cell. Older release status strings (`NA_not_available`, `NA_outside_coverage`, `NA_not_applicable`, `NA_not_yet_researched`) remain in the frozen originals. Source-native negative, inferred, unknown or unverified codes remain source-specific, with original codebooks. Missing is never recoded as0. An outside-source-coverage observation creates an open research task rather than redefining the population.

Evidence grades use the controlling specification: ED1 structured systematic data; ED2 systematic event/spell reconstruction; ED3 historically sourced case/event reconstruction; ED4 bounded qualitative/incomplete evidence. A grade describes evidence density, not a calibrated probability, causal validity or independence.

Acquisition: acquired; failed; wrong_format_response_preserved; blocked_response_preserved; wrong_cabinet_content_response_preserved; not_acquired. HTTP200 alone does not establish substantive acquisition. Original response status and later audit are separate columns.

Review: source-read and deterministic checks completed; independent second historical coding not performed. A numeric confidence retained from the prior package is an original researcher judgment, not an estimated probability.
''')
    (project/'DECISION_LOG.md').write_text('''# Decisions and corrections

1. Preserved the original release unchanged, SHA256 aa211225293572bc9787b1acb6ce469cd5c70af58e162f422b35987dfca6f2cc. The new scope contract remains unchanged and governs all strata.
2. Kept source-native classifications and event definitions separate; did not equate governments, regimes, constitutions, nations, dynasties or ruler exits.
3. Added systematic historical PIPE/HRD/OMG, cabinet/coalition, Brecke, financial, disaster, epidemic, material-capacity and premodern ruler/crisis layers. Dataset first years remain explicit in each analytical risk set.
4. Harmonized BMR native529→common530,818→816,342/347→345 only in the explicit identity layer, retaining native identifiers and transition-year overlaps. Added source-unit links Great Colombia99,Central American Union89,East Timor860. No Hungarian imperial component is forced into Austria-Hungary’s independent risk unit. Consecutive ages precede harmonization.
5. QC-PIPE-IND2006: native coups1 preserved; adjudicated0. QC-HRD-US1964: unsupported nonmilitary-coup ending excluded from adjudicated coup counts; native source date and label retained. Shared HRD/V-Dem error is not independent confirmation.
6. Preserved the duplicated Qin/Qing CrisisDB note and contradictory Mamluk century range as open source conflicts. Crisis temporal scope uses the crisis’s own century interval.
7. Retained199 pre1775 zero-duration Smith rulers including98 depositions, rather than dropping short tenures. Retained year-precision exposure bounds and the author’s zero-to-one sensitivity. Premodern ruler-years are not modern country-year exposure.
8. Preserved original P&T/RoW cohort counts. Native PT-* event IDs prevent double-counting hand-coded examples that cite P&T. Established-democracy2450/5/0 and all event counts reproduce; one nondemocratic risk-year boundary remains unresolved.
9. WhoGov CSV official mirrors match Dataverse MD5. Native ids are record identifiers; country/person-name pairs reproduce60348 nonmissing identities, matching the May note while differing from the current README60458 total. This discrepancy and the document versions remain explicit.
10. Recorded failed/blocked acquisitions and HTTP200 challenge responses; no page titled recaptcha or tiny Incapsula response is counted as a substantive paper/archive source.
11. Retained2026 native source records outside the primary2025 cutoff. Did not assign contemporary territorial names to historical sovereign units without evidence. No historical missingness was filled by a postwar value or assumed absence.
12. Added explicit within-entity, definition, maturity and limited FIRC-exclusion sensitivities. These are descriptive; matched causal effects and comprehensive intervention adjustments are not claimed.
13. Preserved Cornell,Møller,Skaaning2020 as directly relevant prior scholarship. Preserved the general fragility wording and the gradual-erosion argument in the authorized Levitsky–Ziblatt excerpt.
14. Independent second coding, representative narrative sampling and the remaining population/event reconstruction are open. Automated checks do not replace them.
''')
    (project/'CHANGELOG.md').write_text('''# Release changes

Expanded the frozen original postwar-focused release under the full1775–2025 specification. Added systematic pre1946 outcomes and contention, actual cabinet and coalition records, long conflict/disaster/epidemic series, foreign-action and support documents, human-cost/recovery components, physical material conditions, and a quantified premodern comparator layer. Preserved original bytes, metadata, codebooks and provenance; corrected supported source errors only in separate adjudication columns. Added reproducible era/maturity comparisons, source disagreement tables, coverage/readiness reports, a bounded narrative pilot and new comparative dossiers. This release is an evidence expansion, not a declaration that all research gates are closed.
''')
    questions='''RQ1 comparative fragility; RQ2 layered government/regime turnover; RQ3 shock absorption; RQ4 visible conflict; RQ5 authoritarian succession; RQ6 continuity accounting; RQ7 externally produced failure; RQ8 externally supported persistence; RQ9 social/institutional costs; RQ10 restoration; RQ11 historical period; RQ12 material/administrative conditions; RQ13 premodern comparisons; RQ14 mechanisms; RQ15 narrative asymmetry.'''
    (project/'RESEARCH_QUESTIONS.md').write_text('# Research questions\n\n'+questions+'\n\nThe full original questions and provisional hypotheses remain in SCOPE_CONTRACT. Current testability and missing evidence are specified in the handoff and open_research_tasks.csv. No provisional hypothesis is treated as a required result.\n')
    (ROOT/'13_quality_control/robustness_plan.md').write_text('''# Robustness performed and remaining

Performed: preceding-year source classification; explicit native identifier reconciliation and conservative same-year-code sensitivity; native versus adjudicated source values; maturity cutoffs5/10/20/30; same-year Downes FIRC exclusion as a limited sensitivity; within-entity/period comparisons among source units observed under both families; source RoW/BMR disagreements; premodern year-precision and zero-duration sensitivity; original postwar result reproduction with boundary differences exposed.

Remaining: matched shocks with severity, region, wealth and state-capacity covariates; chronological external action and support adjustment; competing risks and recurrent events with state/regime/government object distinctions; source-definition and constitutional-continuity sensitivity; censoring and partial identification; representative narrative double coding; matched contemporaneous premodern institutional comparisons. A global250-year causal estimate or comprehensive world attempt denominator has not been estimated. See task-level evidence requirements.
''')
    (ROOT/'13_quality_control/substitution_audit.md').write_text('''# Substitution audit

1. Required period replaced by later period? No.1775–2025 remains the research population, with substantive earlier event families and separate risk-set coverage. The1801–2008 PIPE/BMR joint comparison is explicitly bounded and does not purport to exhaust the population.
2. Core variable represented only by proxy? Actual cabinet/coalition and ruler/dynasty data have been added. Worldwide early cabinet/coalition histories and complete recovery dimensions remain partial. Chief executives, GDP, regime labels or party snapshots are not declared substitutes.
3. Global claim based on regional subset? The new European cabinet and Eurasian premodern layers are labeled regional. They are not used as global denominators. The earliest M1 democratic coup cell is explicitly47 US years.
4. Missing early series left unresearched because a dataset began later? Alternative historical sources, author datasets, archives, original documents and country chronologies were pursued. Residual gaps have a concrete source/search record and assigned next evidence; they remain open.
5. Premodern research reduced to examples or genealogy? No. Ruler, dynasty, polity-century, selected-crisis, conflict, disaster and epidemic records supplement institutional case dossiers and nondemocratic comparators. Incommensurate denominators remain separate.
6. Nominal dates mistaken for substantive coverage? No. Field coverage and units are reported. Early Archigos start dates are retrospective inclusion in a later sample; RoW categories start1900; pre1775 polity dates do not date the crisis. Full census/independent-review gates remain open. Passing a deterministic import check does not close them.
''')

if __name__=='__main__':main()
