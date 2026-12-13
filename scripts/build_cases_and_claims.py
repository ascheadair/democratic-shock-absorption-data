"""Publish reviewable manual codings alongside, never inside, native data."""
import json,re
from pathlib import Path
import pandas as pd
from build_historical_layers import ROOT,era,save

# These are event records. Case windows in the JSON are not counted as events.
EVENTS=[
 ('E-US-DECL1776','US1775_89',1776,'1776-07-04',None,'day','independence_claim','N-US-DECLARATION','Declaration concluding paragraph','state formation claim; not yet British recognition'),
 ('E-US-ART1777','US1775_89',1777,'1777-11-15',None,'day','constitution_adopted','N-US-ARTICLES','Articles exhibit adoption date','adoption differs from1781 effective ratification'),
 ('E-US-ALLIANCE1778','US1775_89',1778,'1778-02-06',None,'day','external_support_treaty','N-FRANCE-US1778','Treaty articles2,8,11','military alliance and sovereignty guarantee; not quantified disbursement'),
 ('E-US-ART1781','US1775_89',1781,'1781-03-01',None,'day','constitutional_framework_effective','N-US-ARTICLES','ratification chronology','confederation constitutional event'),
 ('E-US-NEWBURGH1783','US1775_89',1783,'1783-03-15',None,'day','military_discontent_and_threat','N-NEWBURGH|N-NEWBURGH-PRIMARY','15 March address and timeline','coup-attempt classification unresolved; not counted as an observed overt coup attempt'),
 ('E-US-PARIS1783','US1775_89',1783,'1783-09-03',None,'day','external_recognition','N-US-PARIS1783','Treaty article1','recognition and territorial claims differ from founding of a national executive'),
 ('E-US-RESIGN1783','US1775_89',1783,'1783-12-23',None,'day','military_commission_surrender','N-WASHINGTON-RESIGN','resignation speech','not a president or national head-of-government turnover'),
 ('E-US-SHAYS1786','US1775_89',1786,'1786','1787','year_interval','subnational_rebellion','N-SHAYS','Road to Constitution exhibit','Massachusetts target retained; no automatic national coup classification'),
 ('E-US-CONST1787','US1775_89',1787,'1787-09-17',None,'day','constitution_signed','N-US-CONSTITUTION','Constitution signature section','signed1787; governing framework became effective1789'),
 ('E-GBR-GORDON1780','GBR1780',1780,'1780',None,'year','religious_riot_and_repression','N-GORDON1780','Parliament proclamation exhibit','mixed monarchy; not contemporary mass democracy'),
 ('E-NLD-1787','NLD1787',1787,'1787-09',None,'month','foreign_intervention_and_internal_reversal','N-DUTCH-1787','Rijksmuseum print catalogue','foreign military contribution explicit; exact regime boundary under review'),
 ('E-CHE-1798-FR','CHE1798_1848',1798,'1798-03-28',None,'day','foreign_constitution_imposition','N-SWISS1798','Helvetic Republic section','binding declaration by French representative'),
 ('E-CHE-1798-ADOPT','CHE1798_1848',1798,'1798-04-12',None,'day','constitution_adopted','N-SWISS1798','Helvetic Republic section','cantonal representatives adoption separate from French declaration'),
 ('E-CHE-1803','CHE1798_1848',1803,'1803-02-19',None,'day','constitutional_mediation','N-SWISS1798','Mediation section','Napoleonic and cantonal institutional reconstruction'),
 ('E-CHE-1815','CHE1798_1848',1815,'1815-08-07',None,'day','confederal_framework','N-SWISS1798','Tagsatzung section','confederation and external recognition; suffrage outcomes separate'),
 ('E-CHE-1847','CHE1798_1848',1847,'1847',None,'year','civil_war','N-SWISS1798','Sonderbund paragraph','foreign support and internal factional conflict recorded'),
 ('E-CHE-1848','CHE1798_1848',1848,'1848',None,'year','federal_constitution','N-SWISS1798|S-CCP','Federal Constitution reference','not simply routine cabinet replacement'),
 ('E-RUS-DEC1825','RUS1825',1825,'1825-12-26',None,'day_Gregorian','failed_armed_coup_candidate','N-DEC1825','Decembrist revolt account','native14 December Julian; elites/armed officers; coup-versus-revolt rule reviewable'),
 ('E-DEU-KAPP1920','DEU1920',1920,'1920-03-13','1920-03-17','day_interval','failed_coup_attempt','N-KAPP1920|N-KAPP-STRIKE','Bundesarchiv and DHM accounts','bureaucratic noncooperation and general strike contributed to defeat'),
 ('E-DEU-BEER1923','DEU1923',1923,'1923-11-08','1923-11-09','day_interval','failed_coup_attempt','N-BEER1923','Beer Hall Putsch account','Bavarian initial target and wider objective retained; national inclusion adjudication required'),
 ('E-JPN-FEB1936','JPN1936',1936,'1936-02-26',None,'day','failed_coup_attempt','N-JAPAN1936','NDL4-7','failed attempt does not imply restored civilian supremacy'),
 ('E-ATH-411','ATH508_322',-411,'411BCE',None,'year_BCE','oligarchic_seizure','N-ARISTOTLE','Constitution of Athenians29–33','Four Hundred; Five Thousand intermediate constitution kept distinct'),
 ('E-ATH-404','ATH508_322',-404,'404BCE',None,'year_BCE','oligarchic_installation_after_defeat','N-ARISTOTLE','Constitution34–38','Thirty; domestic actors and Spartan military role'),
 ('E-ATH-403','ATH508_322',-403,'403BCE',None,'year_BCE','democratic_restoration','N-ARISTOTLE','Constitution39–41','amnesty, public debt settlement and civic exclusion separately recorded'),
 ('E-ATH-322','ATH508_322',-322,'322BCE',None,'year_BCE','foreign_imposed_franchise_restriction','N-ATHENS-322','lecture322 discussion and references','regency/army rule; no assumption the Macedonian regent was a king'),
 ('E-ATH-307','ATH508_322',-307,'307BCE',None,'year_BCE','restoration_with_foreign_force','N-ATHENS-307','Plutarch Demetrius8–10','restoration and external military dependence both recorded'),
 ('E-ENG-1649','ENG1649_1660',1649,'1649',None,'year','monarchy_to_commonwealth','N-UK-CIVIL','1649 chronology','execution, kingship and constitutional order are separate dimensions'),
 ('E-ENG-1653','ENG1649_1660',1653,'1653-12',None,'month','protectorate_constitution','N-UK-CIVIL','Instrument of Government chronology','named constitutional order; army role explicit'),
 ('E-ENG-1659','ENG1649_1660',1659,'1659-05',None,'month','forced_resignation_and_regime_change','N-UK-PROTECT','Richard Cromwell resignation paragraph','subsequent short regimes not erased by later Restoration'),
 ('E-ENG-1660','ENG1649_1660',1660,'1660-05',None,'month','monarchy_restoration','N-UK-PROTECT|N-UK-RESTORE','Convention and return of CharlesII','historical community continuity not unchanged regime'),
 ('E-HAUD-1779','HAUD_CONFEDERACY',1779,'1779',None,'year','external_destruction_and_displacement','N-HAUD1779','Clinton–Sullivan campaign','perpetrator US forces; more than40 villages reported destroyed'),
 ('E-VEN-1797','VENICE_REPUBLIC',1797,'1797',None,'year','republic_termination_under_external_force','N-VENICE','Doge Manin final paragraph','continued city identity is not republican restoration'),
 ('E-ICEL-1262','ICELAND_COMMONWEALTH',1262,'1262','1264','year_interval','submission_to_foreign_monarchy','N-ICELAND|N-ALTHING-OLDER','Commonwealth and Old Covenant sections','loss of independent political order differs from continued assembly institution')
]

def main():
    inp=json.loads((ROOT/'00_project/manual_research_codings.json').read_text());cases=inp['cases']
    targets=json.loads((ROOT/'00_project/acquisition_targets.json').read_text())
    urls={x['source_id']:x['url'] for x in targets}
    old=pd.read_csv(ROOT/'prior_release/02_source_registry/sources.csv',keep_default_na=False)
    urls.update(dict(zip(old.source_id,old.stable_url)))
    rows=[]
    for c in cases:
        prem='premodern' in c['era']
        path=ROOT/'12_case_dossiers'/('premodern_cases' if prem else 'modern_cases')/(c['case_id']+'.md')
        path.parent.mkdir(parents=True,exist_ok=True)
        body=[f"# {c['entity']}",f"Case: `{c['case_id']}`. Source-bounded research profile; single-analyst coding, awaiting independent review."]
        for key,label in [('institutional_form','Institutions'),('government_regime_state_distinction','Objects of change'),
            ('shocks','Shocks'),('intervention','External involvement'),('recovery','Recovery and restoration'),
            ('costs','Human and institutional costs'),('material_context','Material context'),('continuity_rule','Continuity rule'),
            ('comparators','Comparators'),('date_uncertainty','Dates'),('unresolved','Unresolved evidence')]:
            if c.get(key):body.append('**'+label+'.** '+c[key])
        body.append('**Source locators.** '+c['locators'])
        body.append('**Sources.** '+'; '.join('['+s+']('+urls.get(s,'#')+')' for s in c['source_ids']))
        path.write_text('\n\n'.join(body)+'\n')
        x={**c,'source_ids':'|'.join(c['source_ids']),'dossier_path':str(path.relative_to(ROOT))};rows.append(x)
    df=pd.DataFrame(rows);save(df,'12_case_dossiers/CASE_INDEX.csv')
    save(df[df.era.str.contains('premodern')],'10_premodern/premodern_comparative_profiles.csv')
    save(df[df.era.str.contains('premodern')][['case_id','entity','institutional_form','start_year','end_year','date_uncertainty','source_ids']],
         '10_premodern/premodern_entities.csv')
    # Original source-defined ruler/dynasty histories remain separate tables.
    events=pd.DataFrame(EVENTS,columns=['event_id','case_id','event_year','start_date_source','end_date_source','date_precision',
        'event_type','source_ids','exact_locator','coding_note'])
    events['period']=events.event_year.map(era);events['evidence_grade']='ED3'
    events['independently_second_coded']=0
    save(events,'06_shocks/manual_historical_event_records.csv')
    save(events[events.event_type.str.contains('coup|seizure|resignation|commission|installation')],
         '05_governments_leaders/manual_succession_and_seizure_records.csv')
    save(events[events.period.eq('premodern')],'10_premodern/manual_premodern_events.csv')
    save(events[events.event_type.str.contains('constit|framework|monarchy|protectorate|restoration')],
         '04_regimes_constitutions/manual_constitution_regime_and_restoration_events.csv')
    save(pd.DataFrame(inp['adjudications']).assign(corroborating_source_ids=lambda d:d.corroborating_source_ids.map('|'.join)),
         '13_quality_control/manual_adjudication_register.csv')
    claims=[]
    for c in cases:
        for field in ['government_regime_state_distinction','shocks','intervention','recovery','costs','material_context']:
            claims.append(dict(claim_id='CL-'+c['case_id']+'-'+field,case_id=c['case_id'],claim_type=field,
                claim_text=c[field],source_ids='|'.join(c['source_ids']),exact_locator=c['locators'],
                evidence_grade=c['evidence_grade'],verification_status='source_read_and_coded; independent_second_coding_pending',
                interpretation_flag=int(field in ['government_regime_state_distinction','recovery','material_context']),
                raw_record='00_project/manual_research_codings.json'))
    save(pd.DataFrame(claims),'02_source_registry/manual_claims.csv')
    # Candidate generation is a retrieval aid, never an inferred census of attempts.
    omg=pd.read_csv(ROOT/'06_shocks/omg_native_campaign_phases.csv',na_values=['NA_unresolved'],low_memory=False)
    text=omg[['campaign_name','notes','coding_note']].fillna('').astype(str).agg(' '.join,axis=1)
    candidates=omg[text.str.contains(r'coup|putsch|pronunci|conspir|usurp',case=False,regex=True)].copy()
    candidates['candidate_status']='source-linked historical seizure candidate; attempted/successful/plot/other requires individual adjudication'
    save(candidates,'13_quality_control/omg_historical_coup_candidate_queue.csv')
    print('case profiles',len(df),'event records',len(events),'source-linked claims',len(claims),'OMG seizure candidates',len(candidates))

if __name__=='__main__':main()
