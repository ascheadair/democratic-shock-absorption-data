"""Reconstruct historical layers without projecting missing values backward."""
from pathlib import Path
import csv, hashlib, io, json, re, zipfile
from datetime import datetime, date
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
OLD=ROOT/"prior_release"
R=ROOT/"01_raw_sources/datasets"
PERIODS=[("M1",1775,1847),("M2",1848,1913),("M3",1914,1945),("M4",1946,1990),("M5",1991,2025)]
def era(y):
    if pd.isna(y): return "unknown"
    for p,a,b in PERIODS:
        if a<=int(y)<=b: return p
    return "premodern" if float(y)<1775 else "outside_window"
def save(df,path):
    p=ROOT/path;p.parent.mkdir(parents=True,exist_ok=True)
    df.to_csv(p,index=False,na_rep="NA_unresolved")
def old_raw(suffix):
    with zipfile.ZipFile(OLD/"Democratic_Shock_Absorption_Research.zip") as z:
        name=next(n for n in z.namelist() if n.endswith(suffix))
        return io.BytesIO(z.read(name))
def bmr_identity_layer(d):
    """Explicit numeric-identifier reconciliation; never alter regime values.

    BMR's codebook calls ccode COW, but its files use 529 for post1993
    Ethiopia, 818 for unified Vietnam, and 342/347 for Serbian/Yugoslav
    entities. PIPE/V-Dem use 530,816,345 for the corresponding records.
    Raw codes and source political entities remain separately available.
    """
    d=d.copy();d['bmr_native_ccode']=d.ccode;d['identifier_mapping_basis']='same_native_numeric_identifier'
    for a,b in [(529,530),(818,816),(342,345),(347,345)]:
        m=d.bmr_native_ccode.eq(a);d.loc[m,'ccode']=b
        d.loc[m,'identifier_mapping_basis']='explicit_source_identity_reconciliation_'+str(a)+'_to_'+str(b)
    dup=d[d.duplicated(['ccode','year'],keep=False)].copy()
    if len(dup):save(dup,'03_entity_crosswalk/bmr_native_identifier_overlap_candidates.csv')
    # Preserve both sides of transition-year source records in the audit. Select
    # the year-end union/Serbian series only for the common analysis identifier.
    d['identifier_priority']=0
    m=d.ccode.eq(345)
    desired=np.where(d.year.lt(1921),342,np.where(d.year.le(1991),345,np.where(d.year.le(2005),347,342)))
    d.loc[m,'identifier_priority']=d.loc[m,'bmr_native_ccode'].eq(pd.Series(desired,index=d.index).loc[m]).astype(int)
    d=d.sort_values('identifier_priority',kind='stable').drop_duplicates(['ccode','year'],keep='last')
    return d
def dt(s):
    if pd.isna(s) or str(s).strip() in ["","E","NA","nan"]:return None
    try:return datetime.strptime(str(s).strip(),"%d/%m/%Y").date()
    except ValueError:return None
def decode_stata(raw):
    rd=pd.io.stata.StataReader(io.BytesIO(raw),convert_categoricals=False)
    labels=rd.value_labels();d=rd.read()
    numeric=d.copy()
    for k,mapping in labels.items():
        if k in d.columns:d[k]=d[k].map(mapping).where(d[k].notna())
    return d,numeric,labels

def vdem():
    local=R/"V-Dem-CY-Full+Others-v16_csv.zip"
    archive=local if local.exists() else old_raw("01_raw_sources/datasets/V-Dem-CY-Full+Others-v16_csv.zip")
    with zipfile.ZipFile(archive) as z:
        name=next(x for x in z.namelist() if x.endswith(".csv"))
        with z.open(name) as f:cols=pd.read_csv(f,nrows=0).columns.tolist()
        requested=["country_name","country_text_id","country_id","COWcode","year","historical_date","historical",
                   "v2reginfo","v2regendtype","v2regint","v2regidnr","v2regdur","v2x_regime",
                   "v2x_polyarchy","v2x_libdem","e_boix_regime","e_democracy_omitteddata",
                   "v2exnamhos","v2exnamhog","v3exnamhos","v3exnamhog","v2expathhs","v2expathhg",
                   "v2elturnhos","v2elturnhog","v2elrsthos","v2elrsthog","v2clkill","v2cltort",
                   "v2x_clphy","v2x_clpol","v2caviol","v2cagenmob","v2caassemb","v2x_suffr",
                   "v2xlg_legcon","v2x_jucon","v2x_ex_military","v2psoppaut","v2x_frassoc_thick",
                   "v2x_freexp_altinf","e_gdppc","e_gdp","e_pop","e_gdppc_sd","e_gdp_sd","e_pop_sd","e_miinflat","e_miurbani",
                   "e_peaveduc","e_civil_war","e_miinterc"]
        requested += [c for c in cols if c.startswith("v2regendtypems_") or c.startswith("v3") or
                      c.startswith(("v2clkill_","v2cltort_","v2caviol_","v2cagenmob_","v2x_polyarchy_"))]
        keep=list(dict.fromkeys(c for c in requested if c in cols))
        with z.open(name) as f:d=pd.read_csv(f,usecols=keep,low_memory=False)
    d=d[d.year.between(1775,2025)].copy();d["period"]=d.year.map(era)
    d["source_id"]="S-VDEMF";d["source_row"]=d.index+2;d["evidence_grade"]="ED1"
    save(d,"14_outputs/vdem_historical_multidomain_year.csv")
    # Source-native named regimes, distinct from threshold-category runs.
    regimes=[]
    for (cid,info),g in d.dropna(subset=["v2reginfo"]).groupby(["country_id","v2reginfo"],sort=False):
        row=g.sort_values("year").iloc[-1]
        m=re.search(r"\((\d{1,2}/\d{1,2}/\d{4})\s*-\s*([^)]+)\)",info)
        start,end=(dt(m[1]),dt(m[2])) if m else (None,None)
        code=row.v2regendtype
        regimes.append({"regime_id":f"VD16-{cid}-{int(row.v2regidnr) if pd.notna(row.v2regidnr) else row.source_row}",
                        "country_id":cid,"country_name":row.country_name,"source_regime_info":info,
                        "start_date":start,"end_date_source":end,"end_type_source":code,
                        "right_censored_source":int(code==13) if pd.notna(code) else None,
                        "observed_first_year":int(g.year.min()),"observed_last_year":int(g.year.max()),
                        "start_period":era(start.year) if start else None,
                        "end_period":era(end.year) if end else None,
                        "source_row":int(row.source_row),"source_id":"S-VDEMF",
                        "within_year_omissions_possible":1,
                        "date_note":"v2reginfo begins next day relative to true HRD transition convention; retained unchanged"})
    reg=pd.DataFrame(regimes);save(reg,"04_regimes_constitutions/vdem_named_regime_spells.csv")
    cov=[]
    for p,g in d.groupby("period"):
        for c in keep:
            if c in ["country_name","country_id","country_text_id","year"]:continue
            s=g[c].dropna()
            cov.append(dict(period=p,source_id="S-VDEMF",variable=c,rows=len(g),observed=len(s),
                            countries=g.loc[g[c].notna(),"country_id"].nunique(),
                            first_year=g.loc[g[c].notna(),"year"].min(),last_year=g.loc[g[c].notna(),"year"].max()))
    save(pd.DataFrame(cov),"13_quality_control/vdem_field_coverage_by_period.csv")
    return d

def hrd(vd):
    with zipfile.ZipFile(R/"HRD_Economic_crisis_2023.zip") as z:
        raw=z.read("Replication data/data.dta")
        d,num,labels=decode_stata(raw)
        d["regime_id_label"]=d["regime_id"]
        d["regime_id"]=num["regime_id"]
        for name in z.namelist():
            if name.endswith((".do",".R",".pdf")):
                p=ROOT/"01_raw_sources/codebooks"/("HRD2023_"+Path(name).name)
                p.write_bytes(z.read(name))
    # Export both numeric codes and labelled source values, preserving source notes.
    cols=[c for c in d if not c.startswith("_est")]
    d=d[cols].copy();d["source_row"]=d.index+1;d["period"]=d.year.map(era)
    d["source_id"]="N-HRD-2023"
    save(d,"04_regimes_constitutions/hrd2023_annual_source_records.csv")
    (ROOT/"02_source_registry/HRD2023_stata_labels.json").write_text(
        json.dumps({k:{str(a):b for a,b in v.items()} for k,v in labels.items()},indent=2,ensure_ascii=False))
    # One row per original author regime ID, including short regimes.
    regimes=[]
    numeric_cause=num["v3regendtype"]
    for rid,g in d.groupby("regime_id",sort=False):
        x=g.iloc[0]; start=dt(x.v3regstartdate);end=dt(x.v3regenddate)
        code=numeric_cause.loc[g.index[0]]
        regimes.append(dict(regime_id=f"HRD23-{int(rid)}",source_regime_id=rid,
             country_id=x.country_id,country_name=x.country_name,regime_name=x.regime_name_,
             start_date=start,end_date_source=end,end_type=code,end_types_multiple=x.v3regendtypems,
             right_censored_source=int(code==13),first_observed_year=g.year.min(),last_observed_year=g.year.max(),
             author_sources=x.sources,start_notes=x.notes_to_v3regstartdate,end_notes=x.notes_to_v3regenddate,
             cause_notes=x.notes_to_v3regendtype,multiple_cause_notes=x.notes_to_v3regendtypems,
             source_id="N-HRD-2023",source_member="Replication data/data.dta",source_row=int(x.source_row),
             start_period=era(start.year) if start else None,end_period=era(end.year) if end else None,
             study_annual_end=2014,evidence_grade="ED1",independently_adjudicated=0))
    reg=pd.DataFrame(regimes)
    # Identify source anomalies without silently correcting the native data.
    reg["qc_flag"]=""
    us=reg.country_name.astype(str).str.contains("United States")
    reg.loc[us & reg.end_date_source.astype(str).str.startswith("1964"),"qc_flag"]="US_1964_coded_nonmilitary_coup_and_Chile_source_citation; requires primary reconciliation"
    reg.loc[reg.right_censored_source.eq(1),"qc_flag"]="right_censored; source_end_date_is_not_observed_termination"
    save(reg,"04_regimes_constitutions/hrd2023_named_regime_spells.csv")
    events=reg[reg.right_censored_source.eq(0)&reg.end_date_source.notna()].copy()
    events["event_year"]=events.end_date_source.map(lambda x:x.year)
    events=events[events.event_year.between(1775,2025)].copy()
    events["event_id"]=events.regime_id+"-END"
    save(events,"05_governments_leaders/hrd2023_regime_termination_events.csv")
    # The code is a termination mode, not a full universe of successful coups or attempts.
    save(events[events.end_type.isin([0,1,2])],"05_governments_leaders/hrd2023_coup_termination_subset.csv")
    save(events[events.end_type.isin([6,7])],"07_interventions/hrd2023_external_termination_subset.csv")
    return reg,events

def pipe():
    p=pd.read_stata(R/"PIPE_081813.dta",convert_categoricals=False)
    p["source_row"]=p.index+1
    save(p[p.year.isna()],"13_quality_control/pipe_rows_without_year.csv")
    p=p[p.year.notna()].copy()
    p["year"]=p.year.astype(int);p["period"]=p.year.map(era)
    p["source_id"]="N-PIPE"
    save(p,"05_governments_leaders/pipe_native_political_events_year.csv")
    # Keep source polity status and supra-unit IDs; do not count copies of imperial governments.
    obs=[]
    for var in ["coups","autocoups","heads","mentry","mexit","dissolution","legelec","preselec","salterel","occupied","unrest"]:
        q=p[["countryn","country","cowcodes","year","period","id","id2","id3","supra","polstatus","source_row",var]].copy()
        q=q.rename(columns={var:"value"});q["variable"]=var;q["source_id"]="N-PIPE"
        obs.append(q)
    save(pd.concat(obs,ignore_index=True),"05_governments_leaders/pipe_event_observations_long.csv")
    events=p[p.coups.gt(0)|p.autocoups.eq(1)].copy()
    events["event_id"]=["PIPE-"+str(int(r.country))+"-"+str(r.year) for r in events.itertuples()]
    events["date_precision"]="year";events["type_note"]="successful coup count includes foreign armed replacement; autocoups separate"
    save(events,"05_governments_leaders/pipe_coup_and_selfcoup_years.csv")
    # Robustness calculation using a separate BMR pre-event classification.
    b=pd.read_csv(old_raw("01_raw_sources/datasets/democracy-v4.0.csv"))
    b=b.sort_values(["ccode","year"])
    ages=[]
    for _,g in b.groupby("ccode",sort=False):
        run=0;last=None
        for x in g.itertuples():
            run=(run+1 if last is not None and x.year==last+1 else 1) if x.democracy==1 else 0
            ages.append((x.Index,run));last=x.year
    b["observed_consecutive_democratic_years"]=pd.Series(dict(ages))
    b=bmr_identity_layer(b)
    b["year"]=b.year+1
    # Source-native PIPE country ID is used only where its reported COW code is
    # unique. This restores identity links outside the COW file's own years;
    # it does not assert COW membership or fill a political observation.
    code_map=p.dropna(subset=["cowcodes"]).groupby("country").cowcodes.agg(lambda s:tuple(sorted(s.unique())))
    unique_map={k:v[0] for k,v in code_map.items() if len(v)==1}
    # Explicit source-unit links for entities whose PIPE sample predates COW's
    # own file or starts after its identifier column ends. These are names of
    # source historical polities, not projected present-day territorial units.
    unique_map.update({511:99,512:89,200:860})
    p["bmr_join_code"]=p.cowcodes.fillna(p.country.map(unique_map))
    p["bmr_join_basis"]=np.where(p.cowcodes.notna(),"native_same_year_COWcode",
                                np.where(p.bmr_join_code.notna(),"unique_COWcode_reported_for_same_PIPE_unit_other_years","unresolved"))
    p.loc[p.country.isin([511,512,200]),'bmr_join_basis']='explicit_source_unit_crosswalk_Great_Colombia99_Central_American_Union89_East_Timor860'
    cross=p[["country","countryn","cowcodes","bmr_join_code","bmr_join_basis"]].drop_duplicates()
    save(cross,"03_entity_crosswalk/pipe_bmr_identity_crosswalk.csv")
    j=p.merge(b[["ccode","year","democracy","democracy_omitteddata","observed_consecutive_democratic_years","bmr_native_ccode","identifier_mapping_basis"]].rename(
        columns={"democracy":"bmr_pre_year_democracy","democracy_omitteddata":"bmr_pre_year_omitted"}),
        left_on=["bmr_join_code","year"],right_on=["ccode","year"],how="left",validate="many_to_one")
    j["eligible_independent_source_unit"]=j.polstatus.isin([1,2])
    # Only source-own independent rows; no backfill; missing coups stay missing.
    j["eligible_risk_row"]=j.eligible_independent_source_unit&j.coups.notna()&j.coups.ge(0)&j.bmr_pre_year_democracy.notna()
    q=j[j.eligible_risk_row].copy()
    q["pre_regime"]=q.bmr_pre_year_democracy.map({1:"democratic_BMR",0:"nondemocratic_BMR"})
    summ=q.groupby(["period","pre_regime"]).agg(risk_years=("year","size"),successful_coups=("coups","sum"),
           distinct_source_units=("country","nunique"),first_year=("year","min"),last_year=("year","max")).reset_index()
    summ["successful_coups_per_1000_risk_years"]=1000*summ.successful_coups/summ.risk_years
    save(summ,"14_outputs/pipe_bmr_prior_year_coup_rates_by_period.csv")
    save(j,"14_outputs/pipe_bmr_prior_year_join_audit.csv")
    # Conservative maturity test: 20 consecutive observed prior democratic years.
    # Left-censoring at BMR's first year makes this a lower-bound duration.
    q["age_group"]=np.where(q.bmr_pre_year_democracy.eq(0),"nondemocratic_BMR",
                            np.where(q.observed_consecutive_democratic_years.ge(20),"democratic_observed_20plus","democratic_observed_under20"))
    mature=q.groupby(["period","age_group"]).agg(risk_years=("year","size"),successful_coups=("coups","sum"),
                 first_year=("year","min"),last_year=("year","max")).reset_index()
    mature["successful_coups_per_1000_risk_years"]=1000*mature.successful_coups/mature.risk_years
    save(mature,"14_outputs/pipe_bmr_maturity_coup_rates_by_period.csv")
    save(q[q.age_group.eq("democratic_observed_20plus")&q.coups.gt(0)],"13_quality_control/pipe_mature_democracy_coup_cases.csv")
    conservative=j[j.eligible_risk_row&j.bmr_join_basis.eq("native_same_year_COWcode")].copy()
    conservative["pre_regime"]=conservative.bmr_pre_year_democracy.map({1:"democratic_BMR",0:"nondemocratic_BMR"})
    cs=conservative.groupby(["period","pre_regime"]).agg(risk_years=("year","size"),successful_coups=("coups","sum")).reset_index()
    cs["successful_coups_per_1000_risk_years"]=1000*cs.successful_coups/cs.risk_years
    save(cs,"14_outputs/pipe_bmr_coups_native_sameyear_code_sensitivity.csv")
    modes=j[j.eligible_independent_source_unit&j.bmr_pre_year_democracy.notna()].copy()
    modes["pre_regime"]=modes.bmr_pre_year_democracy.map({1:"democratic_BMR",0:"nondemocratic_BMR"})
    mr=[]
    for (per,clas),g in modes.groupby(["period","pre_regime"]):
        mr.append(dict(period=per,pre_regime=clas,
             source_years=len(g),heads_observed_years=int(g.heads.ge(1).sum()),
             extra_head_spells=int((g.loc[g.heads.ge(1),"heads"]-1).sum()),
             constitutional_first_exits=int(g.mexit.eq(3).sum()),force_first_exits=int(g.mexit.eq(0).sum()),
             foreign_first_exits=int(g.mexit.eq(1).sum()),
             selfcoup_years=int(g.autocoups.eq(1).sum()),selfcoup_observed_years=int(g.autocoups.ge(0).sum()),
             note="head-spell count is a turnover indicator, not a complete cabinet chronology; exit is first exit only"))
    save(pd.DataFrame(mr),"14_outputs/pipe_turnover_and_succession_modes_by_period.csv")
    # No binomial CI: a year may contain more than one coup; events are clustered.
    return p,summ

def crises():
    d=pd.read_excel(R/"Reinhart_global_crisis_data_20160923.xlsx")
    d.columns=[str(x).strip() for x in d.columns]
    d["year"]=pd.to_numeric(d["Year"],errors="coerce")
    d=d[d.year.between(1775,2025)].copy();d["year"]=d.year.astype(int)
    d["period"]=d.year.map(era);d["source_excel_row"]=d.index+2;d["source_id"]="N-RR"
    save(d,"06_shocks/reinhart_native_crisis_year.csv")
    columns={"Banking Crisis":"banking_crisis","Systemic Crisis":"systemic_crisis",
       "Domestic_Debt_In_Default":"domestic_default","Currency Crises":"currency_crisis",
       "Inflation Crises":"inflation_crisis"}
    for c in d:
        if str(c).startswith("SOVEREIGN EXTERNAL DEBT 1:"):columns[c]="external_default_definition1"
        if str(c).startswith("SOVEREIGN EXTERNAL DEBT 2:"):columns[c]="external_default_definition2"
    records=[]
    for col,typ in columns.items():
        vals=pd.to_numeric(d[col],errors="coerce")
        for idx,x in d.loc[vals.eq(1)].iterrows():
            records.append(dict(record_id=f"RR-{x.CC3}-{x.year}-{typ}",country=x.Country,cc3=x.CC3,
               year=x.year,period=x.period,shock_type=typ,source_value=x[col],
               source_id="N-RR",source_column=col,source_excel_row=x.source_excel_row,
               event_onset_not_established=1,territory_not_automatically_sovereign=1))
    save(pd.DataFrame(records),"06_shocks/reinhart_positive_crisis_years.csv")
    return d,pd.DataFrame(records)

def main():
    vd=vdem();print("VDEM",vd.shape,flush=True)
    reg,events=hrd(vd);print("HRD",len(reg),len(events),flush=True)
    p,summ=pipe();print(summ.to_string(index=False),flush=True)
    rr,cr=crises()
    summary={"vdem_rows":len(vd),"vdem_countries":int(vd.country_id.nunique()),
             "hrd_spells":len(reg),"hrd_termination_events":len(events),
             "hrd_pre1946_terminations":int(events.event_year.lt(1946).sum()),
             "hrd_by_end_period":events.groupby("end_period").size().to_dict(),
             "pipe_rows":len(p),"pipe_countries":int(p.country.nunique()),
             "pipe_successful_coups_native_sum":float(p.coups.sum()),
             "pipe_selfcoup_years_native":int(p.autocoups.eq(1).sum()),
             "rr_year_rows":len(rr),"rr_countries":int(rr.CC3.nunique()),
             "rr_positive_crisis_years":len(cr)}
    (ROOT/"13_quality_control/historical_build_summary.json").write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2))

if __name__=="__main__":main()
