"""Action-level foreign involvement and a deliberately bounded narrative pilot."""
from pathlib import Path
import json,re
import pandas as pd
from build_historical_layers import ROOT,save,era
from analyze_historical_cohorts import read

def interventions():
    rows=[
      ('I-US-FRA1778','US1775_89','1778-02-06',1778,'France','United States revolutionary confederation','overt','military_alliance_and_sovereignty_guarantee','signed_treaty',
       'support independence against Britain','N-FRANCE-US1778','Articles2,8,11','treaty promise; material disbursement and battlefield contribution are separate observations','ED2'),
      ('I-NLD-PRU1787','NLD1787','1787-09',1787,'Prussia','Dutch Republic','overt','military_intervention_and_political_reversal','military_action_reported',
       'restore stadtholder position against Patriots','N-DUTCH-1787','Rijksmuseum catalogue explanation','institutional catalogue; local military agency and regime boundary need fuller reconstruction','ED3'),
      ('I-CHE-FRA1798','CHE1798_1848','1798-03-28',1798,'France','Old Swiss Confederacy / Helvetic Republic','overt','military_intervention_and_constitution_imposition','imposed_framework_then_adoption',
       'establish Helvetic constitutional arrangement','N-SWISS1798','Helvetic Republic section','28March French declaration and12April cantonal adoption are separate acts','ED3'),
      ('I-PRT-CIA1975','PRT1975_76','1975-08',1975,'US executive / CIA / Ambassador Carlucci','Portugal','covert','political_party_and_labor_support','authorized_and_partly_spent',
       'support moderates and resist Communist/radical consolidation','N-PRT75-CA','FRUS document168, opening paragraph and recommendations','document distinguishes approved total, small spent portion, reprogramming, proposed new funding; amounts redacted','ED2'),
      ('I-PRT-CIA1976','PRT1975_76','1976',1976,'US executive / CIA / Operations Advisory Group','Portugal','covert','continuing_political_and_labor_support','ongoing_program_and_reprogramming_proposal',
       'consolidate pro-Western democratic orientation and selected labor organizations','N-PRT76-CA','FRUS document172, opening and proposed uses','positive electoral contribution is US officials own assessment, not an independently identified causal effect','ED2'),
      ('I-SRB-USAID2000','SRB2000','2000',2000,'USAID / NDI / IRI / donors','Serbia','overt','opposition_coordination_media_monitoring_judicial_support','agency_reports_implemented_support',
       'support opposition to Milosevic and resist election manipulation','N-CONG-AID','Drew Luten testimony, Serbia(2000) paragraph','source explicitly describes candidate coordination, ANEM media, parallel counts and judges; agency testimony is evidence of program activity and claimed contribution','ED2'),
      ('I-GEO-USAID2003','GEO2003','2003',2003,'USAID / ISFED / civil-society recipients','Georgia','overt','electoral_monitoring_media_party_support','agency_reports_implemented_support',
       'detect election manipulation and strengthen political participation','N-CONG-AID','Drew Luten testimony, Georgia(2003) paragraph','protests and domestic opposition remain separate actors; no exclusive foreign authorship inferred','ED2'),
      ('I-UKR-USAID2004','UKR2004','2004',2004,'USAID / recipient monitors and civic organizations','Ukraine','overt','electoral_monitoring_civic_activist_training_and_demonstration_organizing','agency_reports_implemented_support',
       'support credible electoral process','N-CONG-AID','Drew Luten testimony, Ukraine(2004) paragraph','testimony explicitly says USAID-trained activists helped organize the mass demonstrations leading to the Orange Revolution; exact flow amounts not quantified here','ED2'),
      ('I-KGZ-USAID2005','KGZ2005','2005-02',2005,'USAID / election monitors','Kyrgyzstan','overt','electoral_monitoring_exit_poll_parallel_count_training','agency_reports_implemented_support',
       'increase electoral oversight and prevent multiple voting','N-CONG-AID','Drew Luten testimony, Kyrgyzstan(2005) paragraph','listed electoral activities do not themselves establish command of subsequent protests','ED2')]
    cols=['intervention_id','case_id','start_date_source','event_year','intervening_actors','target_source_entity','overt_covert_or_mixed',
       'action_type','action_status','documented_objective','source_ids','exact_locator','evidence_limit','evidence_grade']
    d=pd.DataFrame(rows,columns=cols);d['period']=d.event_year.map(era);d['independent_second_coding']=0
    d['funding_amount']='NA_unresolved';d['causal_necessity_established']=0
    save(d,'07_interventions/manual_historical_intervention_and_support_actions.csv')
    q=d[['intervention_id','event_year','source_ids','exact_locator','funding_amount','action_status','evidence_limit']].copy()
    q['amount_status']=q.intervention_id.map(lambda x:'redacted; approved-versus-spent distinction retained' if 'PRT' in x else 'not quantified in this coding')
    save(q,'07_interventions/manual_resources_and_authorization_status.csv')

CONFIG=[
 ('N-LEV-ZIB-EXCERPT','How_Democracies_Die_authorized_excerpt','contemporary_democratic_framing','popular_academic_excerpt','we know democracies are always fragile',
  'democracy','fragility_generalization','Authors explicitly generalize fragility; the same excerpt also analyzes gradual elected-executive erosion, which a coup-only test cannot exhaust.'),
 ('N-CORNELL2020-PREVIEW','Cornell_Moller_Skaaning2020_preview','interwar_establishment_counterargument','academic_book_preview','the striking resilience of the older interwar democracies',
  'established_democratic_regime','resilience_and_establishment','Preview introduction pp1–6 challenges the interwar analogy and distinguishes older democracies from newly established systems.'),
 ('N-CHINA-CONTINUITY','China_Civilization_Continuity2023','civilizational_continuity','government_diplomatic_speech','stretched uninterrupted for over 5,000 years',
  'civilization','continuity_generalization','Speech attributes continuity to civilization. It supplies no evidence of a single unchanged dynasty, constitution, government or sovereign state.'),
 ('N-US-CW-NARRATIVE','NPS_CivilWar_framing','national_continuity_after_war','government_public_history','1 nation saved',
  'nation','national_survival_despite_mass_death','Page juxtaposes emancipation, deaths and national survival; it does not demonstrate that the government, regime and social outcomes share one survival clock.'),
 ('N-SWISS1798','Switzerland1798_1848','state_and_constitution_reconstruction','government_archive','phases of continuity, but also of interruption',
  'historical_country_and_constitutions','explicit_layered_continuity','Archive labels1798–1848 Swiss history while separately describing imposed and adopted constitutions, Mediation, confederation and federalization.'),
 ('N-HAUD-CREATION','Haudenosaunee_creation','confederacy_continuity_under_competing_institutions','indigenous_government_account','an elective system was established in 1924',
  'confederacy_and_representative_tradition','institutional_continuity_despite_external_replacement','Official account asserts continuing Confederacy legitimacy while acknowledging an imposed elective system. Founding dates remain contested and are not fixed here.'),
 ('N-UK-RESTORE','UK_restoration_chronology','monarchy_restoration','parliamentary_public_history','The monarchy was restored',
  'monarchy_and_parliament','restoration_explicitly_named','Institutional narrative explicitly names restoration after the Commonwealth/Protectorate; uninterrupted government continuity is not inferred.'),
 ('N-KAPP-STRIKE','Germany_GeneralStrike1920','conflict_as_defense','national_history_museum','Generalstreik',
  'democratic_constitutional_order','contention_resists_coup','A strike can help defeat an attempted overthrow. Presence of disruption alone therefore cannot be coded as democratic regime failure.'),
 ('N-CONG-AID','Congress_AidEurope_Serbia','external_contribution_disclosed','government_hearing_testimony','instrumental in supporting the democratic opposition',
  'foreign_program_and_domestic_opposition','agency_claims_transition_contribution','USAID testimony describes support to opposition coordination, media, counts and judges. It is an actor account, not independent proof of causal necessity.')
]

def narrative():
    base=ROOT/'prior_release/10_narrative_corpus'
    sources=read('prior_release/10_narrative_corpus/narrative_sources.csv');passages=read('prior_release/10_narrative_corpus/narrative_passages.csv');coding=read('prior_release/10_narrative_corpus/narrative_coding.csv')
    ss=[];pp=[];cc=[]
    for i,(sid,stem,case,genre,excerpt,level,frame,interpretation) in enumerate(CONFIG,1):
        path=ROOT/'01_raw_sources/readable_text'/(stem+'.txt');body=path.read_text()
        folded=' '.join(body.split()).casefold();e=' '.join(excerpt.split()).casefold()
        if e not in folded:raise AssertionError('excerpt not located: '+sid+' '+excerpt)
        line=next((j for j,l in enumerate(body.splitlines(),1) if e in ' '.join(l.split()).casefold()),None)
        ns='NS-HIST-'+str(i).zfill(3);pid='NP-HIST-'+str(i).zfill(3)
        locator='derived text line '+str(line) if line else 'quoted phrase in preserved text; PDF line-wrap crosses lines'
        ss.append(dict(narrative_source_id=ns,source_id=sid,case_id=case,source_identity=stem,audience='varies; source genre recorded',
            publication_type=genre,publication_date='see source registry',sampling_stratum='purposive historical and conceptual contrast',outlet='issuing institution in source registry',
            inclusion_rule='directly articulates a continuity or fragility claim, or a mechanism relevant to interpreting conflict',notes='pilot; no representative frequency claim'))
        pp.append(dict(passage_id=pid,narrative_source_id=ns,case_id=case,transition_id='not_applicable',exact_locator=locator,
            short_excerpt=excerpt,paraphrase=interpretation,original_language='German' if sid=='N-KAPP-STRIKE' else 'English',
            notes='derived readable text '+str(path.relative_to(ROOT))+'; original bytes separately preserved'))
        cc.append(dict(narrative_code_id='NC-HIST-'+str(i).zfill(3),passage_id=pid,regime_family='not inferred from narrative label',
            transition_direction='varies_or_not_applicable',frame_word=frame,voice='source statement; researcher interpretation separated in paraphrase',
            actor_assigned_responsibility='see passage and source',foreign_intervention_mentioned=1 if sid=='N-CONG-AID' else 'not_coded',
            attributed_to_democracy=1 if sid=='N-LEV-ZIB-EXCERPT' else 'not_automatically_inferred',continuity_level=level,
            authoritarian_replacement_distinct='not_inferred',restoration_as_continuity=1 if sid=='N-UK-RESTORE' else 'not_coded',
            confidence='not a calibrated probability',coding_notes='single analyst coding; independent review pending; narrow passage only'))
    save(pd.concat([sources,pd.DataFrame(ss)],ignore_index=True),'11_narrative_corpus/narrative_sources.csv')
    save(pd.concat([passages,pd.DataFrame(pp)],ignore_index=True),'11_narrative_corpus/narrative_passages.csv')
    save(pd.concat([coding,pd.DataFrame(cc)],ignore_index=True),'11_narrative_corpus/narrative_coding.csv')
    (ROOT/'11_narrative_corpus/README.md').write_text('# Narrative corpus pilot\n\n30 purpose-selected passages:21 retained from the frozen release and9 new historically and conceptually varied passages. The new short quotations were checked against preserved readable source texts. Their coding applies to the selected passage, not the entire source.\n\nThis corpus demonstrates identifiable differences in continuity objects and framing. It does not estimate the prevalence of bias in textbooks, scholarship, journalism or public discussion. No independent second coder has been used. A representative stratified sampling frame, double coding and adjudication remain required for that claim. The authorized Levitsky–Ziblatt excerpt includes both a general fragility statement and an account of gradual executive erosion; preserve both when formulating the paper’s target.\n')
    return len(sources)+len(ss)

if __name__=='__main__':
    interventions();print('narrative passages',narrative())
