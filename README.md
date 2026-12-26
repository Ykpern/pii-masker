# Personal Data Masker

[![Tests](https://github.com/Ykpern/pii-masker/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/pii-masker/actions/workflows/tests.yml)

A redaction rule can remove a pattern while still leaving unknown personal data untouched. This tool makes the kinds and coverage of matches visible so reviewers can evaluate a limited rule set.

## How it works

The redaction engine masks configured text patterns. A batch report tracks changed records and totals. The audit runs its own email and telephone pattern inspection, merges covered character positions and emits category counts and coverage percentages, without including the match substrings in that audit.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/pii-masker.git
cd pii-masker
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`records` contains an ID and text. Use fabricated sample data; pattern detection does not prove a document is anonymous.

| Field | Shape in the fixture |
| --- | --- |
| `records` | array (2 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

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

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `changed` | Records changed by redaction | `1` |
| `engineering_analysis.total_categories` | Detected pattern categories | `{"email": 1, "phone": 1}` |
| `engineering_analysis.records` | Per-record counts and character coverage | 2 items; first: `{"id": "a", "categories": {"email": 1, "phone": 1}, "covered_chars": 32, "coverage_percent": 71.11}` |

The `engineering_analysis` section comes from `redaction_audit.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Add an email-like string, ordinary prose and a phone-like string; compare masking with the coverage report.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`redaction_engine.py`](redaction_engine.py) | Apply pattern redaction. |
| [`redaction_batch.py`](redaction_batch.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`redaction_audit.py`](redaction_audit.py) | Count categories and coverage. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `redaction_audit.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_redaction_audit.py`](test_redaction_audit.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['total_categories']['email'], 1)
self.assertEqual(report['records'][1]['covered_chars'], 0)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_redaction_engine.py
python test_redaction_batch.py
python test_server.py
python test_redaction_audit.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

Regular expressions cannot identify every kind of PII. Review and additional detection techniques are required before handling real data.
