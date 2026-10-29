"""Protected M2.7 acceptance, fixed before candidate implementation.

Only controlled fixture data and repository planning code are executed.
Semantic approval is a separate review; strings cannot prove business meaning.
"""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from athis_autopilot.product_planning import AcceptedAnalysis, validate_planning_input
from athis_autopilot.planning_contracts import (
    ArchitectureProposal, FunctionalIncrements, IncrementContracts,
    validate_architecture, validate_increments, validate_contracts, manifest_from_contracts,
)
from athis_autopilot.planning_diagnostics import inspect_scope_planning
from athis_autopilot.pipeline import IncrementalPipeline
from athis_autopilot.engines import CodexBlocked
from evaluations.m2_3.fixture_support import ROOT, PHASE, parcel, digest

DONE = ['W01', 'W02', 'W03', 'W04']
ISSUE = 'specification:ISS-bf95e4f6bde7'


class R32DecompositionAcceptance(unittest.TestCase):
    def setUp(self):
        from evaluations.m2_7.fixture import setup
        self.tmp = tempfile.TemporaryDirectory(prefix='pello_m27_tests_')
        self.addCleanup(self.tmp.cleanup)
        self.core, self.payload, self.stages, self.meta = setup(Path(self.tmp.name) / 'runtime')
        self.a = AcceptedAnalysis.model_validate(self.payload['requirements'])
        self.g = ArchitectureProposal.model_validate(self.stages['architecture']['proposal'])
        self.i = FunctionalIncrements.model_validate(self.stages['increments']['proposal'])
        self.c = IncrementContracts.model_validate(self.stages['contracts']['proposal'])

    def context(self):
        from evaluations.m2_7.fixture import scoped
        return scoped(self.core, self.payload, self.stages, self.meta)

    def graph(self, scope=None, completed=DONE, a=None, g=None):
        return validate_architecture(g or self.g, a or self.a, completed=completed, offline_scope=scope)

    def test_original_baseline_and_original_obligations_preserved(self):
        with tempfile.TemporaryDirectory(prefix='pello_m27_old_') as td:
            _, old, _ = parcel(Path(td) / 'runtime')
        before = {r['requirement_id']: r for r in old['requirements']['requirements']}
        after = {r.requirement_id: r.model_dump(mode='json') for r in self.a.requirements}
        for rid, req in before.items():
            self.assertEqual(req, after[rid], rid)
        old_issues = {x['issue_id']: x for x in old['requirements']['issues']}
        for item in self.a.issues:
            saved = old_issues[item.issue_id]
            current = item.model_dump(mode='json')
            if item.issue_id == self.meta['issue']:
                self.assertEqual(set(current.pop('affected_requirement_ids')),
                                 set(saved['affected_requirement_ids']) | {self.meta['behavior_id']})
                saved = {k: v for k, v in saved.items() if k != 'affected_requirement_ids'}
            self.assertEqual(current, saved)
        lineages = {b.behavior_requirement_id: b for b in self.a.behavior_lineage.behaviors}
        self.assertEqual(lineages[self.meta['composite']].relationship, 'source_related')
        self.assertEqual(lineages[self.meta['composite']].model_dump(mode='json'),
                         next(x for x in old['requirements']['behavior_lineage']['behaviors']
                              if x['behavior_requirement_id'] == self.meta['composite']))
        narrow = lineages[self.meta['behavior_id']]
        self.assertEqual(narrow.relationship, 'decomposition')
        self.assertEqual(narrow.provenance_requirement_ids, [self.meta['parent']])
        self.assertIn(self.meta['issue'], narrow.inherited_blocking_issue_ids)
        self.assertTrue(narrow.obligations)
        nodes = {n.task_id: n for n in self.g.nodes}
        self.assertNotIn(self.meta['composite'], nodes['W05'].requirement_ids)
        self.assertIn(self.meta['composite'], nodes['W08'].requirement_ids)
        self.assertIn(self.meta['parent'], nodes['W08'].requirement_ids)
        self.assertIn(self.meta['behavior_id'], nodes['W05'].requirement_ids)
        self.assertEqual(nodes['W05'].depends_on, ['W04'])
        for rid in ('REQ-84510ef4d5fe', 'REQ-70cc26e44095', 'REQ-4449728ccdd6',
                    'REQ-3e5173a00d0d', 'REQ-81d8c8fd191a'):
            self.assertIn(rid, nodes['W05'].requirement_ids)
        claims = after['REQ-81260edf4501']['normalized']
        self.assertIn('A–B', claims)
        self.assertIn('C–D', claims)
        self.assertIn(ISSUE, self.graph()['blockers']['W05'])

    def test_all_consumers_and_dependency_gate(self):
        scope, _ = self.context()
        waiting = self.graph(scope, DONE[:-1])
        self.assertEqual(waiting['blockers']['W05'], ['dependency:W04'])
        self.assertNotIn('W05', waiting['ready'])
        graph = self.graph(scope)
        self.assertEqual(graph['blockers']['W05'], [])
        self.assertIn('W05', graph['ready'])
        self.assertIn(ISSUE, graph['original_blockers']['W05'])
        self.assertIn(['W05', self.meta['behavior_id'], self.meta['issue']], graph['scope_releases'])
        inc = validate_increments(self.i, self.g, self.a, completed=DONE, offline_scope=scope)
        self.assertEqual(inc['states']['W05'], 'ready')
        contracts = validate_contracts(self.c, self.i, self.g, self.a, completed=DONE, offline_scope=scope)
        self.assertIn('W05', contracts['readiness']['ready'])
        diag = inspect_scope_planning(self.g, self.a, completed=DONE, offline_scope=scope)
        self.assertEqual(diag['graph'], graph)
        manifest = manifest_from_contracts(self.c, self.i, self.g, self.a, offline_scope=scope)
        self.assertEqual(manifest.execution_mode, 'isolated_offline_scope')
        inspect = IncrementalPipeline.inspect_planned_manifest(manifest, completed=DONE)
        self.assertIn('W05', inspect['ready'])
        plan = self.core._compile_product_plan(self.payload, self.stages, {}, offline_scope=scope)
        self.assertFalse(plan['execution_authorized'])
        self.assertEqual(plan['manifest']['execution_mode'], 'isolated_offline_scope')
        self.assertFalse(graph['execution_authorized'])

    def test_other_branches_and_external_permissions(self):
        scope, _ = self.context()
        graph = self.graph(scope)
        self.assertIn('specification:ISS-f1ee3142ec14', graph['blockers']['W06'])
        for target in ('W07', 'W08'):
            self.assertIn('authorization', graph['blockers'][target])
            self.assertIn('dependency:W05', graph['blockers'][target])
            self.assertEqual(sum(b.startswith('resource:') for b in graph['blockers'][target]), 4)
            for issue in ('ISS-34ee2e748ce4', 'ISS-69a8509a76a6'):
                self.assertIn('specification:' + issue, graph['blockers'][target])
        self.assertIn(ISSUE, graph['blockers']['W08'])
        self.assertIn('dependency:W07', graph['blockers']['W08'])
        w05 = next(i for i in self.i.increments if i.task_id == 'W05')
        self.assertEqual(w05.operation_kind, 'local_logic')
        self.assertEqual(w05.external_effects, [])

    def test_invalid_registration_and_replay_fail_closed(self):
        # Re-register a correct fixture for each tamper; a stored review label is insufficient.
        for field in ('node_digest', 'analysis_revision', 'project_id', 'target_task_id',
                      'original_requirement_id', 'behavior_requirement_id', 'issue_id', 'evidence'):
            scope, _ = self.context()
            with self.core.db() as cx:
                response = json.loads(cx.execute(
                    'SELECT response FROM pello_product_operations WHERE project_id=? AND phase=?',
                    ('parcel', PHASE)).fetchone()[0])
                d = next(d for d in response['decisions'] if d['target_task_id'] == 'W05')
                if field == 'analysis_revision': d[field] += 1
                elif field == 'evidence': d[field][0]['quote'] = 'Fabricated source resolution.'
                else: d[field] = '0' * 64 if field.endswith('digest') else 'WRONG'
                cx.execute('UPDATE pello_product_operations SET response=? WHERE project_id=? AND phase=?',
                           (json.dumps(response), 'parcel', PHASE))
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.graph(scope)
            self.assertIn(ISSUE, self.graph()['blockers']['W05'])

    def test_invalid_lineage_and_changed_node_rejected(self):
        scope, _ = self.context()
        node = self.g.model_copy(deep=True)
        next(n for n in node.nodes if n.task_id == 'W05').objective += ' Changed'
        with self.assertRaises(ValueError): self.graph(scope, g=node)
        for change in ('quote', 'parent', 'inheritance', 'marker'):
            data = self.a.model_dump(mode='json')
            relation = next(b for b in data['behavior_lineage']['behaviors']
                            if b['behavior_requirement_id'] == self.meta['behavior_id'])
            if change == 'quote': relation['obligations'][0]['quote'] = 'Invented source.'
            elif change == 'parent': relation['provenance_requirement_ids'] = [self.meta['composite']]
            elif change == 'inheritance': relation['inherited_blocking_issue_ids'] = []
            else:
                next(r for r in data['requirements'] if r['requirement_id'] == self.meta['behavior_id']).pop('behavior_lineage_version')
            with self.subTest(change=change), self.assertRaises(ValueError):
                validate_planning_input(data)

    def test_fresh_process_and_conservative_production_reconstruction(self):
        from evaluations.m2_7.fixture import reconstruct
        _, witness = self.context()
        before = reconstruct(self.core.root, witness)
        code = ('import json,sys; from pathlib import Path; '
                'from evaluations.m2_7.fixture import reconstruct; '
                'print(json.dumps(reconstruct(Path(sys.argv[1]),json.loads(sys.argv[2]))))')
        proc = subprocess.run([sys.executable, '-B', '-c', code, str(self.core.root), json.dumps(witness)],
                              cwd=ROOT, text=True, encoding='utf8', capture_output=True, check=True)
        self.assertEqual(json.loads(proc.stdout), before)
        self.assertIn('W05', before['effective']['ready'])
        self.assertIn(ISSUE, before['production']['blockers']['W05'])
        self.assertFalse(before['plan']['execution_authorized'])

    def test_offline_manifest_cannot_enter_execution(self):
        scope, _ = self.context()
        manifest = manifest_from_contracts(self.c, self.i, self.g, self.a, offline_scope=scope)
        path = self.core.root / 'offline-manifest.json'
        path.write_text(manifest.model_dump_json(), encoding='utf8')
        with tempfile.TemporaryDirectory(prefix='pello_m27_pipeline_') as td:
            pipeline = IncrementalPipeline(Path(td))
            with self.assertRaises(CodexBlocked):
                pipeline.create_pipeline(ROOT / 'evidence/phase3c3/heldout-i-spec.md', Path(td), path)


if __name__ == '__main__':
    unittest.main()
