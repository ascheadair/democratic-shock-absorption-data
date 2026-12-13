"""Preserve official paginated hazard records and original pandemic data."""
import concurrent.futures,json,math
from pathlib import Path
from acquire import ROOT,CAT,download

BASE='https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/'
def target(kind,page):
    return dict(source_id='N-NOAA-'+kind.upper().replace('/','-')+'-P'+str(page).zfill(3),
        title='NOAA NCEI native '+kind+' historical catalogue page '+str(page),
        url=BASE+kind+'?itemsPerPage=200&page='+str(page),
        path='01_raw_sources/datasets/NOAA_'+kind.replace('/','_')+'_page'+str(page).zfill(3)+'.json',
        expected='json',license='Unrestricted official NOAA data; cite dataset DOI; preserve uncertain ancient dates, linked hazards and selection thresholds')
def main():
    rows=[]
    for kind in ['earthquakes','volcanoes','tsunamis/events','tsunamis','volcano-events']:
        r=target(kind,1);m=download(r);rows.append(r)
        if m['status']!='acquired':print(kind,m,flush=True);continue
        obj=json.loads((ROOT/r['path']).read_text());print(kind,'keys',[(k,v) for k,v in obj.items() if k!='items'], 'first',(obj.get('items') or [{}])[0],flush=True)
        # Only event endpoints with a dated event schema are imported.
        if not obj.get('items') or 'year' not in obj['items'][0]:continue
        n=obj.get('totalItems',obj.get('total',0));pages=obj.get('totalPages',math.ceil(n/200) if n else 1)
        rows.extend(target(kind,i) for i in range(2,int(pages)+1))
    extra=[
      ('N-STEFANSKI-DATA','Stefanski2022 original historical pandemic country-year workbook1252–2016','https://drive.google.com/uc?export=download&id=1hq2F4KfF2tV6bc3yGkU0bLK7Miq29xZo','datasets/Stefanski_pandemic_data.xlsx','xlsx'),
      ('N-STEFANSKI-PAGE','Stefanski original pandemic dataset sources and citation','https://sites.google.com/view/maciej-stefanski/pandemic-dataset','web_snapshots/Stefanski_pandemic_dataset.html','html'),
      ('N-STEFANSKI-PAPER','Stefanski2022 original paper with historical pandemic source appendix','https://www.ebi.ac.uk/europepmc/webservices/rest/PMC8986453/fullTextXML','official_documents/Stefanski_Pandemics2022.xml','xml'),
      ('N-NOAA-EQ-METHODS','NOAA significant earthquake inclusion criteria and methods','https://www.ncei.noaa.gov/products/natural-hazards/tsunamis-earthquakes-volcanoes/earthquakes','web_snapshots/NOAA_earthquake_methods.html','html'),
      ('N-NOAA-VOL-METHODS','NOAA volcanic eruption metadata, source lineage and DOI','https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ngdc.mgg.hazards:G10147','web_snapshots/NOAA_volcano_methods.html','html'),
      ('N-INFLUENZA-NBER','Fan Jamison Summers2016 historical influenza mortality estimates and source notes','https://www.nber.org/system/files/working_papers/w22137/w22137.pdf','official_documents/Influenza_NBER22137.pdf','pdf')]
    for sid,title,url,path,expected in extra:rows.append(dict(source_id=sid,title=title,url=url,path='01_raw_sources/'+path,expected=expected,
        license='Original public research data/document; preserve original attribution and license, including historical interpolation and estimate caveats'))
    catalogue=json.loads(CAT.read_text());known={r['source_id'] for r in catalogue}
    catalogue.extend(r for r in rows if r['source_id'] not in known)
    CAT.write_text(json.dumps(catalogue,indent=2,ensure_ascii=False))
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        results=list(pool.map(download,rows))
    (ROOT/'02_source_registry/hazard_acquisition_log.json').write_text(json.dumps(results,indent=2))
    print('hazard acquisitions',len(rows),'acquired',sum(r.get('status')=='acquired' for r in results),flush=True)

if __name__=='__main__':main()
