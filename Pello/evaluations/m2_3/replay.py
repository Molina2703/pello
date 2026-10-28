"""Explicit offline reconstruction driver. Never used by production planning or execution."""
import json,sys
from pathlib import Path
from athis_autopilot.product_planning import ProductPlanningCore,AcceptedAnalysis
from athis_autopilot.planning_contracts import ArchitectureProposal,FunctionalIncrements,IncrementContracts,validate_increments,validate_contracts
from athis_autopilot.planning_diagnostics import inspect_scope_planning
from athis_autopilot.pipeline import IncrementalPipeline
from athis_autopilot.issue_scope import OfflineScopeReview,OfflineScopeWitness
from evaluations.m2_3.fixture_support import digest

def reconstruct(root,project_id,witness):
    scope=OfflineScopeReview(Path(root),project_id,OfflineScopeWitness(**witness))
    core=ProductPlanningCore(Path(root)) # no model method is invoked
    payload=core.planner_input(project_id)
    with core.db() as cx:
        row=cx.execute('SELECT * FROM pello_product_operations WHERE project_id=? AND version=? AND phase=?',(project_id,payload['version'],'offline-planning-stages')).fetchone()
        if not row or row['role']!='core' or row['status']!='COMPLETED':raise ValueError('Missing offline fixture stages')
        stages=json.loads(row['response'])
    a=AcceptedAnalysis.model_validate(payload['requirements']);g=ArchitectureProposal.model_validate(stages['architecture']['proposal'])
    i=FunctionalIncrements.model_validate(stages['increments']['proposal']);c=IncrementContracts.model_validate(stages['contracts']['proposal'])
    done=['W01','W02','W03']
    baseline=validate_increments(i,g,a,completed=done)
    waiting=validate_increments(i,g,a,offline_scope=scope)
    effective=validate_increments(i,g,a,completed=done,offline_scope=scope)
    contracts=validate_contracts(c,i,g,a,completed=done,offline_scope=scope)
    diagnostics=inspect_scope_planning(g,a,completed=done,offline_scope=scope)
    if diagnostics['graph']['blockers']!=effective['blockers']:raise ValueError('Contradictory effective diagnostics')
    plan=core._compile_product_plan(payload,stages,{},offline_scope=scope)
    manifest=IncrementalPipeline.inspect_planned_manifest(plan['manifest'],completed=done)
    result={'scope_mode':'isolated_offline_scope','production_release_enabled':False,'baseline':baseline,'waiting':waiting,'effective':effective,
            'manifest_inspection':manifest,'criteria_count':contracts['criteria_count'],'diagnostics':diagnostics,'plan':plan,'execution_authorized':False}
    # Existing operations table is sufficient for this temporary evaluation record.
    with core.db() as cx:
        previous=cx.execute('SELECT response FROM pello_product_operations WHERE project_id=? AND version=? AND phase=?',(project_id,payload['version'],'offline-scope-result')).fetchone()
        if previous and json.loads(previous['response'])!=result:raise ValueError('Persisted offline result differs from verified reconstruction')
        if not previous:
            cx.execute('INSERT INTO pello_product_operations VALUES(?,?,?,?,?,?,?,?,?)',(project_id,payload['version'],'offline-scope-result','core','COMPLETED',json.dumps({'mode':'isolated_offline_scope','review_digest':witness['review_digest']}),json.dumps(result),'fixture','fixture'))
    return result

if __name__=='__main__':
    print(json.dumps(reconstruct(Path(sys.argv[1]),sys.argv[2],json.loads(Path(sys.argv[3]).read_text(encoding='utf8'))),ensure_ascii=True))
