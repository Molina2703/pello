"""M2.7 controlled planning fixture. No business code or production review ingestion."""
import copy,json,uuid
from pathlib import Path
from athis_autopilot.product_planning import ProductPlanningCore,RequirementAnalysis,AcceptedAnalysis,stable_id
from athis_autopilot.planning_contracts import ArchitectureProposal,FunctionalIncrements,validate_increments
from athis_autopilot.issue_scope import OfflineScopeReview,OfflineScopeWitness
from evaluations.m2_2.test_parcel_persistence import ParcelBackend
from evaluations.m2_3.fixture_support import ROOT,PHASE,digest,decision
from tests.test_product_planning import CAPABILITIES

TEXT='Refuse another attempt while a prior timeout outcome lacks documented resolution; preserve the unknown outcome and grant no positive retry eligibility.'
QUOTE='A timeout is unknown and requires documented outcome resolution before another attempt, without automatic retry.'
PARENT='REQ-ac41f72c9167'
COMPOSITE='REQ-2504701e6d3a'
ISSUE='ISS-bf95e4f6bde7'
REF='m27-independent-semantic-review'

class Backend(ParcelBackend):
    def run(self,**kw):
        result=super().run(**kw)
        if kw['role']=='planner':
            raw=json.loads(result['final_response'])
            item=copy.deepcopy(next(r for r in raw['requirements'] if r['draft_id']=='R32'))
            item.update(draft_id='R38',normalized=TEXT,depends_on=[],external_dependencies=[],external_effects=[],authorization_required=False,
                acceptance_implications=['Refuse unresolved prior timeout cases without transport, positive evidence admission or loss of unknown history.'])
            raw['requirements'].append(item)
            raw['behavior_lineage']['behaviors'].append({'behavior_draft_id':'R38','relationship':'decomposition','provenance_draft_ids':['R32'],
                'obligations':[{'source_id':'SRC-eb160f704d1f','quote':QUOTE}]})
            result['final_response']=RequirementAnalysis.model_validate(raw).model_dump_json()
        return result

def setup(root):
    core=ProductPlanningCore(Path(root),backend=Backend(),capabilities=CAPABILITIES)
    core.create_project(ROOT/'evidence/phase3c3/heldout-i-spec.md',project_id='parcel',max_turns=4)
    core.understand('parcel');core.review_analysis('parcel') # synthetic FakeBackend analysis review only
    payload=core.planner_input('parcel')
    candidate=json.loads((ROOT/'evaluations/m2_1/candidate.json').read_text(encoding='utf8'))
    old=json.loads((ROOT/'evidence/phase3c3/heldout-i-plan.json').read_text(encoding='utf8'))['plan']
    stages={k:{'proposal':copy.deepcopy(candidate[k])} for k in ('architecture','increments','contracts')}
    stages['models']=copy.deepcopy(old['stages']['models'])
    bid=stable_id('REQ-',TEXT)
    for group,key in (('architecture','nodes'),('increments','increments')):
        nodes={n['task_id']:n for n in stages[group]['proposal'][key]}
        nodes['W05']['requirement_ids']=[bid if r==COMPOSITE else r for r in nodes['W05']['requirement_ids']]
        nodes['W08']['requirement_ids'].append(COMPOSITE)
    for contract in stages['contracts']['proposal']['contracts']:
        if contract['task_id']=='W05':
            for criterion in contract['criteria']:
                criterion['requirement_ids']=[bid if r==COMPOSITE else r for r in criterion['requirement_ids']]
        if contract['task_id']=='W08':
            criterion=next(c for c in contract['criteria'] if c['criterion_id']=='W08-AC02')
            criterion['requirement_ids'].append(COMPOSITE)
            contract['business_rules'].append('Integration verifies W05-provided composite safeguards; W05 retains local implementation.')
    return core,payload,stages,{'behavior_id':bid,'parent':PARENT,'issue':ISSUE,'composite':COMPOSITE}

def scoped(core,payload,stages,meta):
    review_path=ROOT/'evaluations/m2_7/SEMANTIC_REVIEW.md'
    review=review_path.read_text(encoding='utf8')
    if 'SEMANTICALLY_SUPPORTED' not in review:
        raise ValueError('Separate semantic support missing; no independent production authority implied')
    d=decision(payload,stages['architecture']['proposal']) # preserve existing isolated W04 distinction
    d['review_ref']=REF
    w05=next(n for n in stages['architecture']['proposal']['nodes'] if n['task_id']=='W05')
    local=copy.deepcopy(d)
    local.update(original_requirement_id=PARENT,behavior_requirement_id=meta['behavior_id'],issue_id=ISSUE,target_task_id='W05',
        node_digest=digest(w05),behavior_text=TEXT,evidence=[{'source_id':'SRC-eb160f704d1f','quote':QUOTE}],
        justification='Missing positive resolution evidence/resolver/duplicate procedure does not prevent refusal while resolution is absent. This exact local negative branch grants no positive eligibility and leaves original and source_related W08 hits blocked.')
    fixture_id=uuid.uuid4().hex
    (core.root/'.offline-scope-fixture.json').write_text(json.dumps({'contract':'isolated_scope_fixture/1','fixture_id':fixture_id,'project_id':'parcel'}),encoding='utf8')
    response={'contract':'issue_scope/1','decisions':[d,local]}
    request={'mode':'isolated_offline_scope','fixture_id':fixture_id,'review_ref':REF}
    with core.db() as cx:
        for phase,role,req,resp in ((PHASE,'reviewer',request,response),('offline-planning-stages','core',{},stages)):
            cx.execute('INSERT OR REPLACE INTO pello_product_operations VALUES(?,?,?,?,?,?,?,?,?)',('parcel',payload['version'],phase,role,'COMPLETED',json.dumps(req),json.dumps(resp),'fixture','fixture'))
    witness={'fixture_id':fixture_id,'review_digest':digest(response),'reviewer_origin':'independent_semantic_session','review_ref':REF}
    return OfflineScopeReview(core.root,'parcel',OfflineScopeWitness(**witness)),witness

def reconstruct(root,witness):
    core=ProductPlanningCore(Path(root)); payload=core.planner_input('parcel')
    with core.db() as cx:
        stages=json.loads(cx.execute("SELECT response FROM pello_product_operations WHERE project_id='parcel' AND phase='offline-planning-stages'").fetchone()[0])
    scope=OfflineScopeReview(core.root,'parcel',OfflineScopeWitness(**witness))
    a=AcceptedAnalysis.model_validate(payload['requirements']);g=ArchitectureProposal.model_validate(stages['architecture']['proposal']);i=FunctionalIncrements.model_validate(stages['increments']['proposal'])
    return {'effective':validate_increments(i,g,a,completed=['W01','W02','W03','W04'],offline_scope=scope),
        'production':validate_increments(i,g,a,completed=['W01','W02','W03','W04']),
        'plan':core._compile_product_plan(payload,stages,{},offline_scope=scope)}
