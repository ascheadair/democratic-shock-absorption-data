"""Historical mass mobilization, with explicit researched-zero coverage."""
import io,json,zipfile
import pandas as pd
import numpy as np
from build_historical_layers import ROOT,R,era,save,decode_stata,old_raw,bmr_identity_layer

def main():
    z=zipfile.ZipFile(R/'OMG_Stata_v1.zip')
    raw=z.read('Stata/omg.dta')
    d,numeric,labels=decode_stata(raw)
    # These are numeric identifiers, not labels used as country names.
    for c in ['country_id','location_country_id','target_country_id']:
        if c in numeric:d[c]=numeric[c]
    d=d.copy()
    d['source_id']='N-OMG-STATA';d['source_member']='Stata/omg.dta';d['source_row']=d.index+1
    d['period_start']=d.start_year.map(era)
    d['source_reference_note']='native sources and country coding documents preserved; not all underlying works independently read'
    save(d,'06_shocks/omg_native_campaign_phases.csv')
    save(numeric.assign(source_id='N-OMG-STATA',source_row=numeric.index+1),'06_shocks/omg_native_numeric_campaign_phases.csv')
    (ROOT/'02_source_registry/OMG_native_value_labels.json').write_text(json.dumps({k:{str(a):b for a,b in m.items()} for k,m in labels.items()},indent=2,default=str,ensure_ascii=False))
    cov=pd.read_stata(io.BytesIO(z.read('Stata/omg_coverage.dta')),convert_categoricals=False)
    cov['source_id']='N-OMG-STATA';cov['source_member']='Stata/omg_coverage.dta';cov['source_row']=cov.index+1
    save(cov,'13_quality_control/omg_author_country_coverage.csv')
    with zipfile.ZipFile(R/'OMG_csv_v1.zip') as csvz:
        name='csv/cy_omg.csv'
        head=pd.read_csv(csvz.open(name),nrows=0).columns.tolist()
        # Provider appended a separate V-Dem vintage. Do not silently substitute
        # that vintage for the frozen v16 source; preserve it in the raw archive.
        cutoff=head.index('country_text_id')
        keep=head[:cutoff]
        cy=pd.read_csv(csvz.open(name),usecols=keep,low_memory=False)
        cy['source_row']=cy.index+2;cy['source_id']='N-OMG';cy['source_member']=name
        cy['period']=cy.year.map(era)
        cy=cy.merge(cov[['country_id','coverage_start','coverage_end','historical','contemporary']],on='country_id',how='left',validate='many_to_one')
        cy['within_author_researched_window']=cy.year.ge(cy.coverage_start)&cy.year.le(cy.coverage_end)
        cy['zero_interpretation']='zero is admissible only inside author-researched country coverage; not a census of every small protest'
        save(cy,'06_shocks/omg_native_researched_country_year.csv')
        myname='csv/omg_my.csv'
        headmy=pd.read_csv(csvz.open(myname),nrows=0).columns.tolist()
        keepmy=headmy[:headmy.index('country_text_id')]
        my=pd.read_csv(csvz.open(myname),usecols=keepmy,low_memory=False)
        my['source_id']='N-OMG';my['source_member']=myname;my['source_row']=my.index+2;my['period']=my.year.map(era)
        save(my,'06_shocks/omg_native_movement_year.csv')
    vd=pd.read_csv(ROOT/'14_outputs/vdem_historical_multidomain_year.csv',usecols=['country_id','country_name','year','COWcode','v2regidnr','v2x_polyarchy','v2clkill','v2x_clphy'],na_values=['NA_unresolved'])
    pre=vd.copy();pre.year=pre.year+1;pre=pre.rename(columns={c:'pre_'+c for c in pre if c not in ['country_id','year']})
    j=cy.merge(pre,on=['country_id','year'],how='left',validate='one_to_one')
    b=bmr_identity_layer(pd.read_csv(old_raw('01_raw_sources/datasets/democracy-v4.0.csv')))
    bp=b[['ccode','year','democracy']].copy();bp.year=bp.year+1
    j=j.merge(bp.rename(columns={'democracy':'pre_BMR_democracy'}),left_on=['pre_COWcode','year'],right_on=['ccode','year'],how='left',validate='many_to_one')
    post=vd[['country_id','year','v2regidnr','v2x_polyarchy','v2clkill','v2x_clphy']].copy();post.year=post.year-1
    post=post.rename(columns={c:'following_'+c for c in post if c not in ['country_id','year']})
    j=j.merge(post,on=['country_id','year'],how='left',validate='one_to_one')
    j['named_regime_id_changed_pre_to_following']=np.where(j.pre_v2regidnr.notna()&j.following_v2regidnr.notna(),j.pre_v2regidnr.ne(j.following_v2regidnr).astype(int),np.nan)
    j['inferential_limit']='movement-active year, not exogenous shock; may be response to prior regime failure; neither association nor causality estimated here'
    save(j,'14_outputs/omg_mobilization_preclassification_response_components.csv')
    summary=[]
    for per,g in cy[cy.within_author_researched_window].groupby('period'):
        summary.append(dict(period=per,researched_country_years=len(g),countries=g.country_id.nunique(),
            active_movement_country_years=int(g.count_movements.gt(0).sum()),
            researched_no_large_campaign_years=int(g.count_movements.eq(0).sum()),
            first_year=int(g.year.min()),last_year=int(g.year.max())))
    save(pd.DataFrame(summary),'13_quality_control/omg_researched_coverage_by_period.csv')
    summary={'native_phases':len(d),'unique_campaign_ids':d.campaign_id.nunique(),
        'unique_country_free_campaign_ids':d.country_free_campaign_id.nunique(),
        'native_phase_countries':d.country_id.nunique(),'author_coverage_countries':len(cov),
        'phases_start_before1900':int(d.start_year.lt(1900).sum()),
        'phases_start_before1789':int(d.start_year.lt(1789).sum()),
        'country_years_in_file':len(cy),'rows_within_author_window':int(cy.within_author_researched_window.sum()),
        'movement_year_rows':len(my),'source_documents_preserved':'N-OMG-DOCS original archive plus derived paragraph text',
        'count_discrepancy_note':'downloaded v1 files contain1809 phases; codebook describes1805; paper abstract1452 campaigns. Preserve releases and report actual counts.'}
    (ROOT/'13_quality_control/omg_import_summary.json').write_text(json.dumps(summary,indent=2,default=int))
    print(json.dumps(summary,indent=2,default=int))

if __name__=='__main__':main()
