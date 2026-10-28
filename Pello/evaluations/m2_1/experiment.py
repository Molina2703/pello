"""Offline counterfactual. Inputs and completed tasks are not execution evidence."""
import copy, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from athis_autopilot.product_planning import AcceptedAnalysis, stable_id
from athis_autopilot.planning_contracts import ArchitectureProposal, FunctionalIncrements, IncrementContracts, validate_architecture, validate_increments, validate_contracts

PLAN = ROOT / 'evidence/phase3c3/heldout-i-plan.json'
OUT = Path(__file__).resolve().parent

def derive_local(analysis, architecture, increments, contracts, parent_id, local_text, target_task, implications):
    """A general manual semantic annotation, never inference from identifiers."""
    parent = next(x for x in analysis['requirements'] if x['requirement_id'] == parent_id)
    local = copy.deepcopy(parent)
    local.update(requirement_id=stable_id('REQ-', local_text), normalized=local_text,
                 depends_on=[], acceptance_implications=implications,
                 external_dependencies=[], external_effects=[], authorization_required=False)
    if any(x['requirement_id'] == local['requirement_id'] for x in analysis['requirements']):
        raise ValueError('Derived identifier collision')
    analysis['requirements'].append(local)
    for collection, key in ((architecture['nodes'], 'task_id'), (increments['increments'], 'task_id')):
        node = next(x for x in collection if x[key] == target_task)
        node['requirement_ids'] = [local['requirement_id'] if x == parent_id else x for x in node['requirement_ids']]
    contract = next(x for x in contracts['contracts'] if x['task_id'] == target_task)
    for criterion in contract['criteria']:
        criterion['requirement_ids'] = [local['requirement_id'] if x == parent_id else x for x in criterion['requirement_ids']]
    return {'parent': parent_id, 'derived': local['requirement_id'], 'target': target_task,
            'source_ids': local['source_ids'], 'local_text': local_text}

def main():
    p = json.loads(PLAN.read_text(encoding='utf-8'))['plan']
    original_a = AcceptedAnalysis.model_validate(p['requirements'])
    original_g = ArchitectureProposal.model_validate(p['stages']['architecture']['proposal'])
    original = validate_architecture(original_g, original_a, completed=['W01','W02','W03'])
    a = copy.deepcopy(p['requirements']); g = copy.deepcopy(p['stages']['architecture']['proposal'])
    inc = copy.deepcopy(p['stages']['increments']['proposal']); con = copy.deepcopy(p['stages']['contracts']['proposal'])
    links = [derive_local(a,g,inc,con,'REQ-a1663f1f646d',
        'Allow independent project point review and other parcel review; label candidate disputed outlines unapproved and refuse positive approval while resolution is absent.', 'W04',
        ['Independent review proceeds without deciding the dispute.', 'Disputed candidates remain unapproved.']),
        derive_local(a,g,inc,con,'REQ-ac41f72c9167',
        'Record unknown external outcomes and their history, classify timeouts as unknown, and prevent automatic or unauthorized repeat attempts.', 'W05',
        ['Unknown outcomes are recorded and no unauthorized retry occurs.'])]
    aa = AcceptedAnalysis.model_validate(a); gg = ArchitectureProposal.model_validate(g)
    ii = FunctionalIncrements.model_validate(inc); cc = IncrementContracts.model_validate(con)
    # Exercise serialization and all current validators, not execution.
    aa = AcceptedAnalysis.model_validate_json(aa.model_dump_json())
    gg = ArchitectureProposal.model_validate_json(gg.model_dump_json())
    ii = FunctionalIncrements.model_validate_json(ii.model_dump_json())
    cc = IncrementContracts.model_validate_json(cc.model_dump_json())
    graph = validate_architecture(gg,aa,completed=['W01','W02','W03'])
    graph5 = validate_architecture(gg,aa,completed=['W01','W02','W03','W04'])
    checks = {}
    def check(k, val, evidence): checks[k]={'status':'PASS' if val else 'FAIL','evidence':evidence}
    check('T1', 'specification:ISS-f1ee3142ec14' in original['blockers']['W04'] and 'specification:ISS-bf95e4f6bde7' in original['blockers']['W05'], str({k:original['blockers'][k] for k in ('W04','W05')}))
    omissions={x:validate_architecture(gg,aa,completed=[y for y in ('W01','W02','W03') if y!=x])['blockers']['W04'] for x in ('W01','W02','W03')}
    check('T2',all('dependency:'+x in v for x,v in omissions.items()),str(omissions))
    check('T3','W04' in graph['ready'],str(graph['blockers']['W04']))
    check('T4','specification:ISS-f1ee3142ec14' in graph['blockers']['W06'],str(graph['blockers']['W06']))
    check('T5','dependency:W04' in graph['blockers']['W05'],str(graph['blockers']['W05']))
    check('T6','W05' in graph5['ready'],str(graph5['blockers']['W05']))
    check('T7',all(x in graph5['blockers']['W08'] for x in ('specification:ISS-bf95e4f6bde7','authorization')),str(graph5['blockers']['W08']))
    before={n.task_id:n for n in original_g.nodes}; after={n.task_id:n for n in gg.nodes}
    check('T8',all(before[x].model_dump()==after[x].model_dump() and all('specification:'+i in graph5['blockers'][x] for i in ('ISS-69a8509a76a6','ISS-34ee2e748ce4')) for x in ('W07','W08')),str({x:graph5['blockers'][x] for x in ('W07','W08')}))
    trans=validate_architecture(gg,aa,completed=['W01','W02','W03','W04'])['blockers']['W08']
    check('T9','dependency:W05' in trans and 'dependency:W07' in trans,str(trans))
    original_ids={x.requirement_id for x in original_a.requirements}; covered=set(graph['coverage']); req={x.requirement_id:x for x in aa.requirements}
    check('T10',original_ids<=covered and all(x['parent'] in covered and x['derived'] in covered and req[x['parent']].source_ids==x['source_ids'] for x in links) and 'REQ-81260edf4501' in covered, f'{len(original_ids)} originals retained; links={links}')
    flipped = aa.model_copy(deep=True)
    for requirement in flipped.requirements:
        if requirement.origin == 'customer_requirement': requirement.approved_by_customer = not requirement.approved_by_customer
    flipgraph = validate_architecture(gg, flipped, completed=['W01','W02','W03','W04'])
    flipped = AcceptedAnalysis.model_validate_json(flipped.model_dump_json())
    check('T11',p['execution_authorized'] is False and graph['execution_authorized'] is False and flipgraph['execution_authorized'] is False and flipgraph['blockers']==graph5['blockers'] and 'authorization' in flipgraph['blockers']['W07'],f"historical={p['execution_authorized']}; flipping customer-origin approval flags leaves all graph blockers unchanged and execution_authorized false")
    try:
        vi=validate_increments(ii,gg,aa); vc=validate_contracts(cc,ii,gg,aa)
        check('T12',True,f"roundtrip, architecture, increments and contracts accepted; criteria={vc['criteria_count']}; tests_protected={vc['tests_protected']}")
    except Exception as e: check('T12',False,repr(e))
    if checks['T10']['status'] == 'PASS': checks['T10']['status']='BLOCKED'
    checks['T10']['evidence'] += '; ID coverage and sidecar links do not establish machine-checked lineage or full semantic coverage; R18 text retains A–B and C–D.'
    if checks['T12']['status'] == 'PASS': checks['T12']['status']='BLOCKED'
    checks['T12']['evidence'] += '; full candidate normalization and persistence of lineage not demonstrated; validator acceptance is structural only.'
    # General rule: local safeguard is disconnected from an issue associated with the separate positive outcome.
    sample={'requirements':[{'requirement_id':'REQ-000000000001','source_ids':[aa.source_segments[0].source_id],'normalized':'Local refusal and conditional release','depends_on':[],'acceptance_implications':[],'external_dependencies':[],'external_effects':[],'authorization_required':False}]}
    sg={'nodes':[{'task_id':'L','requirement_ids':['REQ-000000000001']},{'task_id':'P','requirement_ids':['REQ-000000000001']}]}; si={'increments':copy.deepcopy(sg['nodes'])}; sc={'contracts':[{'task_id':'L','criteria':[{'requirement_ids':['REQ-000000000001']}]}]}
    sl=derive_local(sample,sg,si,sc,'REQ-000000000001','Record a rejection locally while a release is pending.','L',['Refuse release until authorized.'])
    synthetic = aa.model_copy(deep=True)
    parent = copy.deepcopy(synthetic.requirements[0]); parent.requirement_id=sl['parent']; parent.normalized='Local refusal and conditional release'; parent.depends_on=[]; parent.category='business_rule'
    local=parent.model_copy(deep=True); local.requirement_id=sl['derived']; local.normalized=sl['local_text']
    issue=synthetic.issues[0].model_copy(deep=True); issue.issue_id='ISS-000000000001'; issue.affected_requirement_ids=[parent.requirement_id]; issue.severity='blocking'
    synthetic.requirements=[parent,local]; synthetic.issues=[issue]; synthetic.assumptions=[]
    sg_full=gg.model_copy(deep=True); l=gg.nodes[0].model_copy(deep=True); pos=l.model_copy(deep=True)
    l.task_id='L'; l.requirement_ids=[local.requirement_id]; l.depends_on=[]; l.optional_dependencies=[]; l.required_resources=[]; l.operation_kind='local_logic'
    pos.task_id='P'; pos.requirement_ids=[parent.requirement_id]; pos.depends_on=['L']; pos.optional_dependencies=[]; pos.required_resources=[]; pos.operation_kind='local_logic'
    sg_full.nodes=[l,pos]; sg_full.global_requirement_ids=[]
    synthetic=AcceptedAnalysis.model_validate_json(synthetic.model_dump_json()); sg_full=ArchitectureProposal.model_validate_json(sg_full.model_dump_json())
    s0=validate_architecture(sg_full,synthetic); s1=validate_architecture(sg_full,synthetic,completed=['L'])
    check('T13','L' in s0['ready'] and 'dependency:L' in s0['blockers']['P'] and 'specification:ISS-000000000001' in s1['blockers']['P'] and 'P' not in s1['ready'],str({'initial':s0['blockers'],'after_local':s1['blockers'],'link':sl}))
    (OUT/'candidate.json').write_text(json.dumps({'analysis':a,'architecture':g,'increments':inc,'contracts':con,'lineage':links},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (OUT/'results.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(checks,ensure_ascii=False,indent=2))
if __name__=='__main__': main()
