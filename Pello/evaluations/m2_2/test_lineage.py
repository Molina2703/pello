"""M2.2 pre-implementation protected checks for the conservative contract."""
import copy
import unittest
from athis_autopilot.product_planning import MarkdownSource, RequirementAnalysis, normalize_analysis, validate_planning_input
from tests.test_product_planning import complete_analysis

class BehavioralLineageChecks(unittest.TestCase):
    def setUp(self):
        self.source = '# Test\n\nCapture each request locally.\n\nThe vendor system is unavailable.\n\nDo not issue refunds automatically.\n\nAuthorization is required.\n'
        self.segments = MarkdownSource.parse(self.source)
        self.raw = complete_analysis({'source_segments':[x.model_dump() for x in self.segments]})
        parent = copy.deepcopy(self.raw['requirements'][1])
        parent.update(source_ids=[self.segments[2].source_id], draft_id='R7', normalized='Record the unavailable vendor outcome locally.', category='functional', depends_on=[], external_dependencies=[], external_effects=[])
        self.raw['requirements'].append(parent)
        self.raw['behavior_lineage'] = {'schema_version':1, 'behaviors':[{'behavior_draft_id':'R7', 'relationship':'source_related', 'provenance_draft_ids':['R2'], 'obligations':[{'source_id':self.segments[2].source_id,'quote':self.segments[2].text}]}]}
    def normalize(self, raw=None):
        return normalize_analysis(RequirementAnalysis.model_validate(raw or self.raw), self.segments, 'a'*64)
    def test_stable_relationship_and_blocking_issue_inheritance(self):
        a=self.normalize(); b=self.normalize()
        self.assertEqual(a.model_dump(), b.model_dump())
        item=a.behavior_lineage.behaviors[0]
        self.assertEqual(item.relationship,'source_related')
        issue=next(x for x in a.issues if x.severity=='blocking')
        self.assertIn(item.behavior_requirement_id,issue.affected_requirement_ids)
        self.assertIn(item.provenance_requirement_ids[0],issue.affected_requirement_ids)
        self.assertEqual(validate_planning_input(a.model_dump()).model_dump(),a.model_dump())
    def test_fail_closed_for_bad_lineage(self):
        for edit in ('bad_source','bad_quote','bad_parent','unsupported','duplicate','bad_behavior','null'):
            v=copy.deepcopy(self.raw); entry=v['behavior_lineage']['behaviors'][0]
            if edit=='bad_source': entry['obligations'][0]['source_id']='SRC-000000000000'
            elif edit=='bad_quote': entry['obligations'][0]['quote']='invented evidence'
            elif edit=='bad_parent': entry['provenance_draft_ids']=['R999']
            elif edit=='unsupported': v['behavior_lineage']['schema_version']=2
            elif edit=='duplicate': v['behavior_lineage']['behaviors'].append(copy.deepcopy(entry))
            elif edit=='bad_behavior': entry['behavior_draft_id']='R999'
            else: v['behavior_lineage']=None
            with self.subTest(edit=edit), self.assertRaises(ValueError): self.normalize(v)
    def test_missing_inherited_issue_on_reload_is_rejected(self):
        a=self.normalize().model_dump(mode='json'); behavior=a['behavior_lineage']['behaviors'][0]['behavior_requirement_id']
        for issue in a['issues']: issue['affected_requirement_ids']=[x for x in issue['affected_requirement_ids'] if x!=behavior]
        with self.assertRaises(ValueError): validate_planning_input(a)
    def test_legacy_serialization_is_unchanged(self):
        del self.raw['behavior_lineage']
        a=self.normalize(); data=a.model_dump(mode='json')
        self.assertNotIn('behavior_lineage',data)
        self.assertEqual(validate_planning_input(data).model_dump(mode='json'),data)
    def test_duplicate_normalized_behavior_is_rejected(self):
        clone=copy.deepcopy(self.raw['requirements'][-1]); clone['draft_id']='R8'; self.raw['requirements'].append(clone)
        with self.assertRaises(ValueError): self.normalize()

if __name__=='__main__': unittest.main()
