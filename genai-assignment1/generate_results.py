import argparse
import json
import os
from pathlib import Path

try:
    from groq import Groq
except ImportError as exc:
    raise SystemExit(
        "The Groq client is required. Install it with: python -m pip install groq"
    ) from exc


def load_dotenv(path: Path) -> None:
    if not path.is_file():
        return

    for line_number, raw_line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        name, separator, value = line.partition("=")
        name = name.strip()
        value = value.strip()
        if not separator or not name:
            raise ValueError(f"{path}:{line_number}: expected NAME=value")
        if value[:1] in ("'", '"'):
            if len(value) < 2 or value[-1] != value[0]:
                raise ValueError(f"{path}:{line_number}: unmatched quote")
            value = value[1:-1]
        os.environ.setdefault(name, value)


load_dotenv(Path(__file__).with_name(".env"))

PAIR_FILES = ("pair1.json", "pair2.json", "pair3.json")
MODEL = os.environ.get("GROQ_MODEL", "openai/gpt-oss-20b")
CONFLICT_TYPES = (
    "Contradictory results",
    "Methodological disagreement",
    "Replication failure",
    "Definition / scope mismatch",
    "Effect-size disagreement",
    "Outdated information",
)
CONFLICT_TYPE_DESCRIPTIONS = {
    "Contradictory results": "The studies report opposing findings for the same question.",
    "Methodological disagreement": (
        "Differences in methods, data, or experimental setups lead to different conclusions."
    ),
    "Replication failure": (
        "A later study cannot reproduce a result reported by an earlier study."
    ),
    "Definition / scope mismatch": (
        "The apparent conflict may come from different definitions, populations, or conditions."
    ),
    "Effect-size disagreement": (
        "Both studies find an effect in the same direction but estimate very different magnitudes."
    ),
    "Outdated information": (
        "A claim from an earlier paper is challenged by more recent evidence."
    ),
}
CONFLICT_TYPE_GUIDANCE = "\n".join(
    f"- {name}: {description}"
    for name, description in CONFLICT_TYPE_DESCRIPTIONS.items()
)
RESPONSE_FIELDS = {"conflicting_claim", "conflict_type", "explanation"}

STRATEGIES = {
    "direct": (
        "Compare Paper A and Paper B. Identify the main claim on which they "
        "disagree. Explain it concisely in exactly 2 sentences."
    ),
    "structured": (
        "Compare the papers' study designs, populations, and reported findings. "
        "Then identify their main disagreement, distinguishing differences in "
        "study scope or method from a direct contradiction. Explain concisely in exactly 2 sentences."
    ),
}

SYSTEM_PROMPT = f"""You identify disagreements between research papers.
Return a JSON object with exactly these string fields:
- conflicting_claim
- conflict_type
- explanation

Keep conflicting_claim to one concise sentence and explanation to exactly two
concise sentences. Choose one conflict_type that best describes the main
disagreement:
{CONFLICT_TYPE_GUIDANCE}
Return JSON only, with no Markdown fences or extra keys."""

RESPONSE_FORMAT = {
    "type": "json_schema",
    "json_schema": {
        "name": "paper_conflict_analysis",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "conflicting_claim": {"type": "string"},
                "conflict_type": {"type": "string", "enum": list(CONFLICT_TYPES)},
                "explanation": {"type": "string"},
            },
            "required": ["conflicting_claim", "conflict_type", "explanation"],
            "additionalProperties": False,
        },
    },
}


def load_pair(path: Path) -> tuple[dict, dict]:
    with path.open(encoding="utf-8") as file:
        pair = json.load(file)

    papers = []
    for label in ("paper_a", "paper_b"):
        paper = pair.get(label)
        if not isinstance(paper, dict):
            raise ValueError(f"{path}: missing object {label!r}")
        title = paper.get("title")
        abstract = paper.get("abstract")
        if not isinstance(title, str) or not isinstance(abstract, str):
            raise ValueError(f"{path}: {label} must contain string title and abstract")
        papers.append({"title": title, "abstract": abstract})
    return papers[0], papers[1]


def request_result(client: Groq, strategy: str, instruction: str, paper_a: dict, paper_b: dict) -> dict:
    user_content = (
        f"{instruction}\n\n"
        f"Paper A\nTitle: {paper_a['title']}\nAbstract:\n{paper_a['abstract']}\n\n"
        f"Paper B\nTitle: {paper_b['title']}\nAbstract:\n{paper_b['abstract']}"
    )
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ],
        temperature=0.2,
        reasoning_effort="low",
        max_completion_tokens=1024,
        response_format=RESPONSE_FORMAT,
    )

    content = response.choices[0].message.content
    if not content:
        raise ValueError(f"Empty response for strategy {strategy!r}")
    result = json.loads(content)
    if not isinstance(result, dict) or set(result) != RESPONSE_FIELDS:
        raise ValueError(f"Response for {strategy!r} did not match the required JSON fields")
    if not all(isinstance(result[field], str) for field in RESPONSE_FIELDS):
        raise ValueError(f"Response for {strategy!r} must contain string values")
    if result["conflict_type"] not in CONFLICT_TYPES:
        raise ValueError(
            f"Response for {strategy!r} used an unsupported conflict_type: "
            f"{result['conflict_type']!r}"
        )
    return result


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate two LLM conflict analyses for each research-paper pair."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).with_name("llm_results.json"),
        help="Output JSON path (default: llm_results.json beside this script)",
    )
    args = parser.parse_args()

    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key or api_key == "replace_with_new_key":
        raise SystemExit(
            "Set GROQ_API_KEY to a newly rotated key in .env or in your environment."
        )
    client = Groq(api_key=api_key, max_retries=1, timeout=60)

    results = []
    data_dir = Path(__file__).parent
    for pair_file in PAIR_FILES:
        pair_path = data_dir / pair_file
        paper_a, paper_b = load_pair(pair_path)
        for strategy, instruction in STRATEGIES.items():
            result = request_result(client, strategy, instruction, paper_a, paper_b)
            results.append(
                {
                    "pair": pair_file,
                    "strategy": strategy,
                    "model": MODEL,
                    "result": result,
                }
            )
            print(f"Generated {strategy} result for {pair_file}")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as file:
        json.dump(results, file, ensure_ascii=False, indent=2)
        file.write("\n")
    print(f"Saved {len(results)} results to {args.output}")


if __name__ == "__main__":
    main()
