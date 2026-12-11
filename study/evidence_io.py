"""Read the unchanged execution bytes, raw locally or losslessly archived for release."""
import gzip,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def execution_bytes():
 p=ROOT/'results';raw=p/'runs-attempt2.jsonl';body=raw.read_bytes() if raw.exists() else gzip.decompress((p/'runs-attempt2.jsonl.gz').read_bytes());manifest=json.loads((p/'run-manifest-attempt2.json').read_text());assert hashlib.sha256(body).hexdigest()==manifest['sha256'];return body
