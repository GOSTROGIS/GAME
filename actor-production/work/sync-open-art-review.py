"""Keep the open art review list aligned with the verified published model catalog."""
import csv
import json
import sys
from pathlib import Path

pages = Path(sys.argv[1])
outputs = Path(__file__).resolve().parents[1] / 'outputs'
review = outputs / 'remaining-creature-art-review.csv'
catalog = json.loads((pages / 'site/model-catalog/catalog.json').read_text())
remaining = {key for key, entry in catalog['actors'].items() if key.startswith('bestiary/') and not entry['webgl']}
with review.open(encoding='utf-8-sig', newline='') as stream:
    reader = csv.DictReader(stream)
    fields = reader.fieldnames
    rows = [row for row in reader if row['Actor key'] in remaining]
assert len(rows) == len(remaining) and {row['Actor key'] for row in rows} == remaining
temp = review.with_suffix('.tmp')
with temp.open('w', encoding='utf-8', newline='') as stream:
    writer = csv.DictWriter(stream, fields)
    writer.writeheader()
    writer.writerows(rows)
temp.replace(review)
print(len(rows), 'outstanding creature reviews at', catalog['revision'])
