"""Follow only public cabinet links disclosed by the author database."""
from pathlib import Path
from html import unescape
import concurrent.futures,json,re,urllib.parse
from acquire import ROOT,CAT,download

def links(s,kind):
    out=[]
    for m in re.finditer(r'<a\b[^>]*href=[\"\']([^\"\']+)[\"\'][^>]*>(.*?)</a>',s,re.S|re.I):
        href=unescape(m[1])
        if kind not in href:continue
        label=unescape(re.sub('<[^>]+>','',m[2])).strip()
        out.append((urllib.parse.urljoin('https://whogoverns.eu/',href),label))
    return list(dict.fromkeys(out))

def extend(rows):
    catalogue=json.loads(CAT.read_text());known={r['source_id'] for r in catalogue}
    catalogue.extend(r for r in rows if r['source_id'] not in known)
    CAT.write_text(json.dumps(catalogue,indent=2,ensure_ascii=False))
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        results=[]
        for i,r in enumerate(pool.map(download,rows),1):
            results.append(r)
            if i%50==0:print('public cabinet sources',i,'/',len(rows),flush=True)
    return results

def main():
    source=(ROOT/'01_raw_sources/datasets/WhoGovernsEurope_cabinets.html').read_text()
    countries=[]
    for url,label in links(source,'view=pais'):
        code=urllib.parse.parse_qs(urllib.parse.urlparse(url).query)['codigo'][0]
        countries.append(dict(source_id='N-WGEU-'+code.upper(),title='Who Governs Europe native cabinet chronology: '+label,
            url=url,path='01_raw_sources/datasets/WGEU_country_'+code+'.html',expected='html',
            license='Public author database; Casal Bertoa; preserve source bibliography; no license expansion implied'))
    extend(countries);print('country cabinet chronologies',len(countries),flush=True)
    rows=[];details=[]
    for c in countries:
        f=ROOT/c['path']
        if not f.exists():continue
        for url,label in links(f.read_text(),'view=gabinete'):
            key=urllib.parse.parse_qs(urllib.parse.urlparse(url).query)['gabinete'][0]
            rows.append(dict(cabinet_source_id=key,country_source_id=c['source_id'],country=c['title'].split(': ',1)[-1],
                cabinet_label=label,source_url=url,source_country_path=c['path']))
            details.append(dict(source_id='N-WGEU-CAB-'+key,title='Who Governs Europe cabinet: '+c['title'].split(': ',1)[-1]+' '+label,
                url=url,path='01_raw_sources/datasets/WGEU_cabinet_'+key+'.html',expected='html',
                license='Public author cabinet record; Casal Bertoa; retain attribution and methods'))
    (ROOT/'02_source_registry/WGEU_discovered_cabinet_links.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False))
    details=list({r['source_id']:r for r in details}.values())
    print('identified cabinet detail records',len(details),flush=True)
    extend(details)
    allrows=json.loads(CAT.read_text());results=[]
    for r in allrows:
        f=ROOT/r['path'];m=f.with_suffix(f.suffix+'.metadata.json')
        if m.exists():results.append(json.loads(m.read_text()))
    (ROOT/'02_source_registry/acquisition_log.json').write_text(json.dumps(results,indent=2,ensure_ascii=False))
    print('government acquisition complete',flush=True)

if __name__=='__main__':main()
