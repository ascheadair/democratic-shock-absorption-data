"""Descriptive, source-bounded comparisons; no causal effect is inferred."""
from pathlib import Path
import json,io,zipfile
import pandas as pd
import numpy as np
from build_historical_layers import ROOT,R,era,save,old_raw,bmr_identity_layer

NA=['NA_unresolved','NA_not_applicable','NA_not_available','NA_not_yet_researched','NA_outside_coverage']
def read(p,**kw):return pd.read_csv(ROOT/p,na_values=NA,low_memory=False,**kw)
def bmr():
    b=pd.read_csv(old_raw('01_raw_sources/datasets/democracy-v4.0.csv'))
    return bmr_identity_layer(b).sort_values(['ccode','year'])

def entities(v):
    out=[]
    for cid,g in v.groupby('country_id',sort=False):
        x=g.sort_values('year').iloc[-1]
        out.append(dict(entity_id=f'VD-{int(cid):03d}',source_native_id=cid,
            source_country_name=x.country_name,source_country_text_id=x.country_text_id,
            first_observed_year=int(g.year.min()),last_observed_year=int(g.year.max()),
            entity_type='V-Dem political unit; sovereignty varies by year',
            source_id='S-VDEMF',source_row=x.source_row,
            sovereign_start_not_inferred=1,nation_equivalence_not_assumed=1))
    save(pd.DataFrame(out),'03_entity_crosswalk/vdem_source_entity_register.csv')
    p=read('05_governments_leaders/pipe_native_political_events_year.csv')
    cols=['countryn','country','year','polstatus','occupied','supra','id','id2','id3','yrindep','source_row','source_id','period']
    save(p[cols],'03_entity_crosswalk/pipe_dependencies_and_political_status_year.csv')
    reg=read('04_regimes_constitutions/hrd2023_named_regime_spells.csv')
    starts=pd.to_datetime(reg.start_date,errors='coerce');ends=pd.to_datetime(reg.end_date_source,errors='coerce')
    q=reg[starts.lt('1789-01-01')&(ends.ge('1775-01-01')|reg.right_censored_source.eq(1))].copy()
    q['interval_note']='source-dated regime overlaps early modern window; source sampled annual years from1789, earlier extinct regimes may be absent'
    save(q,'03_entity_crosswalk/pre1789_hrd_source_dated_overlap_spells.csv')
    return len(out),len(q)

def coup_comparisons(b):
    j=read('14_outputs/pipe_bmr_prior_year_join_audit.csv')
    # This is a transparent adjudication layer; the source value remains intact.
    j['coups_adjudicated']=j.coups
    ind=j.countryn.eq('India')&j.year.eq(2006)
    j.loc[ind,'coups_adjudicated']=0
    j['adjudication_id']=np.where(ind,'QC-PIPE-IND2006','none')
    same=b[['ccode','year','democracy']].rename(columns={'ccode':'bmr_join_code','democracy':'democracy_end_event_year'})
    j=j.merge(same,on=['bmr_join_code','year'],how='left',validate='many_to_one')
    nxt=b[['ccode','year','democracy']].copy();nxt.year=nxt.year-1
    j=j.merge(nxt.rename(columns={'ccode':'bmr_join_code','democracy':'democracy_end_following_year'}),
              on=['bmr_join_code','year'],how='left',validate='many_to_one')
    firc=read('07_interventions/downes_firc_native_country_year.csv',usecols=['ccode2','year','abdfirctarg'])
    firc=firc.rename(columns={'ccode2':'bmr_join_code'})
    j=j.merge(firc,on=['bmr_join_code','year'],how='left',validate='many_to_one')
    j['coups_after_sameyear_firc_exclusion']=j.coups_adjudicated.where(~j.abdfirctarg.eq(1),0)
    j['pre_regime']=j.bmr_pre_year_democracy.map({1:'democratic_BMR',0:'nondemocratic_BMR'})
    j['bmr_democracy_label_note']='BMR male-suffrage/competition rule; not interchangeable with original RoW democratic-family classifications'
    save(j,'14_outputs/pipe_coup_classification_outcomes_and_intervention_audit.csv')
    q=j[j.eligible_risk_row.eq(True)].copy()
    out=[]
    for (period,cl),g in q.groupby(['period','pre_regime']):
        out.append(dict(period=period,pre_regime=cl,risk_years=len(g),first_year=int(g.year.min()),last_year=int(g.year.max()),
            native_successful_coups=g.coups.sum(),adjudicated_successful_coups=g.coups_adjudicated.sum(),
            coups_excluding_sameyear_FIRC=g.coups_after_sameyear_firc_exclusion.sum(),
            native_rate_per1000=1000*g.coups.sum()/len(g),
            adjudicated_rate_per1000=1000*g.coups_adjudicated.sum()/len(g),
            FIRC_exclusion_rate_per1000=1000*g.coups_after_sameyear_firc_exclusion.sum()/len(g)))
    summary=pd.DataFrame(out);save(summary,'14_outputs/historical_coup_comparison_adjudicated_and_FIRC_sensitivity.csv')
    save(q[q.coups.gt(0)],'05_governments_leaders/pipe_coup_years_with_regime_outcomes.csv')
    ms=[]
    q['maturity']=np.where(q.bmr_pre_year_democracy.eq(0),'nondemocratic_BMR',
                         np.where(q.observed_consecutive_democratic_years.ge(20),'democratic_observed20plus','democratic_observed_under20'))
    for (per,cl),g in q.groupby(['period','maturity']):
        ms.append(dict(period=per,maturity=cl,risk_years=len(g),native_coups=g.coups.sum(),adjudicated_coups=g.coups_adjudicated.sum(),
             adjudicated_rate_per1000=1000*g.coups_adjudicated.sum()/len(g)))
    save(pd.DataFrame(ms),'14_outputs/historical_maturity_comparison_adjudicated.csv')
    return summary

def hrd_comparisons(v,b):
    d=read('04_regimes_constitutions/hrd2023_annual_source_records.csv')
    risk=d[['country_id','country_name','year','period']].drop_duplicates(['country_id','year'])
    vcode=v[['country_id','year','COWcode']].copy();vcode.year=vcode.year+1
    risk=risk.merge(vcode,on=['country_id','year'],how='left',validate='one_to_one')
    pre=b[['ccode','year','democracy']].copy();pre.year=pre.year+1
    risk=risk.merge(pre,left_on=['COWcode','year'],right_on=['ccode','year'],how='left',validate='many_to_one')
    risk['pre_regime']=risk.democracy.map({1:'democratic_BMR',0:'nondemocratic_BMR'})
    events=read('05_governments_leaders/hrd2023_regime_termination_events.csv')
    events=events[events.event_year.le(2014)].copy()
    events=events.merge(risk[['country_id','year','pre_regime']],left_on=['country_id','event_year'],right_on=['country_id','year'],how='left',validate='many_to_one')
    events['known_invalid_coup_code']=events.qc_flag.fillna('').str.contains('US_1964')
    events['coup_termination_native']=events.end_type.isin([0,1,2])
    events['coup_termination_adjudicated']=events.coup_termination_native&~events.known_invalid_coup_code
    counts=events.groupby(['end_period','pre_regime']).agg(named_regime_terminations=('event_id','size'),
         coup_terminations_native=('coup_termination_native','sum'),coup_terminations_adjudicated=('coup_termination_adjudicated','sum')).reset_index().rename(columns={'end_period':'period'})
    expo=risk[risk.pre_regime.notna()].groupby(['period','pre_regime']).size().rename('country_years').reset_index()
    summary=expo.merge(counts,on=['period','pre_regime'],how='left').fillna(0)
    summary['named_terminations_per1000_country_years']=1000*summary.named_regime_terminations/summary.country_years
    summary['coup_terminations_per1000_country_years']=1000*summary.coup_terminations_adjudicated/summary.country_years
    summary['unit_note']='mode of named-regime termination, not complete coup universe; democracy-family collapse is separate'
    save(summary,'14_outputs/hrd_named_regime_termination_comparison.csv')
    save(events,'04_regimes_constitutions/hrd_terminations_with_pre_year_classification.csv')
    save(risk,'14_outputs/hrd_risk_country_year_classification_audit.csv')
    return summary

def crisis_responses(v,b):
    rr=read('06_shocks/reinhart_native_crisis_year.csv');rr.CC3=rr.CC3.str.strip()
    # No fuzzy name joins: exact ISO3 key, then year-specific V-Dem ID/COW mapping.
    vv=v[['country_id','country_name','country_text_id','COWcode','year','e_gdppc','v2clkill','v2x_clphy','v2x_polyarchy','v2reginfo','v2regidnr']].copy()
    assert not vv.duplicated(['country_text_id','year']).any()
    d=rr.merge(vv,left_on=['CC3','year'],right_on=['country_text_id','year'],how='left',validate='one_to_one')
    pre=b[['ccode','year','democracy']].copy();pre.year=pre.year+1
    d=d.merge(pre,left_on=['COWcode','year'],right_on=['ccode','year'],how='left',validate='many_to_one')
    d=d.rename(columns={'democracy':'pre_year_democracy'})
    save(d[['CC3','Country','year','country_id','country_name','COWcode','pre_year_democracy','source_excel_row']],
         '03_entity_crosswalk/reinhart_vdem_bmr_year_identity_audit.csv')
    banks=d.set_index(['CC3','year'])['Banking Crisis'].to_dict()
    vdict=vv.set_index(['country_text_id','year']).to_dict('index')
    bdict=b.set_index(['ccode','year']).democracy.to_dict()
    pipe=read('14_outputs/pipe_coup_classification_outcomes_and_intervention_audit.csv')
    pkey=pipe[pipe.eligible_independent_source_unit.eq(True)].drop_duplicates(['bmr_join_code','year']).set_index(['bmr_join_code','year']).to_dict('index')
    outcomes=[];observations=[]
    # Source headers contain spaces; use series lookup to retain exact column names.
    for _,x in d.iterrows():
        y=int(x.year);iso=x.CC3
        if not (x['Banking Crisis']==1 and banks.get((iso,y-1))==0):continue
        rid=f'RR-BANK-{iso}-{y}'
        base=vdict.get((iso,y-1),{}).get('e_gdppc',np.nan)
        pre_named_regime=vdict.get((iso,y-1),{}).get('v2reginfo',np.nan)
        o=dict(response_id=rid,CC3=iso,country=x.Country,year=y,period=era(y),source_excel_row=x.source_excel_row,
               country_id=x.country_id,COWcode=x.COWcode,pre_year_democracy=x.pre_year_democracy,
               pre_shock_GDPpc=base,pre_year_named_regime=pre_named_regime,onset_rule='banking=1 after an observed preceding banking=0 year',
               source_ids='N-RR|S-VDEMF|S-BMR|N-PIPE',causal_effect_identified=0,
               GDP_source_note='V-Dem e_gdppc is a Fariss et al.2021 latent-model point estimate; no new interpolation here')
        first_bank_end=None;first_gdp=None
        bankpath_known=True;gdppath_known=True
        for k in range(0,11):
            yr=y+k;state=banks.get((iso,yr),np.nan);cx=vdict.get((iso,yr),{})
            gdp=cx.get('e_gdppc',np.nan)
            if pd.isna(gdp):gdppath_known=False
            if pd.isna(state):bankpath_known=False
            if first_bank_end is None and state==0 and bankpath_known:first_bank_end=k
            if first_gdp is None and pd.notna(base) and base>0 and pd.notna(gdp) and gdp>=base:first_gdp=k
            observations.append(dict(response_id=rid,year=yr,years_after_onset=k,banking_crisis=state,
                GDPpc=gdp,GDPpc_relative_to_pre_shock=gdp/base if pd.notna(base) and base>0 and pd.notna(gdp) else np.nan,
                democracy_BMR=bdict.get((x.COWcode,yr),np.nan),physical_integrity=cx.get('v2x_clphy',np.nan),
                political_killings_ordinal=cx.get('v2clkill',np.nan),named_regime=cx.get('v2reginfo',np.nan),source_ids='N-RR|S-VDEMF|S-BMR'))
        o['years_to_source_banking_exit_within10']=first_bank_end
        o['source_banking_exit_status']='observed_first_zero' if first_bank_end is not None else ('right_censored_at10' if bankpath_known else 'missing_or_source_end_before10')
        o['years_to_GDPpc_baseline_within10']=first_gdp
        o['GDP_baseline_status']='modeled_source_series_crosses_pre_shock_value' if first_gdp is not None else ('no_pre_shock_baseline' if pd.isna(base) else ('not_crossed_in_complete10year_window' if gdppath_known else 'missing_or_source_end_before10'))
        for k in [1,5,10]:
            o[f'democracy_at_{k}']=bdict.get((x.COWcode,y+k),np.nan)
            o[f'all_annual_BMR_same_family_through_{k}']=int(all(bdict.get((x.COWcode,y+t))==x.pre_year_democracy for t in range(k+1))) if pd.notna(x.pre_year_democracy) and all(pd.notna(bdict.get((x.COWcode,y+t),np.nan)) for t in range(k+1)) else np.nan
            named=[vdict.get((iso,y+t),{}).get('v2reginfo',np.nan) for t in range(k+1)]
            o[f'all_annual_same_named_regime_through_{k}']=int(all(z==pre_named_regime for z in named)) if pd.notna(pre_named_regime) and all(pd.notna(z) for z in named) else np.nan
        gov=[pkey.get((x.COWcode,y+t),{}) for t in [0,1]]
        o['constitutional_first_exit_observed_onset_or_nextyear']=int(any(z.get('mexit')==3 for z in gov)) if any(pd.notna(z.get('mexit',np.nan)) for z in gov) else np.nan
        o['successful_coups_onset_or_nextyear']=sum(z.get('coups_adjudicated',0) for z in gov) if all(pd.notna(z.get('coups_adjudicated',np.nan)) for z in gov) else np.nan
        o['post_shock_outcome_note']='separate components; routine first exit does not prove complete lawful government turnover or social recovery'
        outcomes.append(o)
    out=pd.DataFrame(outcomes);save(out,'08_costs_recovery/banking_onset_response_records.csv')
    save(pd.DataFrame(observations),'08_costs_recovery/banking_onset_yearly_recovery_components.csv')
    summaries=[]
    for (per,cl),g in out.dropna(subset=['pre_year_democracy']).groupby(['period','pre_year_democracy']):
        summaries.append(dict(period=per,pre_year_democracy=cl,onsets=len(g),
             same_family_at5_observed=g.all_annual_BMR_same_family_through_5.notna().sum(),
             same_family_continuously_through5=g.all_annual_BMR_same_family_through_5.sum(),
             GDP_baseline_observed=g.pre_shock_GDPpc.notna().sum(),
             source_banking_exit_observed=g.years_to_source_banking_exit_within10.notna().sum(),
             descriptive_only=1))
    save(pd.DataFrame(summaries),'14_outputs/banking_shock_response_coverage_by_period.csv')
    return out

def restoration(b):
    spells=[];events=[]
    for code,g in b.groupby('ccode'):
        g=g.sort_values('year');run=[];last=None
        for x in g.itertuples():
            val=x.democracy
            if pd.isna(val):
                if run:spells.append(run);run=[]
                last=x;continue
            if run and (x.year!=last.year+1 or val!=last.democracy):spells.append(run);run=[]
            run.append(x);last=x
        if run:spells.append(run)
    rows=[]
    for i,s in enumerate(spells):
        x=s[0];end=s[-1];rows.append(dict(spell_id=f'BMR-{int(x.ccode)}-{x.year}',ccode=x.ccode,country=x.country,
            democracy=x.democracy,start_year=x.year,end_year=end.year,observed_years=len(s),
            period_start=era(x.year),source_id='S-BMR',unit='binary regime-family episode; not government or named authoritarian regime'))
    df=pd.DataFrame(rows);save(df,'04_regimes_constitutions/bmr_binary_regime_family_episodes.csv')
    for code,g in df.groupby('ccode',sort=False):
        z=list(g.sort_values('start_year').to_dict('records'))
        for i,x in enumerate(z):
            if x['democracy']!=0 or i==0:continue
            prev=z[i-1]
            if prev['democracy']!=1 or prev['end_year']+1!=x['start_year']:continue
            nxt=z[i+1] if i+1<len(z) else None
            restored=bool(nxt and nxt['democracy']==1 and nxt['start_year']==x['end_year']+1)
            events.append(dict(interruption_id=x['spell_id'],ccode=code,country=x['country'],
                interruption_year=x['start_year'],period=era(x['start_year']),preceding_democratic_observed_years=prev['observed_years'],
                restoration_year=nxt['start_year'] if restored else None,
                observed_interruption_years=x['observed_years'],restoration_observed=restored,
                right_censored_or_entity_series_end=not restored,source_id='S-BMR',
                level='binary regime family; a new constitution may accompany restoration; social recovery separate'))
    result=pd.DataFrame(events);save(result,'08_costs_recovery/bmr_democratic_interruption_and_restoration_records.csv')
    return result

def context(v):
    context_cols=['e_gdppc','e_gdp','e_pop','e_gdppc_sd','e_gdp_sd','e_pop_sd','e_miinflat','e_miurbani','e_peaveduc','v3stnatbank','v3ststeecap','v3stcensus','v3ststatag','v3ststybpub','v3ststruccen','v3serfdeju','v3clslavery']
    context_cols=[c for c in context_cols if c in v]
    c=v[['country_id','country_name','country_text_id','year','period','source_row','source_id']+context_cols].copy()
    c['unit_note']='native units in V-Dem codebook; e_ series are third-party series with separate citations'
    c['source_interpolation_note']='e_gdppc/GDP/pop and education contain source-authored modeled/interpolated/extrapolated values; not all annual primary observations'
    save(c,'09_context/historical_material_and_administrative_context.csv')
    cc=[x for x in v if x.startswith(('v3ca','v3civi','v3pe','v3st')) and not x.endswith(('_nr','_sd','_codelow','_codehigh'))]
    cc=list(dict.fromkeys([x for x in ['v2caviol','v2cagenmob','v2clkill','v2cltort','v2x_clphy','v3cademmob','v3caconmob']+cc if x in v]))
    save(v[['country_id','country_name','year','period','source_row','source_id']+cc],
         '06_shocks/historical_contention_coercion_and_state_capacity.csv')
    return len(c),cc

def prior_period_counts():
    inventory=[]
    for path,datecol,sourcecol in [
        ('prior_release/04_regime_spells/constitutional_events.csv','event_date','source_ids'),
        ('prior_release/05_governments_leaders/leader_spells.csv','start_date','source_ids'),
        ('prior_release/06_shocks/historical_war_participation.csv','first_participation_start','source_id')]:
        d=read(path)
        if datecol not in d:continue
        d['period']=pd.to_numeric(d[datecol].astype(str).str.extract(r'^(\d{4})')[0],errors='coerce').map(era)
        save(d,'14_outputs/prior_historical_layers/'+Path(path).name)
        for p,g in d.groupby('period'):inventory.append(dict(path=path,period=p,records=len(g),date_field=datecol))
    save(pd.DataFrame(inventory),'13_quality_control/prior_historical_tables_period_counts.csv')

def main():
    v=read('14_outputs/vdem_historical_multidomain_year.csv');b=bmr()
    counts=entities(v);print('entities',counts,flush=True)
    coup=coup_comparisons(b);print(coup.to_string(index=False),flush=True)
    hr=hrd_comparisons(v,b);print('HRD',hr.to_string(index=False),flush=True)
    cr=crisis_responses(v,b);print('bank onsets',len(cr),flush=True)
    re=restoration(pd.read_csv(old_raw('01_raw_sources/datasets/democracy-v4.0.csv')));print('restorations',len(re),int(re.restoration_observed.sum()),flush=True)
    c=context(v);prior_period_counts()
    (ROOT/'13_quality_control/historical_analysis_summary.json').write_text(json.dumps(
         {'vdem_entities':counts[0],'pre1789_HRD_overlap_spells':counts[1],'banking_onsets':len(cr),
          'democratic_interruptions_BMR':len(re),'observed_restorations_BMR':int(re.restoration_observed.sum()),
          'context_rows':c[0],'contention_context_fields':c[1]},indent=2))

if __name__=='__main__':main()
