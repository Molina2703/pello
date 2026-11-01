"""Independent M3.1 acceptance: frozen before production implementation.

Only deterministic supplied responses and disposable local Core resources.
No SDK, provider probe, customer system, or generated business-code execution.
"""
import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from athis_autopilot.engines import CodexBlocked
from athis_autopilot.messages import ExecutorReply
from athis_autopilot.pipeline_contracts import PipelinePlan, IncrementReview
from athis_autopilot.planning_contracts import (
    ArchitectureProposal, FunctionalIncrements, IncrementContracts,
    TaskModelAssignments, CapabilityProbe, validate_architecture,
)
from athis_autopilot.product_planning import (
    AcceptedAnalysis, AnalysisReview, EngineeringReview, MarkdownSource,
    ProductPlanningCore, RequirementAnalysis, normalize_analysis,
    validate_planning_input,
)
from tests.test_product_planning import CAPABILITIES, complete_analysis
from tests.test_planning_graph import sample, proposal


CONTRACT = 'strict-planning-output/1'
SOURCE = ('# Test\n\nCapture each request locally.\n\nThe vendor system is unavailable.\n\n'
          'Do not issue refunds automatically.\n\nAuthorization is required.\n')
MODELS = (RequirementAnalysis, AnalysisReview, ArchitectureProposal,
          FunctionalIncrements, IncrementContracts, TaskModelAssignments,
          CapabilityProbe, EngineeringReview, PipelinePlan, IncrementReview,
          ExecutorReply)


def canonical_hash(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def fixture(lineage=False, wire_null=False):
    segments = MarkdownSource.parse(SOURCE)
    data = complete_analysis({'source_segments': [s.model_dump() for s in segments]})
    # Source assertions need no fabricated customer approval in this fixture.
    for requirement in data['requirements']:
        requirement['approved_by_customer'] = False
    if lineage:
        child = copy.deepcopy(data['requirements'][1])
        child.update(draft_id='R7', source_ids=[segments[2].source_id],
                     normalized='Record the unavailable vendor outcome locally.',
                     category='functional', depends_on=[], external_dependencies=[], external_effects=[])
        data['requirements'].append(child)
        data['behavior_lineage'] = {'schema_version': 1, 'behaviors': [{
            'behavior_draft_id': 'R7', 'relationship': 'source_related',
            'provenance_draft_ids': ['R2'],
            'obligations': [{'source_id': segments[2].source_id, 'quote': segments[2].text}]}]}
    elif wire_null:
        data['behavior_lineage'] = None
    return data, segments


def schema_defects(schema):
    """Independent checker over schema positions, not the production helper."""
    defects = []
    if schema.get('type') != 'object' or 'anyOf' in schema:
        defects.append('root must be an object')

    def visit(node, location):
        if not isinstance(node, dict):
            defects.append(location + ': non-schema node')
            return
        if 'default' in node:
            defects.append(location + ': default')
        for key in ('allOf', 'oneOf', 'not', 'if', 'then', 'else', 'dependentRequired', 'dependentSchemas', 'patternProperties'):
            if key in node:
                defects.append(location + ': unsupported ' + key)
        if node.get('type') == 'object':
            properties = node.get('properties', {})
            required = node.get('required', [])
            if set(properties) != set(required) or len(required) != len(set(required)):
                defects.append(location + ': required-property mismatch')
            if node.get('additionalProperties') is not False:
                defects.append(location + ': open object')
        if '$ref' in node:
            reference = node['$ref']
            target = schema
            if not reference.startswith('#/'):
                defects.append(location + ': external ref')
            else:
                try:
                    for part in reference[2:].split('/'):
                        target = target[part]
                except (KeyError, TypeError):
                    defects.append(location + ': dangling ref')
        for key in ('properties', '$defs'):
            for name, child in node.get(key, {}).items():
                visit(child, location + '/' + key + '/' + name)
        if 'items' in node:
            visit(node['items'], location + '/items')
        for index, child in enumerate(node.get('anyOf', [])):
            visit(child, location + '/anyOf/' + str(index))
    visit(schema, '#')
    return defects


def unchanged_constraints(schema):
    """Remove only the three intentional wire representation differences."""
    result = copy.deepcopy(schema)
    def visit(node):
        if not isinstance(node, dict):
            return
        node.pop('default', None)
        node.pop('required', None)
        for group in ('properties', '$defs'):
            for child in node.get(group, {}).values():
                visit(child)
        if 'items' in node:
            visit(node['items'])
        for child in node.get('anyOf', []):
            visit(child)
    visit(result)
    if result.get('title') == 'RequirementAnalysis':
        result['properties']['behavior_lineage'].pop('description', None)
    return result


class CaptureBackend:
    """A local data supplier; intentionally no SDKBackend or model capability probe."""
    def __init__(self, response=None):
        self.response = copy.deepcopy(response)
        self.calls = []
        self.responses = []

    def run(self, **kwargs):
        self.calls.append({'schema': copy.deepcopy(kwargs['schema']), 'role': kwargs['role']})
        if kwargs['schema'].get('title') == 'AnalysisReview':
            value = {'verdict': 'PASS', 'findings': [], 'coverage': 'adequate',
                     'contradictions': 'adequate', 'blocking_classification': 'adequate',
                     'source_traceability': 'adequate', 'exclusions_and_untrusted_text': 'preserved',
                     'rationale': 'Synthetic unit response, not a real independent review.'}
        else:
            value = copy.deepcopy(self.response)
        raw = {'status': 'completed', 'thread_id': 'synthetic-' + kwargs['role'],
               'turn_id': 'synthetic-turn-' + str(len(self.calls)), 'usage': None,
               'final_response': json.dumps(value, ensure_ascii=False, indent=2), 'error': None}
        self.responses.append(raw)
        return raw


class SchemaContractTests(unittest.TestCase):
    def test_all_eleven_strict_schemas_have_independent_required_and_closed_checks(self):
        for model in MODELS:
            with self.subTest(model=model.__name__):
                original = copy.deepcopy(model.model_json_schema())
                wire = ProductPlanningCore._response_schema(model, CONTRACT)
                self.assertEqual(schema_defects(wire), [])
                self.assertEqual(unchanged_constraints(wire), unchanged_constraints(original))
                self.assertEqual(model.model_json_schema(), original)
                self.assertEqual(ProductPlanningCore._response_schema(model, None), original)

    def test_negative_control_catches_original_three_omissions(self):
        malformed = RequirementAnalysis.model_json_schema()
        found = schema_defects(malformed)
        self.assertTrue(any('#: required-property mismatch' in x for x in found))
        self.assertTrue(any('/RequirementDraft: required-property mismatch' in x for x in found))
        self.assertTrue(any('/AssumptionDraft: required-property mismatch' in x for x in found))
        for broken in ({'type': 'object', 'properties': {'x': {'type': 'string'}}, 'required': [], 'additionalProperties': False},
                       {'type': 'object', 'properties': {}, 'required': [], 'additionalProperties': True}):
            self.assertTrue(schema_defects(broken))

    def test_nullable_and_literal_semantics_are_explicit(self):
        schema = ProductPlanningCore._response_schema(RequirementAnalysis, CONTRACT)
        self.assertIn('behavior_lineage', schema['required'])
        self.assertIn({'type': 'null'}, schema['properties']['behavior_lineage']['anyOf'])
        requirement = schema['$defs']['RequirementDraft']
        self.assertIn('priority', requirement['required'])
        self.assertIn({'type': 'null'}, requirement['properties']['priority']['anyOf'])
        assumption = schema['$defs']['AssumptionDraft']
        self.assertIn('approval_status', assumption['required'])
        self.assertEqual(assumption['properties']['approval_status']['const'], 'not_customer_approved')
        decisions = ProductPlanningCore._response_schema(TaskModelAssignments, CONTRACT)
        for field in ('previous_configuration', 'failure_evidence'):
            self.assertIn(field, decisions['$defs']['ModelDecisionProposal']['required'])
            self.assertIn({'type': 'null'}, decisions['$defs']['ModelDecisionProposal']['properties'][field]['anyOf'])

    def test_unknown_contract_is_not_silently_legacy(self):
        for contract in ('strict-planning-output/2', '', False):
            with self.subTest(contract=contract), self.assertRaises(CodexBlocked):
                ProductPlanningCore._response_schema(RequirementAnalysis, contract)
            with self.subTest(parser_contract=contract), self.assertRaises(CodexBlocked):
                ProductPlanningCore._parse_response(RequirementAnalysis, '{}', contract)


class LineageSemanticsTests(unittest.TestCase):
    def parse_normalize(self, data):
        _, segments = fixture()
        parsed = ProductPlanningCore._parse_response(RequirementAnalysis, json.dumps(data), CONTRACT)
        return normalize_analysis(parsed, segments, hashlib.sha256(SOURCE.encode()).hexdigest())

    def test_wire_null_is_absence_only_and_raw_is_not_mutated(self):
        data, segments = fixture(wire_null=True)
        text = json.dumps(data, indent=2)
        before = copy.deepcopy(data)
        parsed = ProductPlanningCore._parse_response(RequirementAnalysis, text, CONTRACT)
        canonical = normalize_analysis(parsed, segments, 'a' * 64).model_dump(mode='json')
        self.assertNotIn('behavior_lineage', canonical)
        self.assertTrue(all('behavior_lineage_version' not in r for r in canonical['requirements']))
        self.assertTrue(all(not r['approved_by_customer'] for r in canonical['requirements']))
        self.assertEqual(data, before)
        self.assertEqual(text, json.dumps(data, indent=2))
        self.assertEqual(ProductPlanningCore._parse_response(RequirementAnalysis, text, CONTRACT), parsed)
        with self.assertRaises(ValueError):
            RequirementAnalysis.model_validate(data)
        with self.assertRaises(ValueError):
            ProductPlanningCore._parse_response(RequirementAnalysis, text, None)
        with self.assertRaises(ValueError):
            AcceptedAnalysis.model_validate({**canonical, 'behavior_lineage': None})

    def test_legacy_omission_remains_unchanged(self):
        data, segments = fixture()
        direct = normalize_analysis(RequirementAnalysis.model_validate(data), segments, 'a' * 64)
        new = normalize_analysis(ProductPlanningCore._parse_response(RequirementAnalysis, json.dumps(data), CONTRACT), segments, 'a' * 64)
        self.assertEqual(direct.model_dump(mode='json'), new.model_dump(mode='json'))
        self.assertNotIn('behavior_lineage', direct.model_dump(mode='json'))

    def test_valid_lineage_preserves_exact_sources_parents_markers_and_issues(self):
        data, _ = fixture(lineage=True)
        accepted = self.parse_normalize(data)
        reloaded = validate_planning_input(accepted.model_dump(mode='json'))
        self.assertEqual(accepted.model_dump(mode='json'), reloaded.model_dump(mode='json'))
        entry = accepted.behavior_lineage.behaviors[0]
        source_entry = data['behavior_lineage']['behaviors'][0]
        self.assertEqual([o.model_dump() for o in entry.obligations], source_entry['obligations'])
        parent = next(r for r in accepted.requirements if r.normalized == data['requirements'][1]['normalized'])
        self.assertEqual(entry.provenance_requirement_ids, [parent.requirement_id])
        child = next(r for r in accepted.requirements if r.requirement_id == entry.behavior_requirement_id)
        self.assertEqual(child.behavior_lineage_version, 1)
        issue = next(i for i in accepted.issues if i.severity == 'blocking')
        self.assertIn(child.requirement_id, issue.affected_requirement_ids)
        self.assertEqual(entry.inherited_blocking_issue_ids, [issue.issue_id])

    def test_malformed_or_fabricated_lineage_never_becomes_absence(self):
        for case in ('object', 'empty', 'obligations', 'blank', 'quote', 'source', 'parent', 'derived_parent', 'duplicate_parent', 'behavior', 'duplicate', 'bool_version', 'version', 'duplicate_normalized'):
            data, _ = fixture(lineage=True)
            lineage = data['behavior_lineage']; entry = lineage['behaviors'][0]
            if case == 'object': data['behavior_lineage'] = {}
            elif case == 'empty': lineage['behaviors'] = []
            elif case == 'obligations': entry['obligations'] = []
            elif case == 'blank': entry['obligations'][0]['quote'] = '  '
            elif case == 'quote': entry['obligations'][0]['quote'] = 'invented provenance'
            elif case == 'source': entry['obligations'][0]['source_id'] = 'SRC-000000000000'
            elif case == 'parent': entry['provenance_draft_ids'] = ['R999']
            elif case == 'derived_parent': entry['provenance_draft_ids'] = ['R7']
            elif case == 'duplicate_parent': entry['provenance_draft_ids'] = ['R2', 'R2']
            elif case == 'behavior': entry['behavior_draft_id'] = 'R999'
            elif case == 'duplicate': lineage['behaviors'].append(copy.deepcopy(entry))
            elif case == 'bool_version': lineage['schema_version'] = True
            elif case == 'version': lineage['schema_version'] = 2
            else:
                clone = copy.deepcopy(data['requirements'][-1]); clone['draft_id'] = 'R8'; data['requirements'].append(clone)
            with self.subTest(case=case), self.assertRaises(ValueError):
                self.parse_normalize(data)

    def test_reload_rejects_lost_issue_and_marker_inconsistency(self):
        accepted = self.parse_normalize(fixture(lineage=True)[0]).model_dump(mode='json')
        child = accepted['behavior_lineage']['behaviors'][0]['behavior_requirement_id']
        for case in ('issue', 'declared_issues', 'marker', 'lineage'):
            data = copy.deepcopy(accepted)
            if case == 'issue':
                for i in data['issues']: i['affected_requirement_ids'] = [x for x in i['affected_requirement_ids'] if x != child]
            elif case == 'declared_issues': data['behavior_lineage']['behaviors'][0]['inherited_blocking_issue_ids'] = []
            elif case == 'marker':
                for r in data['requirements']: r.pop('behavior_lineage_version', None)
            else: data.pop('behavior_lineage')
            with self.subTest(case=case), self.assertRaises(ValueError):
                validate_planning_input(data)

    def test_false_authority_and_unknown_source_rejected(self):
        for case in ('approved_proposal', 'authorization_false', 'unknown_source'):
            data, _ = fixture()
            if case == 'approved_proposal': data['requirements'][0].update(origin='planning_proposal', approved_by_customer=True)
            elif case == 'authorization_false': data['requirements'][3]['authorization_required'] = False
            else: data['requirements'][0]['source_ids'] = ['SRC-000000000000']
            with self.subTest(case=case), self.assertRaises(ValueError): self.parse_normalize(data)


class PersistenceContractTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='pello-m31-test-')
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.source = self.base / 'source.md'
        self.source.write_text(SOURCE, encoding='utf-8')
        self.backend = CaptureBackend(fixture(wire_null=True)[0])
        self.core = ProductPlanningCore(self.base / 'runtime', backend=self.backend, capabilities=CAPABILITIES)
        self.pid = 'schema-local'
        self.core.create_project(self.source, project_id=self.pid)
        self.phase = 'schema-probe'
        self.payload = {'purpose': 'Deterministic offline schema fixture only'}

    def invoke(self, core=None):
        return (core or self.core)._invoke(self.pid, 1, self.phase, 'planner', self.payload, RequirementAnalysis)

    def operation(self, phase=None):
        with self.core.db() as cx:
            return dict(cx.execute('SELECT * FROM pello_product_operations WHERE project_id=? AND phase=?', (self.pid, phase or self.phase)).fetchone())

    def change_request(self, request):
        with self.core.db() as cx:
            cx.execute('UPDATE pello_product_operations SET request=? WHERE project_id=? AND phase=?', (json.dumps(request), self.pid, self.phase))

    def legacy(self):
        self.backend.response = fixture()[0]
        self.invoke()
        request = json.loads(self.operation()['request'])
        request.pop('response_contract')
        request['schema_sha256'] = canonical_hash(RequirementAnalysis.model_json_schema())
        self.change_request(request)

    def test_submitted_written_and_journal_schema_are_identical(self):
        _, raw = self.invoke()
        operation = self.operation(); request = json.loads(operation['request'])
        path = self.core.folder(self.pid) / 'evidence/version-1' / self.phase / 'output-schema.json'
        written = json.loads(path.read_text(encoding='utf-8'))
        self.assertEqual(request['response_contract'], CONTRACT)
        self.assertEqual(schema_defects(written), [])
        self.assertEqual(written, self.backend.calls[0]['schema'])
        self.assertEqual(canonical_hash(written), request['schema_sha256'])
        self.assertEqual(raw, self.backend.responses[0])
        self.assertEqual(json.loads(operation['response']), self.backend.responses[0])
        self.assertIsNone(json.loads(raw['final_response'])['behavior_lineage'])

    def test_new_completed_replay_preserves_raw_and_charges(self):
        first, raw = self.invoke(); before = self.operation()
        restarted = ProductPlanningCore(self.core.root, backend=self.backend, capabilities=CAPABILITIES)
        second, replayed = self.invoke(restarted)
        self.assertEqual(first.model_dump(), second.model_dump())
        self.assertEqual(raw, replayed)
        self.assertEqual(self.operation(), before)
        self.assertEqual(len(self.backend.calls), 1)
        self.assertEqual(self.core.project_row(self.pid)['used_turns'], 1)

    def test_legacy_completed_replay_uses_original_schema_and_parser(self):
        self.legacy(); before = self.operation()
        parsed, _ = self.invoke()
        self.assertNotIn('behavior_lineage', parsed.model_dump(mode='json'))
        self.assertEqual(self.operation(), before)
        self.assertEqual(len(self.backend.calls), 1)
        # An explicit null remains invalid for a historical response contract.
        response = json.loads(before['response']); value = json.loads(response['final_response']); value['behavior_lineage'] = None
        response['final_response'] = json.dumps(value)
        with self.core.db() as cx:
            cx.execute('UPDATE pello_product_operations SET response=? WHERE project_id=? AND phase=?', (json.dumps(response), self.pid, self.phase))
        with self.assertRaises(ValueError): self.invoke()
        self.assertEqual(len(self.backend.calls), 1)

    def test_unknown_missing_hash_and_correlated_request_mismatch_fail_closed(self):
        self.invoke(); original = json.loads(self.operation()['request'])
        for field, value in (('response_contract', 'unrecognized/9'), ('schema_sha256', None),
                             ('input_sha256', '0' * 64), ('schema_name', 'Other'), ('role', 'reviewer'), ('phase', 'different')):
            altered = copy.deepcopy(original)
            if value is None: altered.pop(field)
            else: altered[field] = value
            self.change_request(altered)
            with self.subTest(field=field), self.assertRaises(CodexBlocked): self.invoke()
        self.change_request(original)
        self.assertEqual(len(self.backend.calls), 1)

    def test_saved_result_recovery_does_not_resubmit_or_alter_raw(self):
        _, raw = self.invoke()
        result_path = self.core.folder(self.pid) / 'evidence/version-1' / self.phase / 'codex_result.json'
        result_path.write_text(json.dumps(raw), encoding='utf-8')
        with self.core.db() as cx:
            cx.execute("UPDATE pello_product_operations SET status='IN_FLIGHT',response=NULL WHERE project_id=? AND phase=?", (self.pid, self.phase))
        parsed, recovered = self.invoke()
        self.assertIsNone(parsed.behavior_lineage)
        self.assertEqual(recovered, raw)
        self.assertEqual(json.loads(self.operation()['response']), raw)
        self.assertEqual(self.operation()['status'], 'COMPLETED')
        self.assertEqual(len(self.backend.calls), 1)
        self.assertEqual(self.core.project_row(self.pid)['used_turns'], 1)

    def test_unresolved_historical_operation_is_not_upgraded_or_retried(self):
        self.legacy()
        with self.core.db() as cx:
            cx.execute("UPDATE pello_product_operations SET status='IN_FLIGHT',response=NULL WHERE project_id=? AND phase=?", (self.pid, self.phase))
        before = self.operation()
        with self.assertRaisesRegex(CodexBlocked, 'reconciliation'): self.invoke()
        self.assertEqual(self.operation(), before)
        self.assertNotIn('response_contract', json.loads(before['request']))
        self.assertEqual(len(self.backend.calls), 1)

    def test_valid_lineage_survives_sqlite_roundtrip(self):
        self.backend.response = fixture(lineage=True)[0]
        accepted = self.core.understand(self.pid)
        stored = self.core.version_row(self.pid)['analysis']
        reloaded = validate_planning_input(json.loads(stored)).model_dump(mode='json')
        self.assertEqual(accepted, reloaded)
        self.assertEqual(accepted['behavior_lineage']['schema_version'], 1)
        self.assertTrue(accepted['behavior_lineage']['behaviors'][0]['inherited_blocking_issue_ids'])

    def test_reprocessing_new_null_and_valid_lineage_without_model_repeat(self):
        for lineage in (False, True):
            with self.subTest(lineage=lineage):
                pid = 'reprocess-' + str(lineage).lower()
                self.core.create_project(self.source, project_id=pid)
                self.backend.response = fixture(lineage=lineage, wire_null=not lineage)[0]
                before = self.core.understand(pid)
                with self.assertRaisesRegex(CodexBlocked, 'reviewed'):
                    self.core.reprocess_analysis(pid, reason='Unit reprocessing precondition')
                self.core.review_analysis(pid)
                calls = len(self.backend.calls)
                result = self.core.reprocess_analysis(pid, reason='Unit version-aware deterministic reprocessing')
                self.assertFalse(result['changed'])
                self.assertEqual(len(self.backend.calls), calls)
                self.assertEqual(json.loads(self.core.version_row(pid)['analysis']), before)

    def test_reprocessing_historical_null_remains_rejected(self):
        self.backend.response = fixture()[0]
        self.core.understand(self.pid); self.core.review_analysis(self.pid)
        with self.core.db() as cx:
            row = cx.execute("SELECT request,response FROM pello_product_operations WHERE project_id=? AND phase='understand'", (self.pid,)).fetchone()
            request = json.loads(row['request']); request.pop('response_contract'); request['schema_sha256'] = canonical_hash(RequirementAnalysis.model_json_schema())
            response = json.loads(row['response']); value = json.loads(response['final_response']); value['behavior_lineage'] = None; response['final_response'] = json.dumps(value)
            cx.execute("UPDATE pello_product_operations SET request=?,response=? WHERE project_id=? AND phase='understand'", (json.dumps(request), json.dumps(response), self.pid))
        calls = len(self.backend.calls)
        with self.assertRaises(ValueError): self.core.reprocess_analysis(self.pid, reason='Historical explicit null must fail')
        self.assertEqual(len(self.backend.calls), calls)

    def test_source_stop_budget_and_context_guards_block_before_backend(self):
        (self.core.root / 'STOP').write_text('operator stop', encoding='utf-8')
        with self.assertRaisesRegex(CodexBlocked, 'STOP'): self.invoke()
        (self.core.root / 'STOP').unlink()
        with self.core.db() as cx:
            cx.execute('UPDATE pello_product_projects SET used_turns=max_turns WHERE project_id=?', (self.pid,))
        with self.assertRaisesRegex(CodexBlocked, 'budget'): self.invoke()
        with self.core.db() as cx:
            cx.execute('UPDATE pello_product_projects SET used_turns=0 WHERE project_id=?', (self.pid,))
        self.payload = {'oversized': 'x' * 60000}
        with self.assertRaisesRegex(ValueError, '55,000'): self.invoke()
        self.payload = {'purpose': 'source drift'}
        self.source.write_text(SOURCE + '\nChanged source.\n', encoding='utf-8')
        with self.assertRaisesRegex(CodexBlocked, 'changed'): self.invoke()
        self.assertEqual(self.backend.calls, [])

    def test_graph_authorization_and_review_gates_remain_fail_closed(self):
        analysis = sample(); graph = proposal(analysis)
        checked = validate_architecture(ArchitectureProposal.model_validate(graph), analysis)
        self.assertIn('INTAKE', checked['ready'])
        self.assertIn('authorization', checked['blockers']['VENDOR'])
        self.assertFalse(checked['execution_authorized'])
        graph['nodes'][0]['depends_on'] = ['INVOICE']
        with self.assertRaises(ValueError): validate_architecture(ArchitectureProposal.model_validate(graph), analysis)
        with self.assertRaises(ValueError): validate_architecture(ArchitectureProposal.model_validate(proposal(analysis)), analysis, offline_scope={})
        with self.assertRaises(ValueError):
            AnalysisReview(verdict='PASS', findings=[], coverage='incomplete', contradictions='adequate', blocking_classification='adequate', source_traceability='adequate', exclusions_and_untrusted_text='preserved', rationale='Mandatory review failure cannot pass')
        with self.assertRaises(ValueError):
            EngineeringReview(verdict='PASS', scope='correct', correctness='adequate', test_evidence='fail', safety_and_preservation='adequate', findings=[], rationale='A test fail cannot pass')


if __name__ == '__main__':
    unittest.main()
