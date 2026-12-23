# Disk: finding a document on a large personal Disk

Procedure for locating a specific document (contract, statement, certificate) by topic when the owner does not know the path.

1. Resolve the account: `oauth_setup.py --accounts list`; pass `--account <alias>` to every command.
2. List the root non-recursively: `disk.py list --account <alias> --path "disk:/" --jsonl`. Pick candidate folders by theme — document scans, personal-name folders, mail-attachment folders, downloads, receipts/temp folders.
3. Do NOT recursive-list the whole disk in one CLI call: the walker makes one API request per folder, so a multi-thousand-item disk exceeds practical command timeouts, and the JSONL output is buffered — a timed-out run returns nothing at all. Walk candidate folders in separate steps instead.
4. Walk candidates from the Python API and filter in the same pass; persist every visited item to a workspace JSONL so later batches do not re-fetch the same folders:

```python
import sys, re
sys.path.insert(0, "<skill-root>")            # the directory containing disk/, common/
from disk.lib.workflows import YandexDisk

disk = YandexDisk(account="<alias>")
KEY = re.compile(r"bmw|бмв|договор|купли|продаж|птс", re.IGNORECASE)  # synonyms, abbreviations, transliteration
hits, seen = [], []
for folder in ["disk:/Candidate 1", "disk:/Candidate 2"]:
    items = disk.list_tree(folder, recursive=True, limit=200)
    seen += items
    hits += [i for i in items if KEY.search(i.get("name") or "")]
# save `seen` to a JSONL; print `hits`
```

5. Download each candidate with `disk.py download "disk:/<path>" --account <alias> --output <dir>`. Files with the same basename in different folders collide (`FileExistsError`; overwrite is off by default) — give each source folder its own output subdirectory.
6. Verify the document by content, not by filename: filenames repeat across years and folders, and a purchase contract and a later sale contract can share one name. For DOCX use only the stdlib:

```python
import zipfile, re
xml = zipfile.ZipFile(path).read("word/document.xml").decode("utf-8")
lines = ["".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p)).strip()
         for p in xml.split("</w:p>")]
lines = [l for l in lines if l]
```

Check parties, identifiers, amounts, and which fields are blank: an empty date line or empty signature lines mean a prepared but not signed draft — say so in the report.

7. Report the canonical `disk:/` path, parties, key identifiers, price/sum, unfilled fields, and the near-miss candidates ruled out; deliver the verified file itself (MEDIA:) only after the content check.
