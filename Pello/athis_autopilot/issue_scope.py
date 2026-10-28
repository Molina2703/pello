"""Explicitly isolated offline issue-scope evaluation; no production review ingestion.

The caller's harness witness is a test trust input, not an authorization primitive.
Same-owner processes can forge fixture files; ordinary Core callers never load them.
"""
from dataclasses import dataclass
from contextlib import closing
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import tempfile
from typing import Annotated, Literal
from pydantic import Field
from .messages import Message, Identifier, Text

Digest = Annotated[str, Field(pattern=r'^[0-9a-f]{64}$')]
RequirementId = Annotated[str, Field(pattern=r'^REQ-[0-9a-f]{12}$')]
IssueId = Annotated[str, Field(pattern=r'^ISS-[0-9a-f]{12}$')]


def scope_digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                    separators=(',', ':')).encode()).hexdigest()


class ScopeCitation(Message):
    source_id: str = Field(pattern=r'^SRC-[0-9a-f]{12}$')
    quote: Text


class ScopeDecision(Message):
    contract: Literal['issue_scope/1']
    project_id: Identifier
    source_version: int = Field(ge=1)
    analysis_revision: int = Field(ge=1)
    analysis_digest: Digest
    node_digest: Digest
    original_requirement_id: RequirementId
    behavior_requirement_id: RequirementId
    issue_id: IssueId
    target_task_id: Identifier
    behavior_text: Text
    evidence: list[ScopeCitation] = Field(min_length=1, max_length=20)
    verdict: Literal['APPLIES', 'DOES_NOT_APPLY', 'UNCERTAIN']
    justification: Text
    reviewer_origin: Identifier
    review_ref: Identifier


class ScopeReview(Message):
    contract: Literal['issue_scope/1']
    decisions: list[ScopeDecision] = Field(min_length=1, max_length=30)


@dataclass(frozen=True)
class OfflineScopeWitness:
    """Externally supplied harness expectation, deliberately absent from planning JSON."""
    fixture_id: str
    review_digest: str
    reviewer_origin: str
    review_ref: str

    def __post_init__(self):
        if (any(type(v) is not str for v in (self.fixture_id, self.review_digest, self.reviewer_origin, self.review_ref))
                or not re.fullmatch(r'[0-9a-f]{32}', self.fixture_id)
                or not re.fullmatch(r'[0-9a-f]{64}', self.review_digest)
                or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,95}', self.reviewer_origin)
                or self.reviewer_origin != 'independent_semantic_session'
                or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,95}', self.review_ref)):
            raise ValueError('Invalid isolated harness witness')


@dataclass(frozen=True)
class OfflineScopeReview:
    root: Path
    project_id: str
    witness: OfflineScopeWitness

    def __post_init__(self):
        if type(self.witness) is not OfflineScopeWitness:
            raise ValueError('An explicit offline harness witness is required')
        self._fixture_root()

    def _fixture_root(self):
        root = Path(self.root).absolute()
        temp = Path(tempfile.gettempdir()).resolve()
        resolved = root.resolve()
        if (root != resolved or resolved == temp or not resolved.is_relative_to(temp)
                or any(p.is_symlink() for p in (root, *root.parents) if p != temp and p.is_relative_to(temp))):
            raise ValueError('Scope evaluation is restricted to an isolated temporary fixture')
        if (root / 'STOP').exists():
            raise ValueError('Offline fixture STOP is active')
        try:
            marker = json.loads((root / '.offline-scope-fixture.json').read_text(encoding='utf8'))
        except (OSError, ValueError) as exc:
            raise ValueError('Missing isolated fixture registration') from exc
        if marker != {'contract': 'isolated_scope_fixture/1', 'fixture_id': self.witness.fixture_id,
                      'project_id': self.project_id}:
            raise ValueError('Offline fixture registration differs from harness witness')
        return resolved

    def verified_releases(self, analysis, architecture):
        """Re-read authoritative fixture records on every call; never cache a verified flag."""
        from .product_planning import AnalysisReview, MarkdownSource, validate_planning_input
        root = self._fixture_root()
        db = root / 'jobs.sqlite3'
        if not db.is_file() or db.is_symlink():
            raise ValueError('Missing isolated SQLite state')
        try:
            with closing(sqlite3.connect(db.as_uri() + '?mode=ro', uri=True)) as cx:
                cx.row_factory = sqlite3.Row
                cx.execute('PRAGMA query_only=ON')
                cx.execute('BEGIN')
                project = cx.execute('SELECT * FROM pello_product_projects WHERE project_id=?', (self.project_id,)).fetchone()
                if project is None:
                    raise ValueError('Unknown offline project')
                version = cx.execute('SELECT * FROM pello_product_versions WHERE project_id=? AND version=?',
                                     (self.project_id, project['current_version'])).fetchone()
                history = cx.execute('SELECT * FROM pello_product_analysis_history WHERE project_id=? AND version=? ORDER BY revision DESC LIMIT 1',
                                     (self.project_id, project['current_version'])).fetchone()
                operation = cx.execute('SELECT * FROM pello_product_operations WHERE project_id=? AND version=? AND phase=?',
                                       (self.project_id, project['current_version'], 'offline-issue-scope')).fetchone()
                if version is None or history is None or operation is None:
                    raise ValueError('Missing authoritative offline review or analysis')
                version, history, operation, project = map(dict, (version, history, operation, project))
        except sqlite3.Error as exc:
            raise ValueError('Offline scope state is unavailable') from exc
        if (history['status'] != 'ANALYSIS_ACCEPTED' or not history['review_json']
                or not version['analysis'] or not history['analysis_json']):
            raise ValueError('Offline analysis must have an accepted fixture review')
        if AnalysisReview.model_validate_json(history['review_json']).verdict != 'PASS':
            raise ValueError('Offline analysis lacks fixture review PASS')
        saved = validate_planning_input(json.loads(history['analysis_json']))
        canonical = saved.model_dump(mode='json')
        if (canonical != json.loads(version['analysis']) or canonical != analysis.model_dump(mode='json')
                or saved.behavior_lineage is None
                or saved.source_hash != version['source_hash'] or saved.source_hash != project['source_hash']
                or [s.model_dump() for s in MarkdownSource.parse(version['source_text'])] != [s.model_dump() for s in saved.source_segments]
                or json.loads(version['source_map']) != [s.model_dump() for s in saved.source_segments]):
            raise ValueError('Offline scope analysis identity, source or lineage changed')
        # Verify current source bytes as Core does; fixture state cannot silently outlive source drift.
        try:
            source_digest = hashlib.sha256(Path(project['source_path']).read_bytes()).hexdigest()
        except OSError as exc:
            raise ValueError('Offline source is unavailable') from exc
        if source_digest != saved.source_hash:
            raise ValueError('Offline source has changed')
        expected_request = {'mode': 'isolated_offline_scope', 'fixture_id': self.witness.fixture_id,
                            'review_ref': self.witness.review_ref}
        if (operation['role'] != 'reviewer' or operation['status'] != 'COMPLETED'
                or not isinstance(operation['request'], str) or not isinstance(operation['response'], str)
                or json.loads(operation['request']) != expected_request or not operation['response']):
            raise ValueError('Unverified offline review origin or operation provenance')
        response = json.loads(operation['response'])
        if scope_digest(response) != self.witness.review_digest:
            raise ValueError('Offline review differs from externally supplied harness witness')
        review = ScopeReview.model_validate(response)
        reqs = {r.requirement_id: r for r in saved.requirements}
        nodes = {n.task_id: n for n in architecture.nodes}
        issues = {i.issue_id: i for i in saved.issues}
        lineage = {b.behavior_requirement_id: b for b in saved.behavior_lineage.behaviors}
        sources = {s.source_id: s for s in saved.source_segments}
        releases = set()
        seen = set()
        for d in review.decisions:
            key = (d.target_task_id, d.behavior_requirement_id, d.issue_id)
            if key in seen:
                raise ValueError('Duplicate or conflicting scope decisions')
            seen.add(key)
            if (d.project_id != self.project_id or d.source_version != project['current_version']
                    or d.analysis_revision != history['revision'] or d.analysis_digest != scope_digest(canonical)
                    or d.reviewer_origin != self.witness.reviewer_origin or d.review_ref != self.witness.review_ref):
                raise ValueError('Stale or mismatched review identity')
            node, behavior, parent = nodes.get(d.target_task_id), reqs.get(d.behavior_requirement_id), reqs.get(d.original_requirement_id)
            relation, issue = lineage.get(d.behavior_requirement_id), issues.get(d.issue_id)
            if (node is None or behavior is None or parent is None or relation is None or issue is None
                    or node.operation_kind != 'local_logic' or behavior.behavior_lineage_version != 1
                    or relation.relationship != 'decomposition' or d.original_requirement_id not in relation.provenance_requirement_ids
                    or d.behavior_requirement_id not in node.requirement_ids
                    or d.node_digest != scope_digest(node.model_dump(mode='json'))
                    or d.behavior_text != behavior.normalized or issue.severity != 'blocking'
                    or not {d.original_requirement_id, d.behavior_requirement_id} <= set(issue.affected_requirement_ids)
                    or d.issue_id not in relation.inherited_blocking_issue_ids):
                raise ValueError('Decision does not match an exact local decomposition association')
            evidence = [(e.source_id, e.quote) for e in d.evidence]
            if len(evidence) != len(set(evidence)):
                raise ValueError('Duplicate semantic evidence')
            for source_id, quote in evidence:
                if (source_id not in sources or source_id not in behavior.source_ids
                        or source_id not in parent.source_ids or source_id not in issue.source_ids
                        or quote not in sources[source_id].text):
                    raise ValueError('Semantic evidence is absent or not source-backed')
            if d.verdict == 'DOES_NOT_APPLY':
                releases.add(key)
        return releases
