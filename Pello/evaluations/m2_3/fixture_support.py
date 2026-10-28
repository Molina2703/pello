"""Controlled fixtures only; writes only the caller's temporary core database."""
import copy, hashlib, json, uuid
from pathlib import Path
from athis_autopilot.product_planning import ProductPlanningCore
from tests.test_product_planning import CAPABILITIES
from evaluations.m2_2.test_parcel_persistence import ParcelBackend

ROOT=Path(__file__).resolve().parents[2]
PHASE='offline-issue-scope'

def digest(value):
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def parcel(root):
    core=ProductPlanningCore(Path(root),backend=ParcelBackend(),capabilities=CAPABILITIES)
    core.create_project(ROOT/'evidence/phase3c3/heldout-i-spec.md',project_id='parcel',max_turns=4)
    core.understand('parcel');core.review_analysis('parcel') # fake analysis review is fixture setup only
    payload=core.planner_input('parcel')
    candidate=json.loads((ROOT/'evaluations/m2_1/candidate.json').read_text(encoding='utf8'))
    old=json.loads((ROOT/'evidence/phase3c3/heldout-i-plan.json').read_text(encoding='utf8'))['plan']
    stages={k:{'proposal':candidate[k]} for k in ('architecture','increments','contracts')}
    stages['models']=copy.deepcopy(old['stages']['models'])
    return core,payload,stages

def decision(payload,architecture,*,task='W04',parent='REQ-a1663f1f646d',behavior='REQ-81781a1ce217',issue='ISS-f1ee3142ec14'):
    a=payload['requirements'];r=next(x for x in a['requirements'] if x['requirement_id']==behavior)
    segment=next(x for x in a['source_segments'] if x['source_id']=='SRC-2c7e94188caf')
    return {'contract':'issue_scope/1','project_id':payload['project_id'],'source_version':payload['version'],'analysis_revision':1,
        'analysis_digest':digest(a),'node_digest':digest(next(x for x in architecture['nodes'] if x['task_id']==task)),
        'original_requirement_id':parent,'behavior_requirement_id':behavior,'issue_id':issue,'target_task_id':task,
        'behavior_text':r['normalized'],'evidence':[{'source_id':segment['source_id'],'quote':"P-7's approved schedule and submission remain blocked; other parcels and project point review can proceed."}],
        'verdict':'DOES_NOT_APPLY','justification':'The original source expressly permits independent review and disputed/unapproved local checks while positive P-7 approval remains blocked. This excludes only the local derived association on the exact reviewed W04.',
        'reviewer_origin':'independent_semantic_session','review_ref':'m23-semantic-r19-w04'}

def register(core,payload,stages,decisions,*,role='reviewer'):
    fixture_id=uuid.uuid4().hex
    (core.root/'.offline-scope-fixture.json').write_text(json.dumps({'contract':'isolated_scope_fixture/1','fixture_id':fixture_id,'project_id':payload['project_id']}),encoding='utf8')
    response={'contract':'issue_scope/1','decisions':decisions}
    request={'mode':'isolated_offline_scope','fixture_id':fixture_id,'review_ref':'m23-semantic-r19-w04'}
    with core.db() as cx:
        cx.execute('INSERT OR REPLACE INTO pello_product_operations VALUES(?,?,?,?,?,?,?,?,?)',
            (payload['project_id'],payload['version'],PHASE,role,'COMPLETED',json.dumps(request),json.dumps(response),'fixture','fixture'))
        cx.execute('INSERT OR REPLACE INTO pello_product_operations VALUES(?,?,?,?,?,?,?,?,?)',
            (payload['project_id'],payload['version'],'offline-planning-stages','core','COMPLETED','{}',json.dumps(stages),'fixture','fixture'))
    # Explicit controlled harness witness; never read it from Planner JSON or treat it as production trust.
    return {'fixture_id':fixture_id,'review_digest':digest(response),'reviewer_origin':'independent_semantic_session','review_ref':'m23-semantic-r19-w04'}
