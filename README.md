# Personal Data Masker

A redaction rule can remove a pattern while still leaving unknown personal data untouched. This tool makes the kinds and coverage of matches visible so reviewers can evaluate a limited rule set.

[![Tests](https://github.com/Ykpern/pii-masker/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/pii-masker/actions/workflows/tests.yml)

## Two records, two types of sensitive pattern

The example includes a fictional email address and telephone number in one record and no matching text in another. Exactly one record changes and the audit counts one email and one phone pattern.

| Evidence in report | Observed value |
| --- | --- |
| Records changed by redaction (`changed`) | `1` |
| Detected pattern categories (`engineering_analysis.total_categories`) | `{"email": 1, "phone": 1}` |
| Per-record counts and character coverage (`engineering_analysis.records`) | 2 items; first: `{"id": "a", "categories": {"email": 1, "phone": 1}, "covered_chars": 32, "coverage_percent": 71.11}` |

`records` contains an ID and text. Use fabricated sample data; pattern detection does not prove a document is anonymous.

Input from [`examples/scenario.json`](examples/scenario.json):

```json
{
  "records": [
    {
      "id": "a",
      "text": "Contact demo@example.org and +90 555 123 4567"
    },
    {
      "id": "b",
      "text": "No match"
    }
  ]
}
```

## Coverage is different from extraction

The redaction engine masks configured text patterns. A batch report tracks changed records and totals. The audit runs its own email and telephone pattern inspection, merges covered character positions and emits category counts and coverage percentages, without including the match substrings in that audit.

The audit counts the union of matched character positions; overlapping patterns should not inflate coverage. It reports types and counts rather than match substrings, and pattern matching is not proof that all sensitive data was found.

### Pattern coverage without match disclosure

The audit accumulates match categories and covered character positions independently of the masked text returned by the primary redaction engine.

```mermaid
flowchart TD
    A["Synthetic text records"] --> B["Redact configured patterns"]
    B --> C["Masked-text results"]
    A --> D["Scan email and phone patterns"]
    D --> E{"Matching spans found?"}
    E -->|Yes| F["Count categories and union character positions"]
    E -->|No| G["Zero covered characters"]
    F --> H["Calculate coverage percentage"]
    G --> H
    H --> I{"More records?"}
    I -->|Yes| D
    I -->|No| J["Sum category totals"]
    J --> K["Privacy audit"]
    C --> K
```

### Source paths

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`redaction_engine.py`](redaction_engine.py) | Apply pattern redaction | `mask` |
| [`redaction_batch.py`](redaction_batch.py) | Privacy review report (scenario orchestration) | `base_run`, `run` |
| [`redaction_audit.py`](redaction_audit.py) | Count categories and coverage | `inspect`, `analyze` |

## Boundaries of the checks

Regular expressions cannot identify every kind of PII. Review and additional detection techniques are required before handling real data.

## Reproduce this review

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/pii-masker.git
cd pii-masker
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Verification and regression cases

[`test_redaction_audit.py`](test_redaction_audit.py) checks the sample invariants, including:

```python
self.assertEqual(report['total_categories']['email'], 1)
self.assertEqual(report['records'][1]['covered_chars'], 0)
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_redaction_engine.py
python test_redaction_batch.py
python test_server.py
python test_redaction_audit.py
python test_client.py
python test_batch_runner.py
```

## Change a validation case

Add an email-like string, ordinary prose and a phone-like string; compare masking with the coverage report.

<details>
<summary>Inspect a scenario locally — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
