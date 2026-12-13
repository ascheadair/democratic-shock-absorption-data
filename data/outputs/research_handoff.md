# Democracy, Conflict, and Continuity: Expanded Historical Research Handoff

Research direction: Asche Adair. Collection, transformations and initial coding: AI.

Research population: 1775–2025, with separate premodern comparisons. Research date: December 12, 2026, America/Chicago. Machine acquisition timestamps are retained in UTC.

**The historical expansion supports the central research argument. Successful coups are markedly less frequent in democratic risk years in every observed modern stratum, and the difference becomes especially large for established democracies. The pattern is present before 1946.** In the interwar comparison, the rates are 5.6 coups per 1,000 years for democracies with at least 20 observed prior democratic years, 45.0 for younger democracies, and 77.6 for nondemocratic years.

This is an expanded evidence release with a documented research queue. It is not a completed worldwide census of every required object and event from 1775 onward. In particular, no global pre 1950 failed-attempt census, worldwide early cabinet/coalition census, representative narrative sample or independent second historical coding has been completed. Those gaps remain assigned research tasks. They do not change the 1775 starting population or convert the earlier period into background material.

## 1. The main quantitative finding now extends into the nineteenth century

The new comparison joins **PIPE 2013 source-native successful-coup counts** to **BMR 4.0 democracy classifications from the preceding calendar year**. Only source-independent political units with known coup counts and known prior classifications enter the risk set. Zero is used only where the source supplies a researched zero. Identity mappings, source sovereignty status and excluded joins remain visible.

Rates below are successful coups per 1,000 eligible risk years. Each cell gives the numerator, denominator and rate. The final historical stratum ends in 2008 for this particular source, while the research population continues through 2025 using separately labeled sources.

| Stratum / observed window | All democratic years: coups / years; rate | Democratic ≥20 years: coups / years; rate | Nondemocratic years: coups / years; rate |
| --- | --- | --- | --- |
| M1: 1801–1847 observed within 1775–1847 target | 0 / 47; 0.0 | 0 / 28; 0.0 | 56 / 496; 112.9 |
| M2: 1848–1913 | 2 / 405; 4.9 | 1 / 212; 4.7 | 157 / 1,852; 84.8 |
| M3: 1914–1945 | 15 / 647; 23.2 | 2 / 358; 5.6 | 81 / 1,044; 77.6 |
| M4: 1946–1990 | 44 / 1,864; 23.6 | 3 / 938; 3.2 | 197 / 3,387; 58.2 |
| M5: 1991–2008 observed within 1991–2025 target | 11 / 1,667; 6.6 | 2 / 738; 2.7 | 34 / 1,414; 24.0 |

Across the observed pre 1946 risk sets, democratic years contain **17 coups in 1099 years**, versus **294 in 3392 nondemocratic years**: 15.5 versus 86.7 per 1,000, a **5.60-fold nondemocratic/democratic rate ratio**. The earlier evidence therefore does not justify treating lower democratic coup incidence as merely a postwar artifact.

The establishment comparison is stronger than treating all democracies as one group. Before 1946, the 20-plus cohort has 3 coups in 598 observed risk years, while younger democratic years have 14 in 501. During 1914–1945 alone, the established cohort has 2/358, compared with 13/289 for the younger cohort and 81/1,044 nondemocratic years. This directly addresses the distinction between a democracy’s initial establishment and its subsequent ability to absorb conflict.

**The earliest quantitative democratic cell is narrow:** all 47 classified democratic risk years in M1 are US years 1801–1847. It is not a worldwide estimate of democratic behavior throughout 1775–1847. Earlier modern political events, wars, disasters, constitutional changes and intervention have been collected separately; their absence from this particular joint risk set has not been recoded as an absence of events.

**These source definitions remain distinct.** PIPE includes successful executive removals by domestic or foreign armed force or its threat; a recorded coup is not automatically the end of a democratic family, state, nation or constitution. BMR’s historical competition/suffrage rule differs from the Regimes of the World categories used in the original postwar table. The BMR 20-plus historical list includes Greece 1909 and 1915 and France 1940 before 1946, and additional postwar cases. Those records are retained for case-level interpretation. They are not deleted to extend the original zero mechanically to a different definition.

The native PIPE India 2006 coup value is preserved, but the adjudicated layer sets it to zero under correction QC-PIPE-IND2006. The native file reports one head spell; the official prime-minister chronology shows continuous Manmohan Singh tenure. This changes the 1991–2008 democratic numerator from 12 to 11 and the 20-plus numerator from 3 to 2. All raw values, locators and the adjudication remain available.

The calculation files are `historical_coup_comparison_adjudicated_and_FIRC_sensitivity.csv`, `historical_maturity_comparison_adjudicated.csv` and their row-level audit. The figure is `historical_coup_rates_by_establishment.png`/`.svg`.

## 2. The original established-democracy zero is preserved and reproduced

The frozen 1950–2025 P&T/RoW-based subset reproduces **5 attempts and 0 successful coups across 2,450 established-democracy risk years** exactly. It also reproduces 54 attempts/23 successes for all democratic-family years and 434/219 for nondemocratic years.

The democratic denominator 4,379 also reproduces under the preceding-year membership/classification clock. The nondemocratic denominator reconstructs as 6,694 rather than the copied 6,695; all coup event counts and the displayed 32.7 per 1,000 rate are unchanged. Requiring an event-year row also to exist in the frozen expanded panel yields 4,378 and 6,692, demonstrating a separate boundary convention. The one-year discrepancy under the principal clock remains open rather than being silently repaired. See `original_postwar_replication_and_reference.csv` and its risk-year audit.

Hand-coded case records that cite P&T are not counted again as new attempts. The successful/failed event catalogue uses the original PT-* identifiers. The distinction prevents Spain 1981 and Ghana 1979/1981 case dossiers from duplicating dataset events.

## 3. What the expanded evidence contains

### Regimes, constitutions, governments and coalitions

The retained original release contains the CCP-derived constitutional chronology and chief-executive spell data. The expansion adds 1,996 source-defined HRD regime spells and current V-Dem named-regime records through 2025, while preserving their shared lineage. Annual V-Dem coverage contains 28,092 observations across 202 source political units, with substantial historical variables from 1789. Annual RoW categories start in 1900; earlier observations are not assigned those categories by backfilling.

Actual cabinet records now supplement chief executives. H-CAB provides 407 cabinets in 20 European democratic systems and 1,239 cabinet-party spell rows, principally 1919–1945 with a 1918 boundary observation and the French extension through 1958. The Who Governs Europe source provides 1,910 identified cabinet starts across 48 country chronologies beginning 1848, plus 1,910 acquired detailed government records and 29,564 portfolio/member rows at this release. Source country coverage and missing details are listed individually; the collection does not become a global cabinet census by virtue of its early date.

WhoGov 4.0 adds 9,495 country-year cabinet snapshots in 177 countries and 272,402 person-position-year records, 1966–2025 plus US 1963–1965. Its CSV bytes match the official Dataverse MD5 values. Native record IDs are not stable person IDs across years. The imported files contain 60,348 nonmissing country/person-name pairs, matching the May update note, while the current README reports 60,458 individuals. That source count discrepancy remains explicit. Annual snapshots do not enumerate all changes between snapshots. HistGov’s planned worldwide 1789–1966 extension was located, but the project states it remains in development.

The source-defined cabinet change rules include changes of prime minister, governing parties or a general election. A cabinet change is not automatically a regime failure; a ministerial reshuffle is not automatically a new cabinet under these definitions. H-CAB and WGEU select democratic systems, so their cabinet counts alone cannot supply a democratic/nondemocratic turnover contrast.

### Contention, violence and attempts

OMGv1 supplies 1,809 opposition campaign phases, 1,463 native campaign IDs and 21,548 researched country-years in 151 stated coverage windows, 1789–2019 with one native phase starting 1787. **381 phases begin before 1900.** These are substantive contention records with demands, tactics, organization and sources, not merely old country labels. Original country coding documents and their references are preserved.

The release’s codebook and downloaded phase files report different totals. The native files are retained unchanged; the count discrepancy is recorded rather than repaired by dropping rows. A86-phase text-based coup/putsch/conspiracy candidate queue is an adjudication aid, not a complete pre 1950 coup-attempt census. Movement phases, failed coups, riots and regime-ending uprisings remain different objects.

Brecke contributes 3,708 conflict records spanning 1400–2000, including 1,723 overlapping 1775 onward. Native nested wars and subepisodes are preserved. Neither their counts nor their estimated deaths are summed as if every row were independent. COW war-participation records, Downes civil-war onset observations and the original organized-violence sources remain available alongside this longer catalogue.

The new modern dossiers include Decembrists 1825, Kapp 1920, Beer Hall 1923 and Japan 1936, alongside the US revolutionary/confederal period, Dutch 1787, Switzerland 1798–1848, the US Civil War, Portugal 1975–1976 and Serbia 2000. Kapp shows a concrete absorption mechanism: civil-service noncooperation and mass labor action helped defeat a coup. Weimar’s later destruction does not retroactively make the 1920 putsch successful. Japan 1936 shows why defeating one attempt is a different outcome from preserving civilian control over time. Newburgh 1783 is retained as military discontent and a threat requiring attempt-inclusion adjudication; it has not been turned into a confirmed executed coup attempt.

### Economic, natural and public-health shocks

The Reinhart/Rogoff source supplies 15,190 territorial country-years for 70 countries/territories, 1800–2016. Its 7,802 positive crisis-year/type records are not 7,802 separate crises: definitions, durations and concurrent crisis types overlap. A reproducible onset rule identifies 303 banking onsets following an observed preceding zero. Response records keep binary-family continuity, named-regime continuity, constitutional first executive exits, physical integrity and economic threshold crossings separate at 1/5/10-year horizons.

NOAA’s preserved snapshot contains 6,698 significant earthquake records, 3,145 tsunami source events and 903 volcanic-event records. Of these, 5,267 earthquake, 2,555 tsunami and 701 volcanic records fall in 1775–2025. Older events are retained in premodern tables and 2026 records remain raw observations outside the analysis window. Original death, damage, injury and combined-total fields and native cross-hazard links remain intact. Modern geographic country labels have not been projected backward into historical sovereignty. The volcanic API’s all-false native publish field is retained with its unresolved semantics, rather than silently changed or used to discard the catalogue.

Stefański’s original pandemic workbook provides 25,245 territorial country-years across 33 countries, 1252–2016. It contains 562 positive mortality/binary records, 272 in the modern window. These are country-year observations, not 562 independent epidemic outbreaks. Original mortality estimates can be averaged across reported estimates and allocated across multiyear episodes, as the paper documents. Native zero and onset/binary conventions are retained, with no independent historical absence claim added. FamineWatch contributes 721 catalogue records, 178 overlapping the modern period, with its versioned references, regional data and preliminary-entry labels retained.

### Foreign action and support

The research treats external production of failure and external support for persistence as parallel explanatory variables. The Downes country-year source identifies 112 foreign-imposed regime-change target-years over 1816–2008. These are not the entire action count in the book or a census of all covert influence. O’Rourke’s covert-operation appendix, declassified prior dossiers and target-country sources remain separate rather than being collapsed into one undifferentiated intervention dummy.

The new action table includes the 1778 French alliance and sovereignty guarantee, Prussian intervention in the Dutch Republic in 1787, French imposition and Swiss adoption of constitutional arrangements in 1798, and US covert political/labor support in Portugal 1975–1976. The Portuguese documents distinguish approvals, actual partial spending, reprogramming and proposed new funds; redacted dollar amounts remain redacted unknowns.

US congressional testimony explicitly describes USAID assistance to Serbian opposition coordination, media networks, parallel vote counts and judges in 2000. The same testimony describes electoral monitoring, media/party assistance and civic organization in Georgia 2003, Ukraine 2004 and Kyrgyzstan 2005; it states that USAID-trained Ukrainian civic activists helped organize the mass demonstrations. These are preserved agency accounts of implemented activity and claimed contributions. Actor testimony, domestic agency, exact resources and counterfactual causal necessity are coded separately. The unavailable USAID Serbia evaluation PDF is listed as located but unacquired, not cited as if its full contents were read.

### Human costs, rights and recovery

Downes’ civilian-victimization source adds 323 belligerent-war records, 1823–2003. Victims are attributed to a perpetrating belligerent; they are not automatically deaths within that belligerent’s own population. Annual political killing, torture, physical-integrity and association/freedom records accompany named-regime persistence. A surviving regime with increasing repression is not coded as equivalent to a low-cost constitutional response.

The Civil War dossier retains the 2024 full-census research estimate of 698,000 war-related excess deaths, with its reported 647,439–748,561 bounding interval, separately from the National Park Service’s public-history 750,000-dead framing. The study uses census mortality comparisons and explicit author adjustments, rather than an exact military casualty register. Neither figure sums every direct and indirect civilian, military and slavery-related loss. The US revolutionary dossier also records the 1779 destruction of more than 40 Haudenosaunee villages by US forces: resilience for one institutional order does not remove costs imposed on another population.

GDP-per-capita values imported through V-Dem are Fariss et al. latent-model estimates, with source uncertainty fields preserved. Their return to a pre-onset value is labeled a modeled economic threshold crossing, not observed comprehensive recovery. Banking-source exit, democratic-family retention, named-regime retention and rights outcomes are separate. Restoration records identify 99 BMR democratic interruptions with 67 later restorations observed; the remaining cases are censored or at an entity-series boundary, not proven never to restore democracy.

### Material and administrative conditions

The expanded context retains source GDP/population models, education and urbanization series and historical state-institution indicators. COW NMCv7 adds 17,121 source state-years, 1816–2022, with iron/steel output, primary energy use, urban/total population and military resources. Its original per-variable citations, notes, quality and anomaly codes are retained. These measures permit material comparisons without treating a nineteenth-century country as industrial merely because of its calendar period. Production, urbanization, census institutions and military resources measure different dimensions; fiscal/administrative capacity is not inferred wholesale from any one of them.

## 4. Premodern evidence is an independent comparative layer

Daniel S. Smith’s original 2025 replication release contains 3,015 rulers in 156 Eurasian polities, 311 dynasties and 719 polity-century observations, 1000–1799. The pre 1775 partition retains **662 domestic depositions**, including 98 among same-calendar-year rulers. Dropping all zero-duration spells would erase real removals. Calendar-year precision yields a pre 1775 ruler-exposure interval of 38,762–44,467 ruler-years; the resulting 14.9–17.1 depositions per 1,000 ruler-years is a measurement-bound description, not a confidence interval and not a modern country-year coup-rate comparison. Co-ruler years can overlap. The author’s zero-duration-to-one sensitivity is also retained.

Dynastic succession and conquest are recorded separately from polity or civilization extinction. This directly addresses the continuity accounting problem: centuries attributed to a nation or civilization cannot be treated as the uninterrupted life of one ruling house, regime or governing coalition. The source also supports comparisons of succession institutions within monarchical systems, rather than treating all nondemocratic rule as a single unchanging order.

CrisisDB provides 169 selected crisis cases in 155 polities and 13 separate outcome fields, including conquest, civil war, displacement, depopulation, assassination and deposition. Its original 0/1/inferred/unknown codes and historical references are preserved. **134 crisis-century intervals lie strictly before 1775.** A pre 1775 polity founding date is not used to assign a nineteenth-century crisis to the premodern period. Century intervals straddling 1775 remain straddling. The selected-crisis sample has no noncrisis risk denominator. A duplicated Qin/Qing note and a contradictory Mamluk crisis-period label are retained as source conflicts.

The comparative dossiers cover Athens, the Roman Republic, the Icelandic Commonwealth, Venice, the English Commonwealth/Protectorate and Haudenosaunee institutions, with Achaemenid and Eurasian dynastic comparators. They distinguish participation, oligarchic exclusions, mixed offices, lawful removals, internal seizures, external defeat, conquest and restoration. Athens 411/404 oligarchic installations, 403 restoration and later Macedonian interventions are separate events. Venice is not recoded as modern mass democracy, and a disputed confederacy founding date is not supplied as an exact year.

## 5. Narrative framing and relevant prior scholarship

The preserved narrative pilot now has 30 purpose-selected passages across archival/public history, government statements, museums, Indigenous institutional accounts and academic/popular scholarship. It includes an explicit civilizational-continuity claim in a Chinese diplomatic speech, Swiss continuity/interruption language, the US Civil War’s national-survival framing, restoration language from Parliament and the Haudenosaunee account of continuing Confederacy legitimacy alongside an imposed elective system. These are examples of different continuity objects; they are not a representative estimate of narrative bias.

The authorized Levitsky–Ziblatt excerpt contains the general claim that democracies are always fragile, and also addresses gradual subversion by elected leaders. The research preserves both. A coup-only result directly tests coup fragility; the wider argument requires the regime, rights, constitutional and other shock evidence assembled here.

Cornell, Møller and Skaaning’s 2020 *Democratic Stability in an Age of Crisis* is directly relevant prior work. Its introduction explicitly challenges the common interwar fragility analogy and emphasizes the resilience of long-established democracies with institutionalized parties and civil society. The available publisher preview is preserved; the full book has not been acquired. This scholarship supports the research direction and must be credited. The project’s potential contribution lies in the broader comparative accounting of continuity, shocks, coercion, costs, external action and public framing, not a claim that the established/new-democracy distinction has never been studied.

## 6. What has been checked, and what remains open

The frozen prior ZIP remains byte-identical. Original new source bytes, codebooks, metadata, version differences, source URLs, timestamps and SHA256 hashes are preserved. Each import retains native row/member locators. The WhoGov CSV mirror checks match official Dataverse metadata; CrisisDB member hashes match Dryad’s published file metadata. Source disagreements remain visible, including 1,169 contemporary BMR/RoW classification disagreements in the joined source-year records.

One consequential source error is explicit: HRD codes the US 1920–1964 regime ending as a nonmilitary coup while citing a Chilean history. The underlying Stata value/code association was checked; the same error in later V-Dem is shared lineage, not corroboration. The primary 1964 Civil Rights Act record does not support calling this a coup. The invalid coup code is excluded from adjudicated coup-termination counts while the source record and dates remain unchanged.

Robustness outputs retain native versus adjudicated outcomes, alternate identity links, prior-year classifications, maturity cutoffs 5/10/20/30, and a limited same-year foreign-imposed-regime-change exclusion. A within-entity sensitivity restricted to countries that switch between democracy and nondemocracy during a stratum gives a different interwar contrast: 66.0 versus 64.7 per 1,000. That restriction selects regime-changing countries and excludes the stable democratic cohort central to the establishment hypothesis. It is shown openly and is not a causal democratization estimate. Same-year FIRC exclusion likewise does not control the whole history of foreign action or support.

The remaining work is specified in `13_quality_control/open_research_tasks.csv`: early population reconstruction; pre 1950 failed-attempt adjudication; historical non-European and authoritarian cabinet/coalition histories; event-date territorial linkage; matched recovery/cost measurement; intervention and support action/resource coverage; representative narrative sampling; matched premodern comparisons; statistical identification; and independent historical review. The 86 OMG seizure candidates are a concrete starting queue. None of these tasks is closed by writing a schema or by assigning an earlier year to a later dataset.

The completed calculations establish the descriptive coup and establishment patterns stated above. They do not yet establish a single 250-year adjusted causal coefficient, a census of every failed attempt, worldwide cabinet comparisons, or a representative frequency of narrative asymmetry. The source-preserved release is substantial enough to assess the central findings and continue the exact research design without repeating the previous postwar substitution.

## Reading and reproduction

Start with this handoff and `00_project/README.md`. The source registry and bibliography are in `02_source_registry`; native and derived tables are indexed in `dataset_inventory.csv`. Readiness and open tasks are explicit. `scripts/reproduce.py` rebuilds derived layers offline from the frozen originals and logged manual codings. It does not require downloading current replacements. The package manifest and validation report identify what was actually verified. Raw archives are not altered by corrections.
