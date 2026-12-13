"""Recover physical industrial indicators and their original cell-level sources."""
import io,json,zipfile
import numpy as np
import pandas as pd
from build_historical_layers import ROOT,old_raw,save,era
from analyze_historical_cohorts import read,bmr

def main():
    with zipfile.ZipFile(old_raw('01_raw_sources/datasets/COW_NMC_v7.zip')) as z:
        (ROOT/'01_raw_sources/codebooks/NMC_Documentation_v7.pdf').write_bytes(z.read('NMCv7/NMC_Documentation_v7.pdf'))
        with zipfile.ZipFile(io.BytesIO(z.read('NMCv7/NMC-v7-supplemental.zip'))) as zz:
            member='NMC-70-wsupplementary.csv';d=pd.read_csv(zz.open(member),encoding='latin1')
    d['source_id']='S-NMC';d['source_row']=d.index+2
    d['source_member']='NMCv7/NMC-v7-supplemental.zip!'+member
    d['period']=d.year.map(era)
    d['decoding_note']='reversible latin1 decoding of source extended bytes; original CSV remains unchanged in frozen nested archive'
    save(d,'09_context/nmc_v7_native_values_sources_notes_quality.csv')
    q=d.copy();values=['milex','milper','irst','pec','tpop','upop','cinc']
    for c in values:
        q[c]=pd.to_numeric(q[c],errors='coerce').where(pd.to_numeric(q[c],errors='coerce').ge(0))
    q['native_urban_population_share']=q.upop/q.tpop.where(q.tpop.gt(0))
    q['industrialization_note']='iron/steel production and primary energy consumption are physical production/use indicators; neither is a complete industrialization measure; CINC not used as a substitute'
    q['source_estimation_note']='original per-variable source, note, quality and anomaly fields retained; historical reconstruction and estimates remain source estimates'
    save(q,'09_context/nmc_v7_analysis_values_with_provenance.csv')
    v=read('14_outputs/vdem_historical_multidomain_year.csv',usecols=['country_id','country_name','country_text_id','COWcode','year'])
    dupe=v.COWcode.notna()&v.duplicated(['COWcode','year'],keep=False)
    save(v[dupe],'13_quality_control/nmc_vdem_ambiguous_country_year_keys.csv')
    keys=v[v.COWcode.notna()&~dupe]
    j=q.merge(keys,left_on=['ccode','year'],right_on=['COWcode','year'],how='left',validate='one_to_one')
    j=j.merge(bmr()[['ccode','year','democracy']],on=['ccode','year'],how='left',validate='many_to_one')
    save(j,'09_context/nmc_vdem_bmr_context_join.csv')
    v=read('14_outputs/vdem_historical_multidomain_year.csv',usecols=['country_id','country_name','country_text_id','COWcode','year','v2x_regime','e_boix_regime','source_row'])
    v=v.merge(bmr()[['ccode','year','democracy','bmr_native_ccode','identifier_mapping_basis']],left_on=['COWcode','year'],right_on=['ccode','year'],how='left',validate='many_to_one')
    v['row_democratic_family']=v.v2x_regime.ge(2).where(v.v2x_regime.notna())
    v['regime_classification_disagreement']=v.row_democratic_family.ne(v.democracy).where(v.row_democratic_family.notna()&v.democracy.notna())
    v['note']='contemporaneous source classifications retained; no agreement forced; analytical pre-shock classifications are lagged separately'
    save(v,'04_regimes_constitutions/row_bmr_source_classification_comparison.csv')
    save(v[v.regime_classification_disagreement.eq(True)],'04_regimes_constitutions/row_bmr_disagreement_records.csv')
    summary=dict(nmc_records=len(d),nmc_first_year=int(d.year.min()),nmc_last_year=int(d.year.max()),nmc_source_units=int(d.ccode.nunique()),
        source_quality_fields=[c for c in d if 'quality' in c or 'anomaly' in c],ambiguous_vdem_keys_excluded=int(dupe.sum()),
        vdem_entity_links=int(j.country_id.notna().sum()),row_bmr_disagreements=int(v.regime_classification_disagreement.eq(True).sum()))
    (ROOT/'13_quality_control/material_context_summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
