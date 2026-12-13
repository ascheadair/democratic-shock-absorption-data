"""Keep the original postwar finding separate from new historical estimands."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from build_historical_layers import ROOT,save,era
from analyze_historical_cohorts import read,bmr

def postwar():
    r=read('prior_release/13_outputs/analysis_ready_regime_year.csv')
    cols=['state_membership','electoral_or_liberal_democracy','electoral_regime_age','alternative_age_20']
    for c in cols:r[c]=pd.to_numeric(r[c],errors='coerce')
    q=r[['entity_id','year']+cols].copy();q.year=q.year+1
    q=q[q.year.between(1950,2025)&q.state_membership.eq(1)&q.electoral_or_liberal_democracy.notna()].copy()
    native_keys=set(zip(r.entity_id,r.year))
    q['event_year_row_also_present_in_frozen_panel']=[(a,b) in native_keys for a,b in zip(q.entity_id,q.year)]
    q['classification_clock']='preceding calendar-year state membership, democratic family and observed age'
    s=read('prior_release/06_shocks/shock_events.csv')
    # Hand-coded X-ESP81/X-GHA79/X-GHA81 case records cite P&T but describe
    # events already in the PT-* catalogue. They are not additional attempts.
    s=s[s.shock_id.str.startswith('PT-')].copy()
    s['year']=pd.to_datetime(s.onset_date,errors='coerce').dt.year
    s['successful']=s.shock_subtype.eq('successful_coup')
    a=s.groupby(['entity_id','year']).agg(attempts=('shock_id','size'),successful=('successful','sum')).reset_index()
    q=q.merge(a,on=['entity_id','year'],how='left',validate='one_to_one')
    q[['attempts','successful']]=q[['attempts','successful']].fillna(0)
    q['coup_zero_note']='zero only inside the original1950–2025 researched source universe; no extrapolation backwards'
    save(q,'14_outputs/original_postwar_replication_risk_and_events.csv')
    reference=[('all_democratic_family',4379,54,23),('democratic_prior20plus',2450,5,0),('nondemocratic',6695,434,219)]
    result=[]
    for label,n,a,succ in reference:
        if label=='all_democratic_family':g=q[q.electoral_or_liberal_democracy.eq(1)]
        elif label=='democratic_prior20plus':g=q[q.electoral_or_liberal_democracy.eq(1)&q.electoral_regime_age.ge(20)]
        else:g=q[q.electoral_or_liberal_democracy.eq(0)]
        result.append(dict(group=label,user_reference_risk_years=n,user_reference_attempts=a,user_reference_successful_coups=succ,
            reproduced_risk_years=len(g),reproduced_attempts=g.attempts.sum(),reproduced_successful_coups=g.successful.sum(),
            risk_years_if_event_year_panel_row_required=int(g.event_year_row_also_present_in_frozen_panel.sum()),
            risk_year_difference=len(g)-n,attempt_difference=g.attempts.sum()-a,success_difference=g.successful.sum()-succ,
            reproduced_successful_per1000=1000*g.successful.sum()/len(g),
            audit_status='exact_match' if len(g)==n and g.attempts.sum()==a and g.successful.sum()==succ else 'denominator_boundary_difference_open; no invented reconciliation',
            source_ids='S-PT|S-VDEM|S-COW',source_paths='original normalized regime-year and shock tables frozen unchanged'))
    d=pd.DataFrame(result);save(d,'14_outputs/original_postwar_replication_and_reference.csv')
    return d

def within_entity():
    d=read('14_outputs/pipe_coup_classification_outcomes_and_intervention_audit.csv')
    q=d[d.eligible_risk_row.eq(True)].copy()
    a=q.groupby(['period','country','countryn','pre_regime']).agg(risk_years=('year','size'),coups=('coups_adjudicated','sum')).reset_index()
    both=a.groupby(['period','country']).pre_regime.nunique().eq(2).rename('both_families_observed').reset_index()
    a=a.merge(both,on=['period','country'],how='left',validate='many_to_one')
    a['rate_per1000']=1000*a.coups/a.risk_years
    a['selection_note']='descriptive within-source-entity stratification; requiring both families selects regime-changing units; no causal identification'
    save(a,'14_outputs/pipe_within_entity_period_coup_comparison.csv')
    out=[]
    for (per,cl),g in a[a.both_families_observed].groupby(['period','pre_regime']):
        out.append(dict(period=per,pre_regime=cl,entities=g.country.nunique(),risk_years=g.risk_years.sum(),coups=g.coups.sum(),
            exposure_weighted_rate_per1000=1000*g.coups.sum()/g.risk_years.sum(),equal_entity_mean_rate_per1000=g.rate_per1000.mean(),
            causal_identification=0))
    save(pd.DataFrame(out),'14_outputs/pipe_same_entity_both_regime_families_sensitivity.csv')
    maturity=[]
    for threshold in [5,10,20,30]:
        for per,h in q.groupby('period'):
            for label,g in [('observed_democracy_age_at_least_threshold',h[h.bmr_pre_year_democracy.eq(1)&h.observed_consecutive_democratic_years.ge(threshold)]),
                            ('observed_democracy_age_below_threshold',h[h.bmr_pre_year_democracy.eq(1)&h.observed_consecutive_democratic_years.lt(threshold)])]:
                maturity.append(dict(period=per,age_threshold=threshold,group=label,risk_years=len(g),successful_coups=g.coups_adjudicated.sum(),
                    rate_per1000=1000*g.coups_adjudicated.sum()/len(g) if len(g) else np.nan,
                    source_ids='N-PIPE|S-BMR',note='consecutive observed prior-year democracy; left-censored at source start; no future stability used'))
    save(pd.DataFrame(maturity),'14_outputs/pipe_democracy_maturity_threshold_sensitivity.csv')

def rights(v):
    b=bmr()[['ccode','year','democracy']].copy();b.year=b.year+1
    wanted=['country_id','country_name','country_text_id','COWcode','year','period','v2reginfo','v2regendtype',
        'v2clkill','v2cltort','v2x_clphy','v2x_clpol','v2x_freexp_altinf','v2x_frassoc_thick','v2x_polyarchy',
        'source_id','source_row']
    wanted +=[c for c in v if c.startswith(('v2clkill_','v2cltort_'))]
    d=v[list(dict.fromkeys(c for c in wanted if c in v))].copy()
    d=d.merge(b,left_on=['COWcode','year'],right_on=['ccode','year'],how='left',validate='many_to_one').rename(columns={'democracy':'prior_year_democracy_BMR'})
    d=d.sort_values(['country_id','year']);g=d.groupby('country_id')
    adjacent=g.year.diff().eq(1)
    d['same_named_regime_as_previous_year']=d.v2reginfo.eq(g.v2reginfo.shift())&adjacent&d.v2reginfo.notna()
    d['physical_integrity_change']=d.v2x_clphy-g.v2x_clphy.shift()
    d.loc[~adjacent,'physical_integrity_change']=np.nan
    d['measurement_note']='expert/model estimates, higher physical-integrity index means stronger protection; survival does not establish consent or low human cost'
    save(d,'08_costs_recovery/historical_rights_repression_and_named_regime_persistence_year.csv')
    out=[]
    for (per,cl),h in d.dropna(subset=['prior_year_democracy_BMR']).groupby(['period','prior_year_democracy_BMR']):
        known=h.v2x_clphy.notna();p=h[h.same_named_regime_as_previous_year&h.physical_integrity_change.notna()]
        out.append(dict(period=per,prior_year_democracy_BMR=cl,source_country_years=len(h),physical_integrity_nonmissing=int(known.sum()),
            mean_physical_integrity=h.v2x_clphy.mean(),adjacent_same_named_regime_pairs=len(p),
            same_regime_pairs_with_lower_physical_integrity=int(p.physical_integrity_change.lt(0).sum()),
            note='descriptive source-scale movements; no significance threshold or causal claim; missing not zero'))
    save(pd.DataFrame(out),'14_outputs/rights_repression_coverage_and_persistence_summary.csv')

def current_regime_endings(v):
    d=read('04_regimes_constitutions/vdem_named_regime_spells.csv')
    d['event_year']=pd.to_datetime(d.end_date_source,errors='coerce').dt.year
    q=d[d.right_censored_source.eq(0)&d.event_year.between(1775,2025)].copy()
    q['event_id']=q.regime_id+'-END';q['unit_note']='native V-Dem named-regime ending, annual sampling may omit short spells; not independent of HRD'
    q['known_invalid_coup_code']=q.country_name.eq('United States of America')&q.event_year.eq(1964)&q.end_type_source.eq(1)
    # Match the known source record by name variant, exact year and code.
    q['known_invalid_coup_code']=q.known_invalid_coup_code|(q.country_name.str.contains('United States')&q.event_year.eq(1964)&q.end_type_source.eq(1))
    q['coup_termination_native']=q.end_type_source.isin([0,1,2])
    q['coup_termination_adjudicated']=q.coup_termination_native&~q.known_invalid_coup_code
    save(q,'05_governments_leaders/vdem16_native_named_regime_termination_events.csv')
    return len(q)

def main():
    v=read('14_outputs/vdem_historical_multidomain_year.csv')
    post=postwar();within_entity();rights(v);ends=current_regime_endings(v)
    print(post.to_string(index=False));print('current V-Dem named endings',ends)

if __name__=='__main__':main()
