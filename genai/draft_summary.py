"""Build a Gen-AI prompt from the verified metrics and, optionally, call an LLM.

Usage:
    python genai/draft_summary.py            # prints the prompt (paste into ChatGPT, Copilot or Claude)
    ANTHROPIC_API_KEY=... python genai/draft_summary.py --call   # drafts via the Anthropic API

The model only rewrites numbers it is given; always check its draft against data/processed.
"""
from pathlib import Path
import json
import os
import sys

ROOT = Path(__file__).resolve().parents[1]
metrics = json.loads((ROOT / "data" / "processed" / "metrics.json").read_text())

keep = {k: metrics[k] for k in ("kpis", "themes", "top_issues", "dispute_drivers", "responses",
                                 "channels", "sla_concentration", "data_quality")}
prompt = f"""You are a risk reporting analyst writing for senior leadership.
Using ONLY the numbers in the JSON below, write a one-page executive summary of operational risk
from customer complaints: a KRI table, five key findings, four recommendations and data-quality notes.
Do not invent or estimate any figure. If a number is not in the JSON, leave it out.
Do not name individual firms; refer to "the firm with the most SLA breaches".

JSON:
{json.dumps(keep, indent=1, default=str)}
"""

if "--call" in sys.argv and os.environ.get("ANTHROPIC_API_KEY"):
    import anthropic  # pip install anthropic

    client = anthropic.Anthropic()
    msg = client.messages.create(model="claude-sonnet-5-5", max_tokens=1500,
                                 messages=[{"role": "user", "content": prompt}])
    print(msg.content[0].text)
else:
    print(prompt)
