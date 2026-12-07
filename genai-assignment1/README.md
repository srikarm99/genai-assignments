# LLM Conflict Identification

This project compares three pairs of research papers using two prompting
strategies (direct and structured), then evaluates the responses against gold
labels.

## Run

1. Install dependencies: `python -m pip install -r requirements.txt`
2. Set `GROQ_API_KEY` in `.env` to a newly rotated Groq key. Do not commit or
   share the key; `.env` is ignored by Git.
3. Run `python generate_results.py`.

The script reads `pair1.json` through `pair3.json` and writes the six responses
to `llm_results.json`. The default model is `openai/gpt-oss-20b`; set
`GROQ_MODEL` to override it. See `evaluation_report.md` for the comparison with
the gold labels in `gold labels/`.
