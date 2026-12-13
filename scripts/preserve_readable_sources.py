"""Derived readable text and archive-member provenance, without altering raw bytes."""
from pathlib import Path
from html.parser import HTMLParser
import csv,hashlib,json,subprocess,zipfile,xml.etree.ElementTree as ET
from build_historical_layers import ROOT

class Visible(HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.skip=0;self.parts=[]
    def handle_starttag(self,tag,attrs):
        if tag in ['script','style','noscript','svg']:self.skip+=1
        if tag in ['p','h1','h2','h3','h4','li','tr','br','div','section']:self.parts.append('\n')
    def handle_endtag(self,tag):
        if tag in ['script','style','noscript','svg'] and self.skip:self.skip-=1
    def handle_data(self,data):
        if not self.skip and data.strip():self.parts.append(data.strip()+' ')
    def text(self):return '\n'.join(' '.join(x.split()) for x in ''.join(self.parts).split('\n') if x.strip())

def main():
    out=ROOT/'01_raw_sources/readable_text';out.mkdir(exist_ok=True)
    records=[]
    for p in (ROOT/'01_raw_sources').rglob('*'):
        if not p.is_file() or 'readable_text' in p.parts:continue
        target=out/(p.stem+'.txt')
        if p.suffix.lower() in ['.html','.htm']:
            h=Visible();h.feed(p.read_bytes().decode('utf-8',errors='replace'));target.write_text(h.text())
        elif p.suffix.lower()=='.xml':
            try:root=ET.parse(p).getroot()
            except ET.ParseError:continue
            target.write_text('\n'.join(' '.join(x.itertext()) for x in root.iter() if x.tag in ['article-title','p','title','table-wrap','ref']))
        elif p.suffix.lower()=='.pdf':
            subprocess.run(['pdftotext','-layout',str(p),str(target)],capture_output=True)
        else:continue
        if target.exists():records.append(dict(raw_path=str(p.relative_to(ROOT)),readable_path=str(target.relative_to(ROOT)),
               derived_not_original_bytes=1,derived_sha256=hashlib.sha256(target.read_bytes()).hexdigest()))
    # Preserve exact original coding documents in their original zip. Extract text
    # for audit/search without losing original citations or pretending books were read.
    p=ROOT/'01_raw_sources/codebooks/OMG_CountryDocs_v1.zip'
    if p.exists():
        with zipfile.ZipFile(p) as z:
            for name in z.namelist():
                if not name.endswith('.docx'):continue
                raw=z.read(name)
                with zipfile.ZipFile(__import__('io').BytesIO(raw)) as dz:
                    node=ET.fromstring(dz.read('word/document.xml'))
                    paragraphs=[''.join(t.itertext()) for t in node.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p')]
                target=out/('OMG_'+Path(name).stem+'.txt');target.write_text('\n'.join(paragraphs))
                records.append(dict(raw_path=str(p.relative_to(ROOT))+'!'+name,raw_member_sha256=hashlib.sha256(raw).hexdigest(),
                    readable_path=str(target.relative_to(ROOT)),derived_not_original_bytes=1,
                    derived_sha256=hashlib.sha256(target.read_bytes()).hexdigest()))
    (ROOT/'02_source_registry/readable_source_text_manifest.json').write_text(json.dumps(records,indent=2))
    print('readable source texts',len(records))

if __name__=='__main__':main()
