"""Read-only controlled C13 baseline; temporary fixture state only."""
import json, tempfile
from pathlib import Path
from evaluations.m2_3.fixture_support import parcel, digest
from athis_autopilot.product_planning import AcceptedAnalysis
from athis_autopilot.planning_contracts import ArchitectureProposal, validate_architecture

with tempfile.TemporaryDirectory(prefix='pello_m26_') as tmp:
    core, payload, stages = parcel(Path(tmp) / 'runtime')
    analysis = AcceptedAnalysis.model_validate(payload['requirements'])
    architecture = ArchitectureProposal.model_validate(stages['architecture']['proposal'])
    nodes = {n.task_id: n for n in architecture.nodes}
    issue = next(i for i in analysis.issues if i.issue_id == 'ISS-bf95e4f6bde7')
    relation = next(b for b in analysis.behavior_lineage.behaviors if b.behavior_requirement_id == 'REQ-2504701e6d3a')
    scenarios = []
    for completed in (['W01', 'W02', 'W03'], ['W01', 'W02', 'W03', 'W04']):
        state = validate_architecture(architecture, analysis, completed=completed)
        scenarios.append({'synthetic_completed': completed, 'blockers': {n: state['blockers'][n] for n in ('W05','W06','W07','W08')}, 'ready': state['ready'], 'execution_authorized': state['execution_authorized']})
    print(json.dumps({'analysis_digest': digest(payload['requirements']), 'w05_digest': digest(nodes['W05'].model_dump(mode='json')), 'w05_requirements': nodes['W05'].requirement_ids, 'w05_dependencies': nodes['W05'].depends_on, 'issue': issue.model_dump(mode='json'), 'lineage': relation.model_dump(mode='json'), 'scenarios': scenarios}, indent=2, ensure_ascii=True))
