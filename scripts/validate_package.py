"""Meaningful integrity and analytical checks; not a substitute for review."""
from pathlib import Path
import hashlib,json,zipfile
import pandas as pd
from build_historical_layers import ROOT,save
from analyze_historical_cohorts import read

CHECKS=[]
def check(name,ok,detail):CHECKS.append(dict(check=name,status='PASS' if bool(ok) else 'FAIL',detail=str(detail)))

def main():
    z=ROOT/'prior_release/Democratic_Shock_Absorption_Research.zip'
    check('frozen_original_SHA256',hashlib.sha256(z.read_bytes()).hexdigest()=='aa211225293572bc9787b1acb6ce469cd5c70af58e162f422b35987dfca6f2cc','original122MB release unchanged')
    sources=read('02_source_registry/sources.csv');check('unique_source_IDs',not sources.source_id.duplicated().any(),len(sources))
    claims=read('02_source_registry/claims.csv');check('unique_claim_IDs',not claims.claim_id.duplicated().any(),len(claims))
    acq=read('02_source_registry/acquisition_log.csv')
    check('all_acquired_raw_checksums_match',acq[acq.acquisition_audit_status.eq('acquired')].checksum_reverified.eq(True).all(),len(acq))
    blocked=acq[acq.source_id.isin(['N-CRISISDB-PAPER','N-NZ-FLU-ARCH'])]
    check('HTTP200_challenges_excluded_from_content_acquisition',not blocked.acquisition_audit_status.eq('acquired').any(),blocked[['source_id','acquisition_audit_status']].to_dict('records'))
    pipe=read('14_outputs/pipe_coup_classification_outcomes_and_intervention_audit.csv')
    check('PIPE_native_country_year_unique',not pipe.duplicated(['country','year']).any(),len(pipe))
    eligible=pipe[pipe.eligible_risk_row.eq(True)]
    check('eligible_risk_no_missing_coup_or_prior_classification',eligible[['coups','bmr_pre_year_democracy']].notna().all().all(),'no missing values converted to risk-set zero')
    summary=read('14_outputs/historical_coup_comparison_adjudicated_and_FIRC_sensitivity.csv')
    check('coup_rate_denominators_reconcile',summary.risk_years.sum()==len(eligible),(int(summary.risk_years.sum()),len(eligible)))
    check('coup_numerators_reconcile',summary.adjudicated_successful_coups.sum()==eligible.coups_adjudicated.sum(),float(eligible.coups_adjudicated.sum()))
    india=pipe[pipe.countryn.eq('India')&pipe.year.eq(2006)]
    check('India2006_native_and_adjudicated_both_retained',len(india)==1 and india.iloc[0].coups==1 and india.iloc[0].coups_adjudicated==0,'QC-PIPE-IND2006')
    e=read('05_governments_leaders/hrd2023_regime_termination_events.csv')
    check('ongoing_HRD_regimes_not_terminations',not e.end_type.eq(13).any(),len(e))
    h=read('04_regimes_constitutions/hrd_terminations_with_pre_year_classification.csv')
    us=h[h.country_name.str.contains('United States')&h.event_year.eq(1964)]
    check('US1964_invalid_coup_retained_but_not_counted',len(us)==1 and us.coup_termination_native.all() and not us.coup_termination_adjudicated.any(),'native1 excluded only in adjudication layer')
    p=read('14_outputs/original_postwar_replication_and_reference.csv')
    mature=p[p.group.eq('democratic_prior20plus')].iloc[0]
    check('original_established_cohort_exact_2450_5_0',mature.reproduced_risk_years==2450 and mature.reproduced_attempts==5 and mature.reproduced_successful_coups==0,'P&T/RoW original definition')
    check('original_all_coup_event_counts_exact',p.attempt_difference.eq(0).all() and p.success_difference.eq(0).all(),'remaining nondemocratic denominator discrepancy explicitly open')
    check('copied_reference_denominator_not_silently_changed',p[p.group.eq('nondemocratic')].iloc[0].user_reference_risk_years==6695,'recomputed6694 and reference6695 both present')
    rulers=read('10_premodern/smith_rulers_with_period_censoring.csv');q=rulers[rulers.start_year.lt(1775)&rulers.end_year.ge(1000)]
    check('same_year_rulers_preserved',q.duration.eq(0).sum()==199,int(q.duration.eq(0).sum()))
    check('premodern_domestic_depositions_include_short_spells',q.deposition_observed_pre1775.sum()==662,int(q.deposition_observed_pre1775.sum()))
    check('year_precision_exposure_bounds_ordered',(q.exposure_lower_from_year_precision<=q.pre1775_exposure_years).all() and (q.pre1775_exposure_years<=q.exposure_upper_from_year_precision).all(),'measurement bounds, not CIs')
    c=read('10_premodern/crisisdb_strict_pre1775_crisis_cases.csv')
    check('premodern_crisis_scope_uses_crisis_date',c.crisis_year_upper_bound.lt(1775).all(),len(c))
    bank=read('08_costs_recovery/banking_onset_response_records.csv')
    check('banking_onset_ID_unique',not bank.response_id.duplicated().any() and len(bank)==303,len(bank))
    check('banking_named_regime_and_family_endpoints_separate',all(x in bank for x in ['all_annual_BMR_same_family_through_5','all_annual_same_named_regime_through_5']),'no nondemocratic-family retention presented as unchanged dictatorship')
    omg=read('06_shocks/omg_native_researched_country_year.csv')
    coverage=read('13_quality_control/omg_author_country_coverage.csv')
    check('OMG_country_year_count',len(omg)==21548,len(omg))
    check('OMG_no_country_year_fanout',not omg.duplicated(['country_id','year']).any(),len(omg))
    haz=json.loads((ROOT/'13_quality_control/government_hazard_import_summary.json').read_text())
    for k in ['earthquakes','volcanoes','tsunamis_events']:
        x=haz['hazards'][k]
        check('NOAA_'+k+'_pagination_complete',x['acquired_pages']==x['expected_pages'] and x['imported_records']==x['expected_api_records'] and x['distinct_native_ids']==x['imported_records'],x)
    dv=json.loads((ROOT/'01_raw_sources/web_snapshots/WhoGov_Dataverse_metadata.json').read_text())['data']['latestVersion']['files']
    md={x['dataFile']['filename']:x['dataFile'].get('md5') for x in dv}
    for name,path in [('WhoGov_within_V4.0.csv','datasets/WhoGov_UIO_within_v4.csv'),('WhoGov_crosssectional_V4.0.csv','datasets/WhoGov_UIO_cross_v4.csv')]:
        value=hashlib.md5((ROOT/'01_raw_sources'/path).read_bytes()).hexdigest()
        check('official_mirror_MD5_'+name,value==md[name],value)
    check('WhoGov_person_count_matches_raw_and_May_note',haz['whogov']['distinct_nonmissing_country_person_name_pairs']==60348,'raw60348; README60458 remains an explicit source-version/count conflict')
    w=read('05_governments_leaders/wgeu_native_government_spells.csv')
    check('WGEU_government_ID_unique',not w.government_id.duplicated().any(),len(w))
    check('WGEU_all_identified_details_resolved_or_logged',len(w)+haz['wgeu']['unacquired_or_wrong_content']==haz['wgeu']['discovered_cabinet_links'],haz['wgeu'])
    passes=read('11_narrative_corpus/narrative_passages.csv');ns=read('11_narrative_corpus/narrative_sources.csv');nc=read('11_narrative_corpus/narrative_coding.csv')
    check('narrative_passages_source_and_code_links',passes.narrative_source_id.isin(ns.narrative_source_id).all() and nc.passage_id.isin(passes.passage_id).all(),len(passes))
    cases=read('12_case_dossiers/CASE_INDEX.csv');known=set(sources.source_id)
    missing={sid for s in cases.source_ids for sid in str(s).split('|') if sid not in known}
    check('manual_case_source_IDs_resolve',not missing,sorted(missing))
    inventory=read('02_source_registry/dataset_inventory.csv');unlinked=[]
    for path in inventory.table_path:
        cols=pd.read_csv(ROOT/path,nrows=0).columns
        field='source_id' if 'source_id' in cols else ('source_ids' if 'source_ids' in cols else None)
        if not field:continue
        vals=read(path,usecols=[field])[field].dropna().astype(str).unique()
        for val in vals:
            for sid in val.split('|'):
                if sid not in known:unlinked.append((path,sid))
    check('core_table_source_IDs_resolve',not unlinked,unlinked[:20])
    dryad=json.loads((ROOT/'13_quality_control/crisisdb_original_file_hash_checks.json').read_text())
    check('Dryad_original_member_checksums_match',all(x.get('match') is True for x in dryad) if isinstance(dryad,list) else all(x.get('match') is True for x in dryad.values()),dryad)
    review=read('13_quality_control/inter_coder_review.csv')
    check('independent_review_status_honest',review.status.eq('not_performed').all(),'no automated check represented as independent historical coding')
    out=pd.DataFrame(CHECKS);save(out,'13_quality_control/validation_checks.csv');save(out[out.status.eq('FAIL')],'13_quality_control/validation_errors.csv')
    gates=[
      (1,'Scope','PARTIAL','1775–2025 target retained; all strata substantively researched; full worldwide early object/event census remains incomplete'),
      (2,'Variable families','PRESENT_WITH_GAPS','every required family represented or targeted; uneven object/date/entity completeness remains explicit'),
      (3,'Substantive earlier coverage','PASS_FOR_EXPANSION','bulk historical outcomes/contention/cabinets/shocks/context; this does not close the early census gap'),
      (4,'Premodern comparison','PARTIAL','quantified nondemocratic comparison and participatory dossiers; matched universe and independent adjudication pending'),
      (5,'Source preservation','PASS_FOR_ACQUIRED_SOURCES','original bytes, hashes, codebooks, URLs, native locators; failed/restricted sources explicitly recorded'),
      (6,'Symmetry','PARTIAL','common object distinctions implemented; some native source inclusion rules require further historical adjudication'),
      (7,'Missingness','PASS_FOR_DISCLOSED_RELEASE','no early gaps imputed as postwar values/zeros; open tasks assigned, source-native codes preserved'),
      (8,'Reproducibility','PASS_IF_VALIDATION_PASSES','offline stage runner, preserved input archives, manual coding logs and integrity checks'),
      (9,'Handoff honesty','PASS','source-bounded findings, incomplete populations, located/unacquired sources and review status explicit'),
      (10,'No false completion','PASS','not called completed worldwide census, full250-year causal test or final independently validated research')]
    save(pd.DataFrame(gates,columns=['gate','name','status','basis']),'13_quality_control/completion_gates.csv')
    result=dict(checks=len(out),passed=int(out.status.eq('PASS').sum()),failed=int(out.status.eq('FAIL').sum()),
        independent_second_coding_performed=False,all_research_completion_gates_passed=False)
    (ROOT/'13_quality_control/validation_summary.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
    if result['failed']:print(out[out.status.eq('FAIL')].to_string(index=False));sys.exit(1)

if __name__=='__main__':
    import sys
    main()
