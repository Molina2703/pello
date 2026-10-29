"""Bounded ParcelProof synthetic local history. No transport or recovery capability.

Only disposable pello_m28_* direct children of the system temp directory are
accepted. These path checks are controlled-test safeguards, not OS isolation.
"""
import re
import sqlite3
import tempfile
from contextlib import closing, contextmanager
from datetime import datetime
from pathlib import Path

_STATUSES = ('REJECTED', 'RECEIVED', 'REGISTERED', 'UNKNOWN')
_APP_ID = 0x504C3238


def _identifier(value):
    if not isinstance(value, str) or re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,199}', value) is None:
        raise ValueError('Expected a bounded operation or event identifier')
    return value


def _reference(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 200 or not value.isprintable():
        raise ValueError('Expected a nonblank printable evidence or association reference')
    return value


def _timestamp(value):
    if not isinstance(value, str) or len(value) > 80:
        raise ValueError('Expected an aware ISO timestamp')
    try:
        parsed = datetime.fromisoformat(value)
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError('Timezone required')
    except (ValueError, TypeError) as exc:
        raise ValueError('Expected an aware ISO timestamp') from exc
    return value


class LocalHistory:
    """Records synthetic observations; references are never authenticated or read."""

    def __init__(self, directory):
        self._directory = Path(directory)
        path = self._checked_path()
        with self._connection() as cx:
            tables = {r[0] for r in cx.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
            app_id = cx.execute('PRAGMA application_id').fetchone()[0]
            if (tables or app_id) and (tables != {'operations', 'events'} or app_id != _APP_ID):
                raise ValueError('Refuse an unrelated SQLite database')
            cx.execute('CREATE TABLE IF NOT EXISTS operations (operation_id TEXT PRIMARY KEY, package_ref TEXT NOT NULL, authorization_ref TEXT NOT NULL, occurred_at TEXT NOT NULL)')
            cx.execute('CREATE TABLE IF NOT EXISTS events (seq INTEGER PRIMARY KEY, event_id TEXT NOT NULL UNIQUE, operation_id TEXT NOT NULL REFERENCES operations(operation_id), status TEXT CHECK(status IN (\'REJECTED\',\'RECEIVED\',\'REGISTERED\',\'UNKNOWN\') OR status IS NULL), occurred_at TEXT NOT NULL, evidence_ref TEXT NOT NULL, registration_evidence_ref TEXT, reason TEXT NOT NULL)')
            cx.execute('PRAGMA application_id = 1347170872')

    def _checked_path(self):
        root = self._directory
        try:
            if root.is_symlink() or root.is_junction() or not root.is_dir():
                raise ValueError('Disposable directory required')
            resolved = root.resolve(strict=True)
            if resolved.parent != Path(tempfile.gettempdir()).resolve() or not resolved.name.startswith('pello_m28_'):
                raise ValueError('Only disposable direct temp directories are supported')
            db = resolved / 'parcelproof.sqlite3'
            for suffix in ('', '-journal', '-wal', '-shm'):
                candidate = resolved / ('parcelproof.sqlite3' + suffix)
                if candidate.is_symlink() or candidate.is_junction() or (candidate.exists() and not candidate.is_file()):
                    raise ValueError('Database and sidecars must be regular disposable files')
            return db
        except OSError as exc:
            raise ValueError('Invalid disposable path') from exc

    @property
    def db_path(self):
        return self._checked_path()

    @contextmanager
    def _connection(self):
        with closing(sqlite3.connect(str(self._checked_path()), timeout=5)) as cx:
            cx.row_factory = sqlite3.Row
            cx.execute('PRAGMA foreign_keys = ON')
            cx.execute('PRAGMA trusted_schema = OFF')
            with cx:
                cx.execute('BEGIN IMMEDIATE')
                yield cx

    def record_operation(self, operation_id, package_ref, authorization_ref, occurred_at):
        values = (_identifier(operation_id), _reference(package_ref), _reference(authorization_ref), _timestamp(occurred_at))
        with self._connection() as cx:
            old = cx.execute('SELECT operation_id,package_ref,authorization_ref,occurred_at FROM operations WHERE operation_id=?', (operation_id,)).fetchone()
            if old is not None:
                if tuple(old) != values:
                    raise ValueError('Operation identity already has different associations')
                return False
            cx.execute('INSERT INTO operations VALUES(?,?,?,?)', values)
            return True

    def _record_event(self, operation_id, event_id, status, occurred_at, evidence_ref, registration_evidence_ref, reason):
        _identifier(operation_id); _identifier(event_id); _timestamp(occurred_at); _reference(evidence_ref)
        if registration_evidence_ref is not None:
            _reference(registration_evidence_ref)
        values = (event_id, operation_id, status, occurred_at, evidence_ref, registration_evidence_ref, reason)
        with self._connection() as cx:
            if cx.execute('SELECT 1 FROM operations WHERE operation_id=?', (operation_id,)).fetchone() is None:
                raise ValueError('Unknown prior operation')
            old = cx.execute('SELECT event_id,operation_id,status,occurred_at,evidence_ref,registration_evidence_ref,reason FROM events WHERE event_id=?', (event_id,)).fetchone()
            if old is not None:
                if tuple(old) != values:
                    raise ValueError('Event identity already has different content')
                return False
            first = cx.execute('SELECT status,reason FROM events WHERE operation_id=? AND status IS NOT NULL ORDER BY seq LIMIT 1', (operation_id,)).fetchone()
            if status is not None and first is not None and (first['status'], first['reason']) != (status, reason):
                raise ValueError('Contradictory observation; positive transitions are outside this prototype')
            cx.execute('INSERT INTO events(event_id,operation_id,status,occurred_at,evidence_ref,registration_evidence_ref,reason) VALUES(?,?,?,?,?,?,?)', values)
            return True

    def record_outcome(self, operation_id, event_id, status, occurred_at, evidence_ref, registration_evidence_ref=None):
        if not isinstance(status, str) or status not in _STATUSES:
            raise ValueError('Unsupported source outcome')
        if status == 'REGISTERED':
            _reference(registration_evidence_ref)
        elif registration_evidence_ref is not None:
            raise ValueError('Registration reference belongs only to a registration observation')
        return self._record_event(operation_id, event_id, status, occurred_at, evidence_ref, registration_evidence_ref, 'OBSERVATION')

    def record_timeout(self, operation_id, event_id, occurred_at, evidence_ref):
        return self._record_event(operation_id, event_id, 'UNKNOWN', occurred_at, evidence_ref, None, 'TIMEOUT')

    def record_resolution_reference(self, operation_id, event_id, occurred_at, evidence_ref):
        return self._record_event(operation_id, event_id, None, occurred_at, evidence_ref, None, 'UNVALIDATED_RESOLUTION_REFERENCE')

    def get_operation(self, operation_id):
        _identifier(operation_id)
        with self._connection() as cx:
            row = cx.execute('SELECT * FROM operations WHERE operation_id=?', (operation_id,)).fetchone()
            if row is None:
                raise ValueError('Unknown prior operation')
            history = [dict(r) for r in cx.execute('SELECT event_id,status,occurred_at,evidence_ref,registration_evidence_ref,reason FROM events WHERE operation_id=? ORDER BY seq', (operation_id,))]
            outcome = next((e['status'] for e in history if e['status'] is not None), None)
            return {**dict(row), 'current_outcome': outcome, 'history': history}

    def evaluate_repeat(self, operation_id):
        operation = self.get_operation(operation_id)
        unknown = operation['current_outcome'] == 'UNKNOWN'
        return {'refusal_required': unknown, 'reason': 'UNRESOLVED_UNKNOWN' if unknown else 'OUTSIDE_THIS_RULE',
                'prior_operation_id': operation_id, 'execution_authorized': False, 'retry_permitted': False,
                'resolution_references': [e['evidence_ref'] for e in operation['history'] if e['reason'] == 'UNVALIDATED_RESOLUTION_REFERENCE']}
