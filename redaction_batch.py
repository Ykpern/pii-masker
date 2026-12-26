"""Process multiple local text records, count redaction categories and produce a redacted report without copying raw sensitive matches."""
from collections import Counter
from redaction_engine import mask

def base_run(data):
    rows = []
    counts = Counter()
    for record in data['records']:
        redacted = mask(record['text'])
        found = {key: redacted.count('[' + key + ']') for key in ('EMAIL', 'PHONE')}
        counts.update(found)
        rows.append({'id': record['id'], 'redacted': redacted, 'counts': found})
    return {'records': rows, 'totals': dict(counts), 'changed': sum((any(r['counts'].values()) for r in rows))}


from redaction_audit import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
