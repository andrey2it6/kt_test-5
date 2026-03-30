import base64
import html
import json
from pathlib import Path

RESULTS_DIR = Path('allure-results')
OUTPUT_FILE = Path('allure-report.html')


def load_results():
    results = []
    for path in sorted(RESULTS_DIR.glob('*-result.json')):
        with path.open('r', encoding='utf-8') as f:
            data = json.load(f)
        results.append(data)
    return results


def attachment_content(source_name: str) -> str:
    path = RESULTS_DIR / source_name
    if not path.exists():
        return ''
    try:
        content = path.read_text(encoding='utf-8')
    except UnicodeDecodeError:
        content = base64.b64encode(path.read_bytes()).decode('ascii')
    return content


def render():
    results = load_results()
    passed = sum(1 for r in results if r.get('status') == 'passed')
    failed = sum(1 for r in results if r.get('status') == 'failed')
    broken = sum(1 for r in results if r.get('status') == 'broken')
    skipped = sum(1 for r in results if r.get('status') == 'skipped')

    cards = []
    for result in results:
        name = html.escape(result.get('name', 'Unnamed test'))
        status = html.escape(result.get('status', 'unknown'))
        full_name = html.escape(result.get('fullName', ''))
        labels = ', '.join(label.get('value', '') for label in result.get('labels', []) if label.get('name') in {'epic', 'feature', 'story', 'severity'})
        steps_html = ''
        for step in result.get('steps', []):
            steps_html += f"<li><strong>{html.escape(step.get('name', 'step'))}</strong> — {html.escape(step.get('status', 'unknown'))}</li>"
        attach_html = ''
        for attachment in result.get('attachments', []):
            content = html.escape(attachment_content(attachment.get('source', ''))[:4000])
            attach_html += f"<details><summary>{html.escape(attachment.get('name', 'attachment'))}</summary><pre>{content}</pre></details>"
        cards.append(f"""
        <section class='card {status}'>
          <h2>{name}</h2>
          <p><b>Status:</b> {status}</p>
          <p><b>Full name:</b> {full_name}</p>
          <p><b>Labels:</b> {html.escape(labels)}</p>
          <h3>Steps</h3>
          <ul>{steps_html or '<li>No steps captured</li>'}</ul>
          <h3>Attachments</h3>
          {attach_html or '<p>No attachments</p>'}
        </section>
        """)

    html_doc = f"""
<!doctype html>
<html lang='en'>
<head>
  <meta charset='utf-8'>
  <title>Allure Single File Report</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 24px; background: #f7f7fb; color: #222; }}
    .stats {{ display:flex; gap:16px; flex-wrap:wrap; margin-bottom:24px; }}
    .stat, .card {{ background:white; border-radius:12px; padding:16px; box-shadow:0 1px 6px rgba(0,0,0,0.08); }}
    .card {{ margin-bottom:18px; }}
    .passed {{ border-left: 6px solid #18a058; }}
    .failed, .broken {{ border-left: 6px solid #d03050; }}
    .skipped {{ border-left: 6px solid #f0a020; }}
    pre {{ white-space: pre-wrap; word-break: break-word; background:#f4f4f8; padding:12px; border-radius:8px; }}
  </style>
</head>
<body>
  <h1>Allure results — single file view</h1>
  <div class='stats'>
    <div class='stat'><b>Total:</b> {len(results)}</div>
    <div class='stat'><b>Passed:</b> {passed}</div>
    <div class='stat'><b>Failed:</b> {failed}</div>
    <div class='stat'><b>Broken:</b> {broken}</div>
    <div class='stat'><b>Skipped:</b> {skipped}</div>
  </div>
  {''.join(cards) or '<p>No test results found in allure-results.</p>'}
</body>
</html>
"""
    OUTPUT_FILE.write_text(html_doc, encoding='utf-8')


if __name__ == '__main__':
    render()
