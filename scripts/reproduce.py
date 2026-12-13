"""Rebuild derived research offline from the preserved original files."""
from pathlib import Path
import subprocess,sys

SCRIPTS=Path(__file__).resolve().parent
STAGES=['build_historical_layers.py','expand_shocks_premodern.py','analyze_historical_cohorts.py','import_omg.py',
    'build_cases_and_claims.py','complete_analytic_layers.py','build_material_context.py','import_governments_and_hazards.py',
    'preserve_readable_sources.py','build_intervention_narrative.py','finalize_research.py','write_handoff.py','validate_package.py']

for stage in STAGES:
    print('REBUILD',stage,flush=True)
    subprocess.run([sys.executable,str(SCRIPTS/stage)],check=True)
print('Offline derived-layer rebuild finished. Research completion gaps remain as reported.',flush=True)
