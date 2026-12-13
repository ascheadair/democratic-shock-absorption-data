"""Freeze prior release; create an additive research workspace and checksums."""
from pathlib import Path
import csv, hashlib, json, shutil, zipfile, subprocess

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT.parent
OLD = WORK / "dem_shock_review.W83XJq/Democratic_Shock_Absorption_Research"

def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()

def main():
    for name in ["00_project","01_raw_sources/datasets","01_raw_sources/codebooks",
                 "01_raw_sources/web_snapshots","01_raw_sources/official_documents",
                 "02_source_registry","03_entity_crosswalk","04_regimes_constitutions",
                 "05_governments_leaders","06_shocks","07_interventions","08_costs_recovery",
                 "09_context","10_premodern","11_narrative_corpus","12_case_dossiers",
                 "13_quality_control","14_outputs","prior_release"]:
        (ROOT/name).mkdir(parents=True,exist_ok=True)
    dest=ROOT/"prior_release/Democratic_Shock_Absorption_Research.zip"
    if not dest.exists(): shutil.copy2(WORK/dest.name,dest)
    manifest=[]
    for f in sorted(OLD.rglob("*")):
        if f.is_file() and "__pycache__" not in str(f):
            manifest.append({"path":str(f.relative_to(OLD)),"size_bytes":f.stat().st_size,"sha256":sha(f)})
    with (ROOT/"00_project/PRIOR_RELEASE_MANIFEST.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["path","size_bytes","sha256"]); w.writeheader(); w.writerows(manifest)
    for directory in ["02_source_registry","03_entity_crosswalk","04_regime_spells",
                      "05_governments_leaders","06_shocks","07_interventions",
                      "08_costs_recovery","09_context","10_narrative_corpus",
                      "11_case_dossiers","12_quality_control","13_outputs"]:
        shutil.copytree(OLD/directory,ROOT/"prior_release"/directory,dirs_exist_ok=True)
    shutil.copy2(WORK/"Democratic_Shock_Absorption_Full_Historical_Research_Master_Prompt.md",
                 ROOT/"00_project/SCOPE_CONTRACT.md")
    # Preserve the already acquired full source and its documentation, not a re-export.
    src=OLD/"01_raw_sources/datasets/V-Dem-CY-Full+Others-v16_csv.zip"
    dst=ROOT/"01_raw_sources/datasets"/src.name
    if not dst.exists(): shutil.copy2(src,dst)
    with zipfile.ZipFile(dst) as z:
        for name in z.namelist():
            if name.endswith(".pdf"):
                target=ROOT/"01_raw_sources/codebooks"/("VDEM16_"+Path(name).name)
                target.write_bytes(z.read(name))
    subprocess.run(["pdftotext","-layout",str(ROOT/"01_raw_sources/codebooks/VDEM16_codebook.pdf"),
                    str(ROOT/"01_raw_sources/codebooks/VDEM16_codebook.txt")],check=True)
    (ROOT/"00_project/prior_release_identity.json").write_text(json.dumps({
        "original_archive":str(WORK/dest.name),"preserved_archive":str(dest.relative_to(ROOT)),
        "sha256":sha(dest),"matches_original":sha(dest)==sha(WORK/dest.name),
        "files_in_prior_manifest":len(manifest),"scope_start":1775,"scope_end":2025,
        "client_research_date":"2026-12-12"},indent=2))
    print(json.dumps({"prior_archive_sha256":sha(dest),"manifest_files":len(manifest)}))

if __name__=="__main__": main()
