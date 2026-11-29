"""SQLite metadata adapter and private local files; replace this boundary for Supabase."""
import hashlib
import json
import os
from pathlib import Path
import sqlite3
from contextlib import contextmanager
from uuid import uuid4
from datetime import datetime, timezone
from .ingestion import DataError

class Repository:
    def __init__(self, root: Path):
        self.root = root
        root.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.database = root/'catalog.sqlite3'
        with self.connect() as db:
            db.execute('CREATE TABLE IF NOT EXISTS datasets (id TEXT PRIMARY KEY, owner TEXT NOT NULL, metadata TEXT NOT NULL, result TEXT)')
            db.execute('CREATE TABLE IF NOT EXISTS model_runs (dataset TEXT, owner TEXT, target TEXT, fingerprint TEXT, evidence TEXT, artifacts BLOB, PRIMARY KEY(dataset,owner,target))')
        os.chmod(self.database, 0o600)

    @contextmanager
    def connect(self):
        connection = sqlite3.connect(self.database, timeout=20)
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def create(self, owner, filename, content, synthetic=False):
        usage = sum(path.stat().st_size for path in self.root.iterdir() if path.is_file())
        if usage + len(content) > 512*1024*1024:
            raise DataError('Local storage limit of 512 MiB reached. Remove unneeded local datasets before importing more.')
        with self.connect() as db:
            if db.execute('SELECT COUNT(*) FROM datasets WHERE owner=?',(owner,)).fetchone()[0] >= 50:
                raise DataError('This local workspace supports 50 saved datasets.')
        identifier = uuid4().hex
        suffix = Path(filename).suffix.lower()
        path = self.root/f'{identifier}{suffix}'
        with path.open('xb') as file:
            file.write(content)
        os.chmod(path, 0o600)
        original_name = Path(filename.replace('\\','/')).name
        display_name = original_name if len(original_name) <= 150 else original_name[:150-len(suffix)] + suffix
        metadata = {'id':identifier,'name':display_name, 'created_at':datetime.now(timezone.utc).isoformat(), 'bytes':len(content),'sha256':hashlib.sha256(content).hexdigest(),'synthetic':synthetic,'status':'uploaded','suffix':suffix}
        try:
            with self.connect() as db:
                db.execute('INSERT INTO datasets VALUES (?,?,?,NULL)',(identifier,owner,json.dumps(metadata)))
        except Exception:
            path.unlink(missing_ok=True)
            raise
        return metadata

    def get(self, owner, identifier):
        with self.connect() as db:
            row = db.execute('SELECT metadata,result FROM datasets WHERE id=? AND owner=?',(identifier,owner)).fetchone()
        if not row:
            raise KeyError(identifier)
        return json.loads(row[0]), json.loads(row[1]) if row[1] else None

    def original(self, meta):
        return (self.root/f'{meta["id"]}{meta["suffix"]}').read_bytes()

    def list(self, owner):
        with self.connect() as db:
            rows = db.execute('SELECT metadata FROM datasets WHERE owner=? ORDER BY rowid DESC',(owner,)).fetchall()
        return [json.loads(row[0]) for row in rows]

    def save(self, owner, identifier, result):
        meta, _ = self.get(owner,identifier)
        meta.update(status='processed', records=len(result['records']), currency=result['options']['currency'], unit=result['options']['unit'], quality_score=result['summary']['quality_score'])
        serialized = json.dumps(result, allow_nan=False)
        usage = sum(path.stat().st_size for path in self.root.iterdir() if path.is_file())
        if len(serialized.encode()) > 64*1024*1024 or usage + len(serialized.encode()) > 512*1024*1024:
            raise DataError('Processed dataset exceeds the local storage budget. Use a smaller file or remove saved datasets.')
        with self.connect() as db:
            db.execute('DELETE FROM model_runs WHERE dataset=? AND owner=?',(identifier,owner))
            db.execute('UPDATE datasets SET metadata=?,result=? WHERE id=? AND owner=?',(json.dumps(meta),serialized,identifier,owner))
        return meta

    def delete(self, owner, identifier):
        meta,_ = self.get(owner,identifier)
        with self.connect() as db:
            db.execute('DELETE FROM model_runs WHERE dataset=? AND owner=?',(identifier,owner))
            db.execute('DELETE FROM datasets WHERE id=? AND owner=?',(identifier,owner))
        (self.root/f'{identifier}{meta["suffix"]}').unlink(missing_ok=True)
        with self.connect() as db:
            db.execute('VACUUM')

