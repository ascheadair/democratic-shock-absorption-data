"""Import original historical sources while preserving their units and missingness."""
from pathlib import Path
import io,json,zipfile,hashlib,re
import numpy as np
import pandas as pd
from build_historical_layers import ROOT,R,era,save

def famine():
    z=zipfile.ZipFile(R/'FamineWatch_d2f14b52.zip')
    member=next(n for n in z.namelist() if n.endswith('/data/faminewatch_events.csv'))
    d=pd.read_csv(z.open(member),keep_default_na=False)
    d['source_id']='N-FAMINE-CATALOG';d['source_member']=member;d['source_row']=d.index+2
    d['period_start']=pd.to_numeric(d.start_year,errors='coerce').map(era)
    d['catalogue_not_exhaustive']=1
    save(d,'06_shocks/faminewatch_native_events.csv')
    save(d[pd.to_numeric(d.end_year,errors='coerce').ge(1775)&pd.to_numeric(d.start_year,errors='coerce').le(2025)],
         '06_shocks/faminewatch_modern_overlap_events.csv')
    save(d[pd.to_numeric(d.start_year,errors='coerce').lt(1775)],'10_premodern/faminewatch_premodern_events.csv')
    # Keep underlying region-year series as distinct products, never expand interval
    # events into artificial independent events or treat overlaps as separate deaths.
    for name in z.namelist():
        if name.endswith(('.md','.bib')) or '/data/references.csv' in name or 'LICENSE' in name:
            p=ROOT/'01_raw_sources/codebooks'/('FamineWatch_'+Path(name).name)
            p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(name))
        if '/data/' in name and name.endswith('.csv') and name!=member:
            try:q=pd.read_csv(z.open(name),keep_default_na=False)
            except (UnicodeError,pd.errors.ParserError):continue
            q['source_id']='N-FAMINE-CATALOG';q['source_member']=name;q['source_row']=q.index+2
            save(q,'06_shocks/famine_underlying/'+Path(name).name)
    return {'events':len(d),'modern_overlap':int((pd.to_numeric(d.end_year,errors='coerce').ge(1775)&pd.to_numeric(d.start_year,errors='coerce').le(2025)).sum()),
            'verification_status':d.verification_status.value_counts().to_dict()}

def brecke():
    d=pd.read_excel(R/'Brecke_Conflict_Catalog_18_vars.xlsx')
    d['source_id']='N-BRECKE';d['source_excel_row']=d.index+2
    d['record_id']=['BRECKE-'+str(i+1).zfill(4) for i in range(len(d))]
    d['period_start']=d.StartYear.map(era);d['unfinished_catalogue']=1
    d['missing_death_estimate_not_zero']=d.TotalFatalities.isna().astype(int)
    d['unit_note']='conflict, not country participation; actor names require adjudication before entity join'
    save(d,'06_shocks/brecke_native_conflicts.csv')
    modern=d[(d.EndYear.fillna(d.StartYear)>=1775)&d.StartYear.le(2025)]
    save(modern,'06_shocks/brecke_modern_overlap_conflicts.csv')
    save(d[d.StartYear.lt(1775)],'10_premodern/brecke_premodern_conflicts.csv')
    return {'conflicts':len(d),'modern_overlap_conflicts':len(modern),'premodern_start_conflicts':int(d.StartYear.lt(1775).sum()),
            'first_year':int(d.StartYear.min()),'last_year':int(d.StartYear.max()),'known_total_deaths_records':int(d.TotalFatalities.notna().sum())}

def downes():
    outputs={}
    for fn,sid,dest in [
        ('Downes_FIRC_civilwar_2022.dta','N-FIRC-CW','07_interventions/downes_firc_native_country_year.csv'),
        ('Downes_irregular_leaderyear.dta','N-FIRC-LEADYEAR','05_governments_leaders/downes_native_leader_year.csv'),
        ('Downes_irregular_leaderspell.dta','N-FIRC-LEADSPELL','05_governments_leaders/downes_native_leader_spells.csv'),
        ('Downes_civilian_victimization.dta','N-CIVILIAN-WAR','08_costs_recovery/downes_native_civilian_victimization.csv')]:
        rd=pd.read_stata(R/fn,convert_categoricals=False,iterator=True);d=rd.read()
        d['source_id']=sid;d['source_row']=d.index+1
        year='yrstart' if 'yrstart' in d else 'year'
        d['period']=d[year].map(era)
        save(d,dest)
        outputs[sid]={'rows':len(d),'first_year':float(d[year].min()),'last_year':float(d[year].max())}
        (ROOT/'02_source_registry'/(sid+'_stata_metadata.json')).write_text(json.dumps(
             {'variable_labels':rd.variable_labels(),'value_labels':rd.value_labels()},default=str,indent=2))
        if sid=='N-FIRC-CW':
            ev=d[d.abdfirctarg.eq(1)].copy()
            ev['event_id']=['DOWNES-FIRC-'+str(int(x.ccode2))+'-'+str(int(x.year)) for x in ev.itertuples()]
            ev['event_unit']='target-state-year; multiple within-year actions are not separately counted'
            save(ev,'07_interventions/downes_firc_target_years.csv')
            occ=d[d.occ_wexplus.eq(1)].copy();occ['measure']='author occupation extension, coverage and codebook retained'
            save(occ,'07_interventions/downes_occupation_years.csv')
            save(d[d.cw1000on2014.eq(1)],'06_shocks/downes_civilwar_onset_years.csv')
            outputs[sid]['firc_target_years']=len(ev)
            outputs[sid]['civilwar_onset_years']=int(d.cw1000on2014.eq(1).sum())
        elif sid=='N-CIVILIAN-WAR':
            d['cost_measure_note']='civilian deaths attributed to belligerent actions; not all victims resident in belligerent state'
            save(d,'08_costs_recovery/downes_civilian_cost_records.csv')
            outputs[sid]['known_medium_death_estimates']=int(d.ckallmed.notna().sum())
    return outputs

def crisisdb():
    z=zipfile.ZipFile(R/'CrisisDB_version251233.zip')
    # Byte-for-byte extracted files are cross-checked against Dryad SHA256 metadata.
    metas=json.loads((ROOT/'01_raw_sources/web_snapshots/CrisisDB_files_metadata.json').read_text())
    hashes={x['path']:x['digest'] for x in metas['_embedded']['stash:files']}
    checks=[]
    for name in z.namelist():
        raw=z.read(name);p=ROOT/'01_raw_sources/codebooks'/('CrisisDB_'+name);p.write_bytes(raw)
        digest=hashlib.sha256(raw).hexdigest()
        expected=hashes.get(name)
        checks.append({'name':name,'sha256':digest,'dryad_digest':expected,'match':digest==expected})
    (ROOT/'13_quality_control/crisisdb_original_file_hash_checks.json').write_text(json.dumps(checks,indent=2))
    name='Data_from_Navigating_Polycrisis.csv'
    # Latin1 is a reversible byte mapping. Original text has mixed/unspecified
    # extended characters; dates and native variable codes remain exact ASCII.
    d=pd.read_csv(z.open(name),encoding='latin1',keep_default_na=False)
    d=d[d['Polity.Name'].str.strip().ne('')].copy()
    d['source_id']='N-CRISISDB-ZIP';d['source_member']=name;d['source_row']=d.index+2
    d['record_id']=['CRISISDB-'+str(i+1).zfill(3) for i in d.index]
    d['unit_note']='selected crisis case; no noncrisis population denominator'
    d['encoding_note']='latin1 reversible decoding; original mixed extended characters retained in raw file'
    # A polity beginning before1775 can experience a nineteenth-century crisis.
    # Classify the crisis's own century range, never the polity founding year.
    def roman(s):
        val={'I':1,'V':5,'X':10,'L':50,'C':100};total=0;last=0
        for ch in s[::-1]:
            n=val[ch];total+=-n if n<last else n;last=max(last,n)
        return total
    intervals=[]
    for text in d['Crisis.Period']:
        t=str(text).strip();parts=re.findall(r'[IVXLC]+',t)
        nums=[roman(x) for x in parts];bce='bce' in t.lower() or t.startswith('-')
        note='native century label; no exact event year inferred'
        if t.startswith('-'):note+='; leading minus interpreted as BCE, explicitly flagged'
        if not nums or (not bce and len(nums)>1 and nums[0]>nums[-1]):
            intervals.append((np.nan,np.nan,'unresolved_native_date_conflict',note));continue
        lo,hi=min(nums),max(nums)
        first,last=(-100*hi,-100*(lo-1)-1) if bce else ((lo-1)*100+1,hi*100)
        scope='strictly_pre1775' if last<1775 else ('strictly_modern' if first>=1775 else 'straddles_1775_at_source_precision')
        intervals.append((first,last,scope,note))
    d[['crisis_year_lower_bound','crisis_year_upper_bound','crisis_temporal_scope','date_interpretation_note']]=pd.DataFrame(intervals,index=d.index)
    save(d,'10_premodern/crisisdb_all_native_cases.csv')
    save(d[pd.to_numeric(d['Polity.Date.From'],errors='coerce').lt(1775)],'10_premodern/crisisdb_pre1775_polity_cases.csv')
    save(d[d.crisis_temporal_scope.eq('strictly_pre1775')],'10_premodern/crisisdb_strict_pre1775_crisis_cases.csv')
    save(d[~d.crisis_temporal_scope.eq('strictly_pre1775')],'06_shocks/crisisdb_modern_straddling_and_unresolved_cases.csv')
    vars=['decline','collapse','epidemic','downw.mob','extermination','uprising','civil.war','century.plus','fragmentation','capital','conquest','assassin','depose']
    long=d.melt(id_vars=['record_id','Polity.Name','Crisis.Case','Crisis.Period','Notes','References','source_id','source_member','source_row'],
                value_vars=vars,var_name='outcome_variable',value_name='native_value')
    long['value_status']=long.native_value.map({'1':'present','0':'absent','1.inf':'inferred_present','0.inf':'inferred_absent','U.susp':'unknown'})
    long['source_references_retained_not_independently_retrieved']=1
    save(long,'10_premodern/crisisdb_outcomes_long.csv')
    return {'crisis_cases':len(d),'polities':d['Polity.Name'].nunique(),'native_outcome_records':len(long),'native_codes':long.native_value.value_counts().to_dict()}

def smith():
    tables={}
    for suffix,sid,dest in [
        ('Rulers_1000_1799','N-SMITH-RULERS','smith_rulers'),
        ('Dynasties_1000_1799','N-SMITH-DYN','smith_dynasties'),
        ('Polity_Century_1000_1800','N-SMITH-POLITY','smith_polity_centuries')]:
        d=pd.read_csv(R/('Smith_Eurasian_'+suffix+'.csv'),encoding='cp1252')
        d['source_id']=sid;d['source_row']=d.index+2
        d['native_truhart_id']=d.truhart_id
        d['source_native_unit_id']='SMITH-TRUHART-'+d.truhart_id.astype(str)
        save(d,'10_premodern/'+dest+'_native.csv');tables[dest]=d
    rulers=tables['smith_rulers']
    rulers['analysis_start']=rulers.start_year.clip(lower=1000)
    rulers['analysis_end']=rulers.end_year.clip(upper=1775)
    rulers['pre1775_exposure_years']=(rulers.analysis_end-rulers.analysis_start).clip(lower=0)
    rulers['deposition_observed_pre1775']=rulers.deposed.eq(1)&rulers.end_year.lt(1775)
    rulers['modern_overlap']=rulers.end_year.ge(1775)&rulers.start_year.le(2025)
    rulers['right_boundary_note']='end_year=1775+ is censored in premodern analysis; co-ruler years may overlap'
    save(rulers,'10_premodern/smith_rulers_with_period_censoring.csv')
    save(rulers[rulers.modern_overlap],'05_governments_leaders/smith_early_modern_ruler_overlaps.csv')
    # Same-year rulers must not disappear: they include many depositions.
    # Bounds reflect unknown dates within the reported calendar years; they are
    # measurement bounds, not confidence intervals. Co-rulers may overlap.
    rulers['exposure_lower_from_year_precision']=(np.minimum(rulers.end_year,1775)-np.maximum(rulers.start_year+1,1000)).clip(lower=0)
    rulers['exposure_upper_from_year_precision']=(np.minimum(rulers.end_year+1,1775)-np.maximum(rulers.start_year,1000)).clip(lower=0)
    rulers['author_zero_to_one_sensitivity_exposure']=rulers.pre1775_exposure_years+((rulers.duration.eq(0))&rulers.start_year.lt(1775)&rulers.end_year.ge(1000)).astype(int)
    save(rulers,'10_premodern/smith_rulers_with_period_censoring.csv')
    q=rulers[rulers.start_year.lt(1775)&rulers.end_year.ge(1000)].copy()
    s=q.groupby(['core_region','father_to_son'],dropna=False).agg(ruler_spells=('ruler','size'),
        ruler_years_calendar_difference=('pre1775_exposure_years','sum'),domestic_depositions=('deposition_observed_pre1775','sum'),
        exposure_lower=('exposure_lower_from_year_precision','sum'),exposure_upper=('exposure_upper_from_year_precision','sum'),
        author_zero_to_one_exposure=('author_zero_to_one_sensitivity_exposure','sum')).reset_index()
    s['rate_lower_from_year_precision']=1000*s.domestic_depositions/s.exposure_upper
    s['rate_upper_from_year_precision']=1000*s.domestic_depositions/s.exposure_lower
    s['rate_author_zero_to_one_sensitivity']=1000*s.domestic_depositions/s.author_zero_to_one_exposure
    s['inference_limit']='descriptive ruler exposure; not polity failure hazard or modern democracy comparison'
    save(s,'14_outputs/premodern_smith_deposition_summary.csv')
    dyn=tables['smith_dynasties'];dyn['start_period']=dyn.dyn_start.map(era);dyn['end_period']=dyn.dyn_end.map(era)
    dyn['dynasty_replacement_is_not_same_as_civilization_extinction']=1
    save(dyn,'10_premodern/smith_dynasty_continuity_and_conquest.csv')
    return {'ruler_records':len(rulers),'dynasty_records':len(dyn),'polity_century_records':len(tables['smith_polity_centuries']),
            'ruler_polities':rulers.polity_name.nunique(),'pre1775_ruler_years':float(q.pre1775_exposure_years.sum()),
            'pre1775_domestic_depositions':int(q.deposition_observed_pre1775.sum()),
            'pre1775_zero_native_duration_spells':int(q.duration.eq(0).sum()),
            'pre1775_exposure_lower':float(q.exposure_lower_from_year_precision.sum()),
            'pre1775_exposure_upper':float(q.exposure_upper_from_year_precision.sum()),
            'modern_overlap_rulers':int(rulers.modern_overlap.sum()),
            'regions':rulers.core_region.value_counts().to_dict()}

def main():
    out={}
    for f in [famine,brecke,downes,crisisdb,smith]:
        out[f.__name__]=f();print(f.__name__,json.dumps(out[f.__name__],default=str),flush=True)
    (ROOT/'13_quality_control/expanded_source_import_summary.json').write_text(json.dumps(out,indent=2,default=str))

if __name__=='__main__':main()
