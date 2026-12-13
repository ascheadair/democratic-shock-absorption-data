"""Build the auditable registry, coverage reports and research handoff.

This script describes the evidence actually present. It never manufactures a
complete population or a second coder to satisfy a completion gate.
"""
from pathlib import Path
import csv,hashlib,io,json,re,sys,zipfile,xml.etree.ElementTree as ET
from datetime import datetime,timezone
import numpy as np
import pandas as pd
from build_historical_layers import ROOT,save,era
from analyze_historical_cohorts import read

CATALOGUE=[
 ('regimes','14_outputs/vdem_historical_multidomain_year.csv','country_id','year','source political-unit year; variable-specific coverage','1789–2025;202 units; annual regime categories only1900 onward'),
 ('regimes','04_regimes_constitutions/hrd2023_named_regime_spells.csv','country_id','start_date','source-defined named regime spell','source annual sample1789–2014; some dates earlier/later; source-specific censorship'),
 ('regimes','04_regimes_constitutions/vdem_named_regime_spells.csv','country_id','start_date','annual-sampled named regime spell','1789–2025; short within-year regimes may be omitted; shares HRD lineage'),
 ('constitutions','14_outputs/prior_historical_layers/constitutional_events.csv','entity_id','event_date','constitutional event','retained CCP-derived chronology, not all events are democratic failures'),
 ('government','05_governments_leaders/pipe_native_political_events_year.csv','country','year','PIPE political-unit year','1789–2008; native sovereignty statuses preserved'),
 ('government','05_governments_leaders/hcab_native_cabinet_spells.csv','country','date_in','cabinet spell','20 European democratic systems;1918 boundary through1958 France extension'),
 ('government','05_governments_leaders/wgeu_country_cabinet_start_chronologies.csv','country_native_code','start_date_source','source cabinet start','48 European historical democratic chronologies,1848 onward; not global census'),
 ('government','05_governments_leaders/wgeu_native_government_spells.csv','country','start_date_source','source cabinet spell','detailed dates and portfolios; native country series have different coverage and exclusions'),
 ('coalition','05_governments_leaders/wgeu_native_cabinet_members_and_parties.csv','country',None,'cabinet member/portfolio listing','linked to government spell; no unreported reshuffle dates inferred'),
 ('government','05_governments_leaders/whogov_country_year_cabinet_snapshots.csv','country_isocode','year','annual cabinet snapshot','177 countries,1966–2025 plus USA1963–1965; not full within-year turnover census'),
 ('coalition','05_governments_leaders/whogov_native_person_position_year.csv','country_isocode','year','person-position snapshot','names standardized by source; native id is record id, not stable cross-year person id'),
 ('leaders','14_outputs/prior_historical_layers/leader_spells.csv','entity_id','start_date','Archigos chief-executive spell','source2.9 sample1875–2004; some included leaders entered before1875'),
 ('leaders','05_governments_leaders/downes_native_leader_spells.csv',None,None,'native Downes leader spell','1840–2004 native records; no cabinet/coalition substitution'),
 ('coups','14_outputs/pipe_coup_classification_outcomes_and_intervention_audit.csv','country','year','political-unit year with risk-set flags','broad successful-coup definition; native and adjudicated outcomes separate; BMR prior-year democracy'),
 ('coups','05_governments_leaders/hrd2023_regime_termination_events.csv','country_id','event_year','named regime ending','termination mode, not complete attempts census; known US1964 error separately flagged'),
 ('coups','05_governments_leaders/vdem16_native_named_regime_termination_events.csv','country_id','event_year','annual-sampled named regime ending','extends named source chronology through2025; not independent of HRD'),
 ('contention','06_shocks/omg_native_campaign_phases.csv','country_id',None,'opposition campaign phase','native1787 start boundary; intended1789–2019 coverage; phases not independent countries or shocks'),
 ('contention','06_shocks/omg_native_researched_country_year.csv','country_id','year','explicitly researched source country-year','21,548 country-years in151 author coverage windows; zeros only within stated coverage'),
 ('wars','14_outputs/prior_historical_layers/historical_war_participation.csv','entity_id','first_participation_start','war participation','COW war types1816 onward; participation counts not number of unique wars'),
 ('wars','06_shocks/brecke_native_conflicts.csv',None,'StartYear','catalogued conflict','1400–2000; nested conflicts/episodes possible; source warns unfinished catalogue'),
 ('economy','06_shocks/reinhart_native_crisis_year.csv','CC3','year','territorial country-year','70 source countries/territories,1800–2016; source crisis measures overlap'),
 ('economy','08_costs_recovery/banking_onset_response_records.csv','CC3','year','banking onset response components','303 onsets after observed zero; named regime/family/economic/rights outcomes separate'),
 ('disaster','06_shocks/noaa_earthquakes_native_events.csv',None,'year','significant earthquake record','2150BCE–2026 raw snapshot; analysis window1775–2025; country is geographic label'),
 ('disaster','06_shocks/noaa_volcanoes_native_events.csv',None,'year','volcanic event record','4360BCE–2026 snapshot; source publish flag all false, semantics unresolved; no silent recoding'),
 ('disaster','06_shocks/noaa_tsunamis_events_native_events.csv',None,'year','tsunami source event','2000BCE–2026 raw snapshot; cross-hazard linked events must not be added as independent losses'),
 ('epidemic','06_shocks/stefanski_pandemic_territorial_country_year_native.csv','country','year','author territorial country-year','33 countries1252–2016; retrospective estimates, averages and within-event allocation retained'),
 ('famine','06_shocks/faminewatch_native_events.csv',None,'start_year','famine catalogue record','721 native events; preliminary/overlapping records and source mortality ranges retained'),
 ('external','07_interventions/downes_firc_native_country_year.csv','ccode2','year','country-year foreign-imposed regime-change flag','1816–2008;112 positive target-years, not complete action count or all external influence'),
 ('external','07_interventions/manual_historical_intervention_and_support_actions.csv','target_source_entity','event_year','documented actor action/program','1778 alliance,1787/1798 intervention,1975/76 covert support,2000s USAID operations; nine new actions plus frozen prior records'),
 ('human_cost','08_costs_recovery/downes_civilian_cost_records.csv',None,None,'belligerent-war civilian victimization record','323 records1823–2003; perpetrator-linked victims not necessarily in perpetrator country'),
 ('human_cost','08_costs_recovery/historical_rights_repression_and_named_regime_persistence_year.csv','country_id','year','expert/model country-year estimate','annual physical integrity and repression; survival is distinct from human welfare'),
 ('recovery','08_costs_recovery/bmr_democratic_interruption_and_restoration_records.csv','ccode','interruption_year','binary-family democratic interruption','99 interruptions;67 later restorations observed; censored cases not never restored'),
 ('context','09_context/historical_material_and_administrative_context.csv','country_id','year','variable-specific historical context year','GDP/pop latent models; education/urbanization source estimates; source uncertainty retained where supplied'),
 ('context','09_context/nmc_v7_native_values_sources_notes_quality.csv','ccode','year','native material-capability year','17,121 state-years1816–2022; per-variable original sources, notes, quality and anomaly codes'),
 ('premodern','10_premodern/smith_rulers_with_period_censoring.csv','source_native_unit_id','start_year','ruler spell','3,015 rulers156 Eurasian polities,1000–1799; pre1775 censored separately; same-year rulers retained'),
 ('premodern','10_premodern/smith_dynasty_continuity_and_conquest.csv','source_native_unit_id','dyn_start','dynastic spell','311 dynasties; dynasty replacement not automatically state or civilization extinction'),
 ('premodern','10_premodern/smith_polity_centuries_native.csv','source_native_unit_id',None,'polity-century','719 records; institutions and warfare; not a ruler-year denominator'),
 ('premodern','10_premodern/crisisdb_all_native_cases.csv','Polity.Name',None,'selected crisis case','169 cases155 polities;134 crisis-century intervals strictly pre1775; no noncrisis population denominator'),
 ('premodern','10_premodern/premodern_comparative_profiles.csv','case_id','start_year','comparative institutional dossier','participatory/oligarchic/republican/confederal forms and monarchic/imperial comparators; explicit continuity objects'),
 ('narrative','11_narrative_corpus/narrative_passages.csv',None,None,'purpose-selected passage','30 passages;9 new checked quotations and21 retained prior codings; not representative corpus')
]

def registries():
    old=read('prior_release/02_source_registry/sources.csv').fillna('NA_not_available')
    zpath=ROOT/'prior_release/Democratic_Shock_Absorption_Research.zip'
    with zipfile.ZipFile(zpath) as z:names=z.namelist()
    def pointer(p):
        if str(p).startswith('NA_'):return p
        found=next((n for n in names if n.endswith(str(p))),None)
        return 'prior_release/Democratic_Shock_Absorption_Research.zip!'+found if found else 'prior_release_original_path:'+str(p)
    old['prior_stored_path']=old.stored_path
    old['stored_path']=old.stored_path.map(pointer);old['release_origin']='frozen_prior_release'
    targets=json.loads((ROOT/'00_project/acquisition_targets.json').read_text());new=[];logs=[]
    def issuing_author(sid):
        for prefix,author in [
          ('N-WGEU','Fernando Casal Bértoa'),('N-WHOGOV','Jacob Nyrup; Stuart Bramwell; Gabriel Lönn; other contributors in original README'),
          ('N-HCAB','Jan Teorell; Johan Hellström; Joseph Noonan; Lotta Wiechel'),
          ('N-OMG','Marianne Dahl; Sirianne Dahlum; Hanne Fjelde; Haakon Gjerløw; Carl Henrik Knutsen; Carina Strøm-Sedgwick; Tore Wig'),
          ('N-SMITH','Daniel S. Smith'),('N-PIPE','Adam Przeworski et al.; NYU Department of Politics'),
          ('N-NOAA','NOAA National Centers for Environmental Information / NGDC World Data Service'),
          ('N-STEFANSKI','Maciej Stefański'),('N-BRECKE','Peter Brecke'),('N-RR','Carmen M. Reinhart; Kenneth S. Rogoff'),
          ('N-FIRC','Alexander B. Downes'),('N-DOWNES','Alexander B. Downes'),('N-CIVILIAN','Alexander B. Downes'),
          ('N-CORNELL','Agnes Cornell; Jørgen Møller; Svend-Erik Skaaning'),('N-LEV-ZIB','Steven Levitsky; Daniel Ziblatt'),
          ('N-SVOLIK','Milan W. Svolik'),('N-PRZEWORSKI','Adam Przeworski'),('N-FAMINE','FamineWatch Datasets project; original contributors and licenses in preserved README'),
          ('N-HRD','Historical Regimes Data: Vilde Lunnan Djuve; Carl Henrik Knutsen; Tore Wig;2023 replication documentation retained')]:
            if sid.startswith(prefix):return author
        return 'issuing institution or named author in original preserved document; see citation and dossier'
    for r in targets:
        path=ROOT/r['path'];mp=path.with_suffix(path.suffix+'.metadata.json')
        if not mp.exists():
            m={**r,'status':'not_acquired','error':'target discovered; no completed acquisition metadata'}
        else:m=json.loads(mp.read_text())
        audit=m.get('status')
        if path.exists() and m.get('status')=='acquired' and r.get('expected')=='html':
            raw=path.read_bytes()
            if len(raw)<15000 and any(t in raw.lower() for t in [b'recaptcha',b'incapsula',b'checking your browser',b'access denied',b'cookies must be enabled',b'const challengeid']):audit='blocked_response_preserved'
            if r['source_id'].startswith('N-WGEU-CAB-') and b'imperia gabinete' not in raw:audit='wrong_cabinet_content_response_preserved'
        m={**m,'acquisition_audit_status':audit,'checksum_reverified':hashlib.sha256(path.read_bytes()).hexdigest()==m.get('sha256') if path.exists() else False}
        logs.append(m)
        new.append(dict(source_id=r['source_id'],source_type='original_author_dataset_or_document' if r['expected'] in ['csv','dta','xlsx','zip','json'] else 'public_source_document',
            primary_or_secondary='source compilation or institution account; contemporaneous documents identified by title and dossier',
            title=r['title'],author_or_issuing_body=issuing_author(r['source_id']),
            stable_url=r['url'],access_date=m.get('accessed_at','NA_not_available'),stored_path=r['path'] if path.exists() else 'NA_not_acquired',
            checksum=m.get('sha256','NA_not_acquired'),license_or_access_limits=r.get('license'),citation_text=r['title']+'. '+r['url'],
            dataset_version='version in original filename, README and/or archive metadata; never silently unified',
            source_scope='see dataset inventory and original methods',reliability_notes='acquisition audit='+str(audit),
            original_filename=Path(r['path']).name,transformation_status='raw original bytes; derived tables in separately logged scripts',
            release_origin='new_acquisition',acquisition_audit_status=audit,size_bytes=m.get('size_bytes'),http_status=m.get('http_status'),
            content_type=m.get('content_type'),final_url=m.get('final_url'),error=m.get('error')))
        if path.exists() and r.get('expected')=='xml':
            try:
                article=ET.parse(path).getroot();meta=article.find('.//article-meta')
                if meta is not None:
                    names=[]
                    for c in meta.findall('.//contrib[@contrib-type="author"]'):
                        n=c.find('name')
                        if n is not None:names.append(' '.join(n.findtext(k,'') for k in ['given-names','surname']).strip())
                    if names:new[-1]['author_or_issuing_body']='; '.join(names)
                    new[-1]['doi']=meta.findtext('article-id[@pub-id-type="doi"]')
                    yr=meta.findtext('.//pub-date/year');new[-1]['publication_date']=yr
            except ET.ParseError:pass
    sources=pd.concat([old,pd.DataFrame(new)],ignore_index=True,sort=False)
    if sources.source_id.duplicated().any():raise AssertionError('source ID collision')
    save(sources,'02_source_registry/sources.csv')
    fields=['source_id','title','url','path','accessed_at','status','acquisition_audit_status','http_status','size_bytes','sha256','checksum_reverified','error']
    acq=pd.DataFrame(logs);save(acq.reindex(columns=fields),'02_source_registry/acquisition_log.csv')
    save(acq[~acq.acquisition_audit_status.eq('acquired')].reindex(columns=fields),'02_source_registry/failed_acquisitions.csv')
    (ROOT/'02_source_registry/acquisition_log.json').write_text(json.dumps(logs,indent=2,ensure_ascii=False))
    bib=[]
    def btext(x):return str(x).replace('\\','/').replace('{','(').replace('}',')')
    for _,x in sources.iterrows():
        bib.append('@misc{'+str(x.source_id)+',\n  title = {'+btext(x.title)+'},\n  url = {'+btext(x.stable_url)+'},\n  note = {'+btext(x.get('citation_text',''))+'}\n}')
    (ROOT/'02_source_registry/bibliography.bib').write_text('\n\n'.join(bib)+'\n')
    dependencies=[
     ('S-VDEMF','N-HRD-2023','shared_HRD_lineage','annual named regimes share original historical-regime research;2023 andv16 are different releases, not independent evidence'),
     ('N-OMG','N-OMG-STATA','same_v1_release_two_formats','different native table layouts retained; only native campaign fields imported from older bundled V-Dem country-year files'),
     ('N-WHOGOV-UIO-CROSS','N-WGEU-CABINETS','source_imports_some_government_dates','WhoGov codebook cites Doring and Casal Bertoa; overlapping government dates not independent corroboration'),
     ('N-WHOGOV-UIO-CROSS','N-WHOGOV-CROSS','official_mirror_byte_equivalent','CSV MD5 matches Dataverse official file metadata'),
     ('N-WHOGOV-UIO-WITHIN','N-WHOGOV-WITHIN','official_mirror_byte_equivalent','CSV MD5 matches Dataverse official file metadata'),
     ('N-WHOGOV-UIO-UPDATE','N-WHOGOV-UPDATE','different_document_versions','UiO May note and Dataverse update have different bytes and reported people totals; no false equivalence'),
     ('N-SMITH-RULERS','Kokkonen_Sundell2014','partial_underlying_data_overlap','Smith combines and expands earlier ruler data; do not add sample sizes as independent populations'),
     ('S-VDEMF','Fariss_et_al2021','third_party_latent_model','e_gdppc/e_gdp/e_pop are model estimates with source uncertainty; not primary observed annual economic counts'),
     ('N-STEFANSKI-DATA','Maddison_Project2018','source_GDP_and_population_lineage','paper appendix documents historical GDP, population interpolation, mortality averaging and allocation'),
     ('N-FAMINE-CATALOG','multiple_embedded_historical_sources','versioned_compilation','original references CSV and regional underlying tables retained; preliminary and overlapping catalogue entries'),
     ('N-NOAA-EARTHQUAKES-P001','N-NOAA-TSUNAMIS-EVENTS-P001','linked_hazards','native cross-hazard IDs and combined loss totals can overlap; do not sum as independent deaths')]
    save(pd.DataFrame(dependencies,columns=['dependent_source','related_source_or_citation','relation','interpretation']),'02_source_registry/source_dependencies.csv')
    return sources,acq

def table_inventory():
    out=[];cover=[];missing=[];entities=[]
    for family,path,entity,year,unit,note in CATALOGUE:
        p=ROOT/path
        if not p.exists():raise AssertionError('missing required imported table '+path)
        d=read(path);years=None
        if year and year in d:
            if pd.api.types.is_numeric_dtype(d[year]):years=pd.to_numeric(d[year],errors='coerce')
            else:years=pd.to_numeric(d[year].astype(str).str.extract(r'^(-?\d{3,4})')[0],errors='coerce')
        out.append(dict(family=family,table_path=path,record_unit=unit,records=len(d),source_units=int(d[entity].nunique()) if entity and entity in d else None,
            first_record_year=years.min() if years is not None else None,last_record_year=years.max() if years is not None else None,
            scope_and_limitations=note,population_census_complete=0))
        if years is not None:
            period=years.map(era)
            for per,g in d.groupby(period):
                cover.append(dict(family=family,table_path=path,period=per,records=len(g),unit=unit,
                    first_year=years.loc[g.index].min(),last_year=years.loc[g.index].max(),note=note))
        if entity and entity in d:
            for e,g in d.groupby(entity):
                entities.append(dict(table_path=path,source_entity_id=e,records=len(g),unit=unit,
                    first_year=years.loc[g.index].min() if years is not None else None,last_year=years.loc[g.index].max() if years is not None else None))
        for c in d:
            n=int(d[c].isna().sum())
            # Missing-status strings from imported sources remain source strings;
            # the normalized NA_unresolved marker is never interpreted as zero.
            missing.append(dict(table_path=path,variable=c,total_records=len(d),pandas_missing_records=n,nonmissing_records=len(d)-n,
                numeric_negative_records=int(d[c].lt(0).sum()) if pd.api.types.is_numeric_dtype(d[c]) else None,
                interpretation='consult source codebook; native negative and literal unknown codes are not universally interchangeable; see table metadata'))
    inv=pd.DataFrame(out);save(inv,'02_source_registry/dataset_inventory.csv')
    save(pd.DataFrame(cover),'13_quality_control/coverage_by_period_and_record_unit.csv')
    vc=read('13_quality_control/vdem_field_coverage_by_period.csv')
    save(vc,'13_quality_control/coverage_by_period_and_variable.csv')
    save(pd.DataFrame(entities),'13_quality_control/coverage_by_entity.csv')
    save(pd.DataFrame(missing),'13_quality_control/missingness_report.csv')
    save(read('14_outputs/historical_coup_comparison_adjudicated_and_FIRC_sensitivity.csv'),'13_quality_control/coverage_by_regime_family.csv')
    return inv

def claims():
    prior=read('prior_release/02_source_registry/claims.csv')
    manual=read('02_source_registry/manual_claims.csv');extra=[]
    d=read('14_outputs/historical_coup_comparison_adjudicated_and_FIRC_sensitivity.csv')
    for _,x in d.iterrows():
        extra.append(dict(claim_id='CL-RATE-'+x.period+'-'+x.pre_regime,claim_type='computed_descriptive_count',
            claim_text=f'{x.period} {x.pre_regime}: {int(x.adjudicated_successful_coups)} broad successful coups / {int(x.risk_years)} eligible risk years; rate {x.adjudicated_rate_per1000:.6f} per1000.',
            source_ids='N-PIPE|S-BMR',exact_locator='14_outputs/historical_coup_comparison_adjudicated_and_FIRC_sensitivity.csv; row matching period andpre_regime',
            raw_record='PIPE081813.dta; democracy-v4.0.csv in frozen release',evidence_grade='ED1',verification_status='reproducible_source_bounded_count',interpretation_flag=0))
    m=read('14_outputs/historical_maturity_comparison_adjudicated.csv')
    for _,x in m.iterrows():
        extra.append(dict(claim_id='CL-MATURITY-'+x.period+'-'+x.maturity,claim_type='computed_descriptive_count',
            claim_text=f'{x.period} {x.maturity}: {int(x.adjudicated_coups)} coups / {int(x.risk_years)} risk years.',source_ids='N-PIPE|S-BMR',
            exact_locator='14_outputs/historical_maturity_comparison_adjudicated.csv; matching period andmaturity',evidence_grade='ED1',verification_status='reproducible_source_bounded_count',interpretation_flag=0))
    save(pd.concat([prior,manual,pd.DataFrame(extra)],ignore_index=True,sort=False),'02_source_registry/claims.csv')

def quality():
    audits=read('14_outputs/pipe_coup_classification_outcomes_and_intervention_audit.csv')
    q=audits[~audits.eligible_risk_row.eq(True)].copy()
    q['exclusion_reason']=np.select([~q.eligible_independent_source_unit.eq(True),q.bmr_join_code.isna(),q.bmr_pre_year_democracy.isna(),q.coups.isna()|q.coups.lt(0)],
        ['source_not_independent_risk_unit','identity_link_unresolved','preceding_BMR_classification_unavailable','coup_count_unavailable'],default='other_native_eligibility_condition')
    save(q,'13_quality_control/join_exceptions.csv')
    qc=read('13_quality_control/manual_adjudication_register.csv')
    extras=pd.DataFrame([
       dict(adjudication_id='QC-CRISISDB-MAMLUK-PERIOD',source_id='N-CRISISDB-ZIP',native_value='XVIII–XIVc, polity dates1250–1348',decision='date interval unresolved; no exact modern/premodern crisis assignment forced'),
       dict(adjudication_id='QC-ORIGINAL-ND-DENOM',source_id='S-PT|S-VDEM|S-COW',native_value='user6695 nondemocratic risk years; reconstructed6694 using preceding membership',decision='all event counts and democratic denominators match; one nondemocratic boundary year unresolved'),
       dict(adjudication_id='QC-OMG-COUNTS',source_id='N-OMG|N-OMG-STATA',native_value='codebook1805 phases/1456 campaigns; phase file1809/1463 IDs',decision='native releases retained; no forced deletion or invented reconciliation'),
       dict(adjudication_id='QC-WHOGOV-VERSIONS',source_id='N-WHOGOV-README|N-WHOGOV-UIO-UPDATE',native_value='README60458 individuals; May update60348; CSV60348 nonmissing country/name pairs',decision='CSV MD5 matches Dataverse; document versions and unresolved README total remain distinct'),
       dict(adjudication_id='QC-NOAA-VOL-PUBLISH',source_id='N-NOAA-VOLCANOES-P001',native_value='all903 API volcanic records publish=false',decision='native field retained; meaning unresolved; do not infer all historical eruptions are independently unverified'),
       dict(adjudication_id='QC-ARCHIGOS-EARLY-START',source_id='S-ARCH29',native_value='three source spells begin1840/1846/1847',decision='leaders were selected by later1875+ sample; these starts are not a full M1 leader census')])
    save(pd.concat([qc,extras],ignore_index=True,sort=False),'13_quality_control/unresolved_conflicts.csv')
    review=pd.DataFrame([dict(review_type='independent_second_coding',status='not_performed',scope='all new manual dossiers, event inclusion and narrative codings',
        consequence='single-analyst results remain provisional; source checks and deterministic validation are not independent historical review')])
    save(review,'13_quality_control/inter_coder_review.csv')
    tasks=[
      ('T01','1775–1788 worldwide entities, constitutions and full governmental succession','HRD back-dated overlap spells, CCP chronology, Smith modern overlaps, NARA, Swiss/Dutch/UK and Indigenous sources','62 HRD overlap spells are a selected window, not an extinct-polity census','archival/reference reconstruction of all source populations and extinct/dependent polities'),
      ('T02','Pre1950 failed coup/putsch and attempted self-coup universe','PIPE,HRD,OMG country documents,86 seizure candidate phases, Kapp/BeerHall/Decembrist/Japan primary institutional sources','PIPE records successful coups; HRD records terminations; OMG captures movements rather than an attempt census','adjudicate86 candidates then systematic country/regional historical chronologies including failed attempts that left no campaign'),
      ('T03','Worldwide historical full cabinet and coalition histories','48 WGEU chronologies and1910 detail links,H-CAB,WhoGov,HistGov project status','HistGov1789–1966 remains in development; no global equivalent downloaded','use country/parliament archives and historical reference works, especially non-European and nondemocratic systems; do not substitute chief executives'),
      ('T04','Event-level historical territorial and entity linkage for disasters/epidemics','NOAA global events,Stefanski33-country panel,FamineWatch,Brecke,PIPE sovereignty and COW/V-Dem crosswalks','native geographic labels and modern territorial panels do not establish historical sovereignty','reconstruct jurisdiction at event date, cross-border exposure and overlaps; keep colonies and imperial components separate'),
      ('T05','Recovery and human costs through all strata and regime families','303 banking onsets,annual rights indices,war victimization,NOAA costs,famine ranges,manual CivilWar/colonial violence cases','economic threshold crossing and binary-family continuity are components, not full social recovery','matched shock dossiers with rights recovery, displacement, territorial loss, economic trajectories and exposure denominators'),
      ('T06','External intervention and post-transition support census','Downes112 target-years,O Rourke appendix,prior declassified case dossiers,1778/1787/1798 actions,Portugal1975/76,USAID agency testimony','definitions vary; plans, approvals, spending, actions and actor success claims are distinct; some budgets redacted','source-by-source actor/target/date/resource coding, target-country accounts and post-transition aid/effect reconstruction; retain classified unknowns'),
      ('T07','Representative narrative comparison','30 pilot passages across government,archives,museum,Indigenous,academic and public exposition','purposive sample demonstrates examples, not prevalence of asymmetry','define comparable stratified sampling frame, independent double coding and disagreements'),
      ('T08','Premodern matched participatory/nonparticipatory comparison','Smith3015 rulers/311dynasties,CrisisDB169 selected crises,Brecke1400+,eight comparative dossiers','ruler-years, polity-centuries and selected crisis cases are different denominators; founding dates and exclusions vary','expand matched contemporaneous polities, code internal replacements/external defeat/restoration and costs under same object rules'),
      ('T09','Quantitative identification and alternative definitions','prior-year BMR,RoW disagreement records,maturity5/10/20/30,FIRC exclusions,within-entity descriptive sensitivity','descriptive rates are not matched causal estimates; same-year FIRC exclusion is not full adjustment','prespecify competing risks, region/era/wealth/state-capacity matching, severity and intervention/support models; do not pool incommensurate regimes'),
      ('T10','Independent historical review and source anomaly adjudication','raw/native comparisons,primary source checks,three manual corrections plus open source conflicts','no independent second historical coder was used','independent coder review, reconcile source errors and the one nondemocratic risk-year boundary without changing the question')]
    save(pd.DataFrame(tasks,columns=['task_id','unresolved_scope','research_completed','actual_remaining_blocker','required_next_evidence']),'13_quality_control/open_research_tasks.csv')

def figure():
    import matplotlib;matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    d=read('14_outputs/historical_maturity_comparison_adjudicated.csv')
    periods=['M2','M3','M4','M5'];labels=['1848–1913','1914–1945','1946–1990','1991–2008']
    series=[('democratic_observed20plus','Democratic ≥20 observed years','#266b66'),('democratic_observed_under20','Democratic <20 observed years','#cf9a42'),('nondemocratic_BMR','Nondemocratic','#9a4f50')]
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    fig,ax=plt.subplots(figsize=(10.6,6.1));positions=np.arange(4);w=.25
    for i,(key,label,color) in enumerate(series):
        s=d[d.maturity.eq(key)].set_index('period').loc[periods]
        bars=ax.bar(positions+(i-1)*w,s.adjudicated_rate_per1000,width=w*.92,label=label,color=color)
        for b,v in zip(bars,s.adjudicated_rate_per1000):ax.text(b.get_x()+b.get_width()/2,v+1.1,f'{v:.1f}',ha='center',va='bottom',fontsize=9)
    ax.set_xticks(positions,labels);ax.set_ylim(0,96);ax.set_ylabel('Successful coups per 1,000 eligible risk years')
    ax.set_title('Historical coup incidence falls sharply with democratic establishment',loc='left',fontweight='bold',pad=40)
    ax.legend(loc='upper left',bbox_to_anchor=(-.01,1.13),ncols=3,frameon=False,fontsize=9)
    ax.grid(axis='y',alpha=.18);ax.set_axisbelow(True)
    fig.text(.08,.055,'Sources: PIPE 2013 successful-coup counts and preceding-year BMR 4.0 classifications. Native source definitions retained.\nIndia 2006 source error excluded in the adjudicated series. 20 years means consecutive observed prior years.\nM1 is reported separately: its classified democratic exposure is 47 US years, 1801–1847. Descriptive comparisons; no causal effect estimated.',fontsize=8,color='#444444')
    fig.subplots_adjust(left=.08,right=.985,top=.80,bottom=.21)
    out=ROOT/'14_outputs';fig.savefig(out/'historical_coup_rates_by_establishment.png',dpi=180);fig.savefig(out/'historical_coup_rates_by_establishment.svg');plt.close(fig)

def build():
    sources,acq=registries();inv=table_inventory();claims();quality();figure()
    print('registered sources',len(sources),'new acquisitions',len(acq),'core table families',inv.family.nunique(),flush=True)

if __name__=='__main__':build()
