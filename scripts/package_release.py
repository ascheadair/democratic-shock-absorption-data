"""Create the review copy, exact-file manifest and self-contained research ZIP."""
from pathlib import Path
import csv,hashlib,json,platform,shutil,zipfile
import pandas as pd,numpy as np,openpyxl,matplotlib
from build_historical_layers import ROOT

DEST=ROOT.parent
STEM='Democratic_Shock_Absorption_Expanded_Historical_Research_20261212'

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(4*1024*1024),b''):h.update(chunk)
    return h.hexdigest()

def main():
    status=json.loads((ROOT/'13_quality_control/validation_summary.json').read_text())
    if status['failed']:raise AssertionError('validation failures prevent packaging')
    versions=dict(python=platform.python_version(),pandas=pd.__version__,numpy=np.__version__,openpyxl=openpyxl.__version__,matplotlib=matplotlib.__version__,
        additional_executable='pdftotext; version recorded by installed command if needed')
    (ROOT/'scripts/environment_versions.json').write_text(json.dumps(versions,indent=2))
    manifest=[]
    for p in sorted(ROOT.rglob('*')):
        if not p.is_file() or '__pycache__' in p.parts or p==ROOT/'00_project/MANIFEST.csv':continue
        manifest.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=digest(p),
            role='raw_or_original_archive' if '01_raw_sources' in p.parts or p.suffix=='.zip' else 'derived_or_project_document'))
    with (ROOT/'00_project/MANIFEST.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['path','bytes','sha256','role']);w.writeheader();w.writerows(manifest)
    archive=DEST/(STEM+'.zip')
    with zipfile.ZipFile(archive,'w',allowZip64=True) as z:
        for x in manifest+[dict(path='00_project/MANIFEST.csv')]:
            p=ROOT/x['path'];kind=zipfile.ZIP_STORED if p.suffix.lower() in ['.xlsx','.png','.jpg','.jpeg'] else zipfile.ZIP_DEFLATED
            z.write(p,ROOT.name+'/'+x['path'],compress_type=kind,compresslevel=6 if kind==zipfile.ZIP_DEFLATED else None)
    with zipfile.ZipFile(archive) as z:
        if z.testzip() is not None:raise AssertionError('outer archive CRC verification failed')
        member=ROOT.name+'/prior_release/Democratic_Shock_Absorption_Research.zip'
        with z.open(member) as f:
            h=hashlib.sha256()
            for chunk in iter(lambda:f.read(4*1024*1024),b''):h.update(chunk)
        if h.hexdigest()!='aa211225293572bc9787b1acb6ce469cd5c70af58e162f422b35987dfca6f2cc':raise AssertionError('frozen original changed in packaged archive')
    copies=[('14_outputs/research_handoff.md','Democratic_Shock_Absorption_Historical_Findings_20261212.md'),
      ('14_outputs/historical_coup_comparison_adjudicated_and_FIRC_sensitivity.csv','Democratic_Shock_Absorption_Historical_Coup_Comparisons_20261212.csv'),
      ('14_outputs/historical_coup_rates_by_establishment.png','Democratic_Shock_Absorption_Historical_Coup_Rates_20261212.png')]
    outputs=[archive]
    for source,name in copies:
        p=DEST/name;shutil.copyfile(ROOT/source,p);outputs.append(p)
    checks=DEST/(STEM+'_SHA256.txt')
    checks.write_text('\n'.join(digest(p)+'  '+p.name for p in outputs)+'\n')
    info=dict(archive=str(archive),archive_bytes=archive.stat().st_size,archive_sha256=digest(archive),file_manifest_records=len(manifest),
        validation=status,standalone_files=[str(p) for p in outputs[1:]],checksum_file=str(checks))
    (DEST/'release_delivery_metadata.json').write_text(json.dumps(info,indent=2));print(json.dumps(info,indent=2))

if __name__=='__main__':main()
