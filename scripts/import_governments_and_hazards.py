"""Cabinet spells, coalitions, disaster events and epidemic observations.

Native source objects are retained. No modern territorial label is silently
converted into an eighteenth-century sovereign state.
"""
from pathlib import Path
from html import unescape
from datetime import datetime
import json,re
import numpy as np
import pandas as pd
from build_historical_layers import ROOT,R,era,save

def text(s):return unescape(re.sub('<[^>]+>',' ',s)).strip()
def normalized(s):return ' '.join(text(s).split())
def dmy(s):
    try:return datetime.strptime(s.strip(),'%d/%m/%Y').date().isoformat()
    except (ValueError,AttributeError):return None

def hcab():
    d=pd.read_csv(R/'HCAB2_cabinets.csv',sep=';')
    d['source_id']='N-HCAB';d['source_row']=d.index+2;d['government_id']='HCAB-'+d.cab_id.astype(str)
    d['year']=pd.to_datetime(d.date_in).dt.year;d['period']=d.year.map(era)
    d['selection_note']='20 European democratic systems, principally1919–1945, Netherlands boundary1918, France extension1958; not authoritarian comparison sample'
    d['change_definition']='PM identity, set of governing parties, or general election; minister reshuffles alone excluded'
    save(d,'05_governments_leaders/hcab_native_cabinet_spells.csv')
    rows=[]
    for _,x in d.iterrows():
        for i in range(1,10):
            if pd.isna(x.get('cab_party_'+str(i))):continue
            rows.append(dict(government_id=x.government_id,country=x.country,date_in=x.date_in,date_out=x.date_out,
                party=x['cab_party_'+str(i)],party_parlgov_id=x.get('cab_party_parlgov_id_'+str(i)),
                party_seats=x.get('cab_party_seats_'+str(i)),prime_minister_party=x.pm_party,
                source_id='N-HCAB',source_row=x.source_row,source_party_slot=i))
    save(pd.DataFrame(rows),'05_governments_leaders/hcab_ruling_coalition_party_spells.csv')
    return dict(cabinet_spells=len(d),countries=int(d.country.nunique()),coalition_party_spells=len(rows),first_start=d.date_in.min(),last_start=d.date_in.max())

def whogov():
    d=pd.read_csv(R/'WhoGov_UIO_cross_v4.csv',low_memory=False)
    d['source_row']=d.index+2;d['source_id']='N-WHOGOV-UIO-CROSS';d['period']=d.year.map(era)
    d['observation_clock']='annual cabinet snapshot: July,1966 September in original codebook,1970 January; USA extra1963–1965'
    d['not_complete_within_year_turnover_census']=1
    save(d,'05_governments_leaders/whogov_country_year_cabinet_snapshots.csv')
    cols=['year','country_isocode','country_name','id','position','name','party','party_english','whogov_partyid','partyfacts_id','core','minister','leader','classification']
    m=pd.read_csv(R/'WhoGov_UIO_within_v4.csv',usecols=cols,low_memory=False)
    m['source_row']=m.index+2;m['source_id']='N-WHOGOV-UIO-WITHIN';m['period']=m.year.map(era)
    m['unit_note']='person-position annual snapshot; one person can hold multiple positions; not an office spell'
    save(m,'05_governments_leaders/whogov_native_person_position_year.csv')
    parties=m.groupby(['country_isocode','country_name','year','party','whogov_partyid'],dropna=False).agg(
        distinct_nonmissing_person_names=('name','nunique'),position_records=('id','size'),source_first_row=('source_row','min')).reset_index()
    parties['source_id']='N-WHOGOV-UIO-WITHIN';parties['missing_or_unknown_party_not_a_party_family']=1
    save(parties,'05_governments_leaders/whogov_native_party_composition_snapshots.csv')
    # Source explicitly supplies some government dates from other projects.
    # Deduplicate only exact source government identity/date tuples.
    cols=['country_isocode','country_name','govern_name','govern_start_date','govern_end_date']
    g=d[d.govern_name.notna()&d.govern_start_date.notna()].groupby(cols,dropna=False).agg(
        observed_first_year=('year','min'),observed_last_year=('year','max'),source_first_row=('source_row','min')).reset_index()
    g['source_id']='N-WHOGOV-UIO-CROSS';g['not_full_government_universe']=1
    g['lineage_note']='WhoGov imports dates from Doring and Casal Bertoa; not independent corroboration of WGEU/ParlGov'
    save(g,'05_governments_leaders/whogov_source_dated_government_subset.csv')
    return dict(country_years=len(d),countries=int(d.country_isocode.nunique()),person_position_years=len(m),unique_native_record_ids=int(m.id.nunique()),
        distinct_nonmissing_country_person_name_pairs=len(m.dropna(subset=['name'])[['country_isocode','name']].drop_duplicates()),
        source_dated_government_subset=len(g),first_year=int(d.year.min()),last_year=int(d.year.max()))

def wgeu():
    links=json.loads((ROOT/'02_source_registry/WGEU_discovered_cabinet_links.json').read_text())
    chron=[]
    for p in R.glob('WGEU_country_*.html'):
        s=p.read_text();code=p.stem.rsplit('_',1)[-1]
        for m in re.finditer(r'<li[^>]*>\s*<a[^>]*href="[^"]*view=gabinete[^\"]*gabinete=(\d+)"[^>]*>(.*?)</a>\s*<br\s*/?>\s*<span>\(([^)]+)\)</span>',s,re.S):
            chron.append(dict(cabinet_native_id=m[1],country_native_code=code,cabinet_label=normalized(m[2]),start_date_source=dmy(m[3]),
                source_id='N-WGEU-'+code.upper(),source_path=str(p.relative_to(ROOT)),date_precision='day'))
    chron=pd.DataFrame(chron);save(chron,'05_governments_leaders/wgeu_country_cabinet_start_chronologies.csv')
    governments=[];members=[];missing=[]
    for x in links:
        key=x['cabinet_source_id'];p=R/('WGEU_cabinet_'+key+'.html');sid='N-WGEU-CAB-'+key
        if not p.exists():missing.append({**x,'detail_status':'not_acquired'});continue
        s=p.read_text();mark=s.find('class="imperia gabinete')
        if mark<0:missing.append({**x,'detail_status':'no_expected_cabinet_content'});continue
        s=s[mark:];hm=re.search(r'<h2[^>]*>(.*?)</h2>',s,re.S)
        dates=re.findall(r'<span class="fecha">([^<]+)</span>',s)
        start=dmy(dates[0]) if dates else None;end=dmy(dates[1]) if len(dates)>1 else None
        y=int(start[:4]) if start else np.nan
        governments.append(dict(government_id='WGEU-'+key,cabinet_native_id=key,country=x['country'],cabinet_name=normalized(hm[1]) if hm else x['cabinet_label'],
            start_date_source=start,end_date_source=end,year=y,period=era(y),source_id=sid,source_path=str(p.relative_to(ROOT)),
            source_country_id=x['country_source_id'],date_precision='day',
            end_status='source_end_date_after_analysis_cutoff' if end and end>'2025-12-31' else ('source_end_date_reported' if end else 'no_end_date_reported; check ongoing versus missing'),
            in_primary_modern_start_window=bool(start and '1775-01-01'<=start<='2025-12-31'),
            government_change_not_automatically_regime_change=1))
        for j,row in enumerate(re.findall(r'<tr[^>]*>(.*?)</tr>',s,re.S),1):
            cells={c:content for c,content in re.findall(r'<td class="([^"]+)">(.*?)</td>',row,re.S)}
            if 'cartera' not in cells:continue
            members.append(dict(government_id='WGEU-'+key,member_row=j,country=x['country'],portfolio=normalized(cells.get('cartera','')),
                person_name=normalized(cells.get('nombre','')),party_abbreviation=normalized(cells.get('siglas','')),
                person_title_notes=' | '.join(unescape(v) for v in re.findall(r'title="([^"]*)"',cells.get('nombre',''))),
                party_full_names=' | '.join(unescape(v) for v in re.findall(r'title="([^"]*)"',cells.get('siglas',''))),
                source_id=sid,source_native_table_row=j,composition_date_note='native cabinet listing; no unreported reshuffle dates inferred'))
    g=pd.DataFrame(governments);m=pd.DataFrame(members)
    save(g,'05_governments_leaders/wgeu_native_government_spells.csv')
    save(m,'05_governments_leaders/wgeu_native_cabinet_members_and_parties.csv')
    if len(m):
        q=m.groupby(['government_id','country','party_abbreviation','party_full_names'],dropna=False).agg(
            native_member_rows=('member_row','size'),source_id=('source_id','first')).reset_index()
        q['not_all_labels_represent_a_single_organized_party']=1
        save(q,'05_governments_leaders/wgeu_ruling_coalition_source_labels.csv')
    save(pd.DataFrame(missing,columns=list(links[0])+['detail_status']),'13_quality_control/wgeu_cabinet_detail_acquisition_gaps.csv')
    return dict(discovered_cabinet_links=len(links),country_start_records=len(chron),detail_government_records=len(g),member_records=len(m),
        countries=int(g.country.nunique()) if len(g) else 0,first_start=g.start_date_source.min() if len(g) else None,
        last_start=g.start_date_source.max() if len(g) else None,unacquired_or_wrong_content=len(missing))

def hazards():
    summary={};events=[];edges=[]
    for kind in ['earthquakes','volcanoes','tsunamis_events']:
        rows=[];metas=[]
        for p in sorted(R.glob('NOAA_'+kind+'_page*.json')):
            if p.name.endswith('.metadata.json'):continue
            obj=json.loads(p.read_text());metas.append(obj)
            for i,x in enumerate(obj.get('items',[]),1):
                rows.append({**x,'source_id':'N-NOAA-'+kind.upper().replace('_','-')+'-P'+str(obj['page']).zfill(3),
                    'source_page':obj['page'],'source_item_within_page':i,'source_path':str(p.relative_to(ROOT))})
        if not rows:continue
        d=pd.DataFrame(rows);d['period']=d.year.map(era);d['event_id']='NOAA-'+kind+'-'+d.id.astype(str)
        d['modern_overlap']=d.year.between(1775,2025);d['country_field_note']='native geographic label, often present-day territory; no sovereignty or historical entity mapping inferred'
        d['missing_cost_is_not_zero']=1;d['combined_total_cost_fields_may_overlap_linked_hazards']=1
        save(d,'06_shocks/noaa_'+kind+'_native_events.csv')
        save(d[d.modern_overlap],'06_shocks/noaa_'+kind+'_modern_events.csv')
        save(d[d.year.lt(1775)],'10_premodern/noaa_'+kind+'_premodern_events.csv')
        for _,x in d.iterrows():
            for k,dest in [('earthquakeEventId','earthquakes'),('tsunamiEventId','tsunamis_events'),('volcanoEventId','volcanoes')]:
                if pd.notna(x.get(k)):
                    edges.append(dict(from_event_id=x.event_id,to_event_id='NOAA-'+dest+'-'+str(int(x[k])),relation='native_cross_hazard_link',source_id=x.source_id))
        expected=metas[0].get('totalItems');pages=metas[0].get('totalPages')
        summary[kind]=dict(imported_records=len(d),distinct_native_ids=int(d.id.nunique()),expected_api_records=expected,
            expected_pages=pages,acquired_pages=len(metas),modern_records=int(d.modern_overlap.sum()),premodern_records=int(d.year.lt(1775).sum()),
            published_true=int(d['publish'].eq(True).sum()) if 'publish' in d else None,
            first_year=int(d.year.min()),last_year=int(d.year.max()))
        events.append(d)
    save(pd.DataFrame(edges),'06_shocks/noaa_native_linked_hazard_crosswalk.csv')
    if events:
        allrows=pd.concat(events,ignore_index=True,sort=False)
        costcols=[c for c in allrows if re.search(r'deaths|injuries|missing|damage|houses',c,re.I)]
        keep=['event_id','year','period','source_id','source_path']+costcols
        save(allrows[keep],'08_costs_recovery/noaa_native_hazard_cost_fields.csv')
    d=pd.read_excel(R/'Stefanski_pandemic_data.xlsx');d['source_excel_row']=d.index+2;d['source_id']='N-STEFANSKI-DATA';d['period']=d.year.map(era)
    d['pandemic_pc_unit']='percent of native-country population per year; source spreads multiyear mortality when dates unavailable'
    d['territory_note']='author modern-country territorial panel; source zero is coded series value, not proof of observed absence; not a sovereign-polity risk set'
    d['war_variable_note']='author binary conflict on territory or substantial population participation, including pre-independence; not COW membership'
    save(d,'06_shocks/stefanski_pandemic_territorial_country_year_native.csv')
    q=d[d.pandemic_pc.gt(0)|d.pandemic_01.eq(1)].copy();q['record_id']='STEFANSKI-'+q.country+'-'+q.year.astype(str)
    q['not_independent_outbreak_count']=1
    save(q,'06_shocks/stefanski_positive_pandemic_country_years.csv')
    save(q[q.year.lt(1775)],'10_premodern/stefanski_premodern_positive_epidemic_years.csv')
    summary['stefanski']=dict(country_years=len(d),countries=int(d.country.nunique()),positive_country_years=len(q),
        positive_modern_years=int(q.year.between(1775,2025).sum()),first_year=int(d.year.min()),last_year=int(d.year.max()))
    return summary

def main():
    out={}
    for fn in [hcab,whogov,wgeu,hazards]:
        out[fn.__name__]=fn();print(fn.__name__,json.dumps(out[fn.__name__],default=str),flush=True)
    (ROOT/'13_quality_control/government_hazard_import_summary.json').write_text(json.dumps(out,indent=2,default=str))

if __name__=='__main__':main()
