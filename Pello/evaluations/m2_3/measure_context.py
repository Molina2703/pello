"""Measure existing packing without changing it; all-marked control is not a valid v1 analysis."""
import copy,json,importlib.metadata,tempfile
from pathlib import Path
from athis_autopilot.product_planning import ProductPlanningCore,validate_planning_input,RequirementAnalysis,AcceptedAnalysis
from evaluations.m2_3.fixture_support import ROOT,parcel
OUT=Path(__file__).resolve().parent

def measure():
    old=json.loads((ROOT/'evidence/phase3c3/heldout-i-plan.json').read_text(encoding='utf8'))['plan']
    with tempfile.TemporaryDirectory(prefix='pello_m23_context_') as td:
        core,p,stages=parcel(Path(td)/'runtime')
        mixed=copy.deepcopy(p['requirements']);marked=copy.deepcopy(mixed)
        for r in marked['requirements']:r['behavior_lineage_version']=1
        base={'project_id':'parcel','version':1,'execution_authorized':False,
              'architecture':{'nodes':stages['architecture']['proposal']['nodes'],'global_requirement_ids':stages['architecture']['proposal']['global_requirement_ids']},
              'planning_objective':'Propose bounded increments preserving requirement references and dependencies.','tool_catalog':{'python':'local','git':'local','external_api':'unavailable','n8n':'unavailable'}}
        rows={}
        for label,a in [('legacy',old['requirements']),('mixed_legacy_and_versioned',mixed),('entirely_versioned_control',marked)]:
            payload=copy.deepcopy(base);payload.update(requirements=a,source_sha256=a['source_hash'])
            if label=='legacy':
                old_arch=old['stages']['architecture']['proposal']
                payload['architecture']={k:old_arch[k] for k in ('nodes','global_requirement_ids')}
            row={'requirement_rows':len(a['requirements']),'marked_rows':sum('behavior_lineage_version' in r for r in a['requirements']),
                 'raw_payload_chars':len(json.dumps(payload,ensure_ascii=False,separators=(',',':')))}
            try:validate_planning_input(a);row['valid_analysis']=True
            except ValueError as exc:row.update(valid_analysis=False,validation_error=str(exc))
            projection=ProductPlanningCore._increment_requirement_projection(payload)
            row['requirement_projection_available']=projection is not None
            row['projected_payload_chars']=len(json.dumps(projection,ensure_ascii=False,separators=(',',':'))) if projection is not None else None
            try:
                prompt=ProductPlanningCore._prompt('plan-increments',payload);row.update(final_prompt_chars=len(prompt),limit_violation=len(prompt)>55000)
            except ValueError as exc:row.update(final_prompt_chars=None,limit_violation=True,prompt_error=str(exc))
            rows[label]=row
        rows['interpretation']='Entirely marked rows cannot be a valid v1 lineage analysis: provenance must retain original unmarked parents. The homogeneous all-marked payload is an invalid transport-size control only, never used for readiness.'
        (OUT/'context_measurements.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf8')
        schema={'pydantic':importlib.metadata.version('pydantic'),'openai_codex':importlib.metadata.version('openai-codex'),
                'draft_lineage_schema':RequirementAnalysis.model_json_schema()['properties']['behavior_lineage'],
                'accepted_lineage_schema':AcceptedAnalysis.model_json_schema()['properties']['behavior_lineage'],
                'runtime_explicit_null':'Rejected by unchanged M2.2 validators','live_sdk_compatibility':'Not exercised; no inference calls. Existing mismatch reported separately, no general schema rewrite.'}
        (OUT/'schema_compatibility.json').write_text(json.dumps(schema,indent=2)+'\n',encoding='utf8')
        print(json.dumps(rows,indent=2))
if __name__=='__main__':measure()
