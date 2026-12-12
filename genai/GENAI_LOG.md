# How Gen-AI was used in this project

Gen-AI was used as an assistant, never as a source of numbers. Every figure in the report comes from the SQL queries in `sql/analysis.sql` and is cross-checked by `src/validate.py`.

| Step | What the Gen-AI assistant (Claude) did | How it was checked |
|---|---|---|
| Risk taxonomy | Proposed a mapping of the 38 CFPB issue types into 9 operational risk themes, with a one-line rationale for each (`genai/issue_taxonomy.csv`) | Every issue is mapped exactly once (a data-quality check fails the build otherwise); mapping reviewed line by line and can be edited in the CSV |
| SQL and DAX | Drafted the SQL queries and the DAX measures | Each headline measure recomputed independently in pandas; all must match (`docs/VALIDATION.md`) |
| Data-quality investigation | Flagged the dispute-rate jump to 93-100% in Feb-Mar 2017 as a likely coverage problem | Confirmed: dispute-flag coverage falls from 99% to 11-18%; a 90% coverage rule was added |
| Executive summary | Drafted `docs/EXECUTIVE_SUMMARY.md` from `data/processed/metrics.json` | Every number traced back to a query output |
| Chart titles | Suggested finding-style titles | Each title's numbers checked against the data; three were corrected to be more precise |

## Re-running the summary with your own Gen-AI tool

`genai/draft_summary.py` builds a prompt from the verified metrics. Run it, paste the prompt into ChatGPT, Microsoft Copilot or Claude, and compare the draft with the numbers in `data/processed`. If `ANTHROPIC_API_KEY` is set and the `anthropic` package is installed, it calls the API directly.

```bash
python genai/draft_summary.py > genai/prompt.txt
```

## Review checklist (tick before presenting)

- [ ] I have read every row of `genai/issue_taxonomy.csv` and agree with each theme
- [ ] Every number in the executive summary matches `data/processed`
- [ ] Power BI cards match `docs/VALIDATION.md`
