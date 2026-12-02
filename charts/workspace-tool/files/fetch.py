"""Verify and unpack the activated RustFS snapshot into this pod's private volume."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tarfile
import tempfile

import boto3

s3 = boto3.client('s3', region_name='us-east-1', endpoint_url='http://rustfs-svc.rustfs.svc.cluster.local:9000')
bucket = 'lab-materials'
activation = f"generations/{int(os.environ['MATERIALS_GENERATION'])}.json"
manifest = json.loads(s3.get_object(Bucket=bucket, Key=activation)['Body'].read())
revision, digest = manifest['revision'], manifest['sha256']
assert re.fullmatch('[a-f0-9]{40}', revision) and re.fullmatch('[a-f0-9]{64}', digest)
repo = Path('/repo')
with tempfile.TemporaryFile() as archive:
    s3.download_fileobj(bucket, f'repos/{revision}.tar.gz', archive)
    archive.seek(0)
    if hashlib.file_digest(archive, 'sha256').hexdigest() != digest:
        raise ValueError('Materials archive checksum mismatch')
    archive.seek(0)
    # Retry safely after an interrupted init. Never follow archive links.
    for child in repo.iterdir():
        shutil.rmtree(child) if child.is_dir() else child.unlink()
    with tarfile.open(fileobj=archive, mode='r:gz') as tar:
        for entry in tar:
            if not (entry.isfile() or entry.isdir()):
                raise ValueError('Unsupported archive entry')
            parts = Path(entry.name).parts
            if not parts or parts[0] != 'ai-inference-basics-' + revision or '..' in parts:
                raise ValueError('Unexpected materials path')
            if len(parts) > 1:
                entry.name = '/'.join(parts[1:])
                tar.extract(entry, path=repo, filter='data')
(repo / '.lab-revision').write_text(revision + '\n')
print('Read-only lab materials ready:', revision)
