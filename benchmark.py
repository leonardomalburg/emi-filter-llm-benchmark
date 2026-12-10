"""Run the low-pass benchmark or check the Hugging Face connection."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import json
import math
import os
import re
from pathlib import Path
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from lowpass import ARGUMENTS, analyze_lowpass

MODEL = "Qwen/Qwen3.5-9B"
PROVIDER = "deepinfra"
ROUTER = "https://router.huggingface.co/v1"
ROOT = Path(__file__).resolve().parent

TASK = """Analyze the frequency response of an ideal second-order LC low-pass filter.

The source has an open-circuit AC voltage of 1 V and a {rs} ohm source resistance. The total series inductance is {inductance} uH. At the output, a {capacitance} nF capacitor is connected between the two lines, in parallel with a {load} ohm load. Assume an ideal return conductor.

Report the low-frequency voltage transfer relative to the open-circuit source voltage, the loaded natural frequency, the quality factor Q, whether there is a peak above the low-frequency level, and the cutoff frequency. Define the cutoff as the downward crossing where the voltage transfer falls to 1/sqrt(2) of its low-frequency value.

Start with a table of the five requested results, with units. Then give the transfer function and the equations used to obtain the results. State any assumptions or uncertainty in one short sentence. Skip intermediate algebra and keep the explanation under 250 words, excluding equations."""


# Reference for the topology stated in the task, supplied only in the
# context and analytical-units-context conditions.
TOPOLOGY_REFERENCE = """For a source resistance Rs and series inductance L feeding a
parallel load RL and capacitance C, with output across RL and C:
H(s) = RL / [(Rs + RL) + s(L + Rs RL C) + s^2 L RL C].
Let A = Rs + RL, B = L + Rs RL C, and D = L RL C.
The low-frequency gain is RL/A. The loaded natural angular frequency is
omega_n = sqrt(A/D), and f_n = omega_n/(2 pi).
Q = sqrt(A D)/B. A peak above the low-frequency gain occurs if Q > 1/sqrt(2).
For the downward crossing at gain / sqrt(2), let a = 1 - 1/(2 Q^2).
The cutoff frequency is f_c = f_n sqrt(a + sqrt(a^2 + 1))."""


# Exact case matters: mH and MH are different units.
FIELD_UNITS = {
    "source_resistance_ohm": ("source_resistance", {"ohm": 1, "kohm": 1e3, "mohm": 1e-3}),
    "load_resistance_ohm": ("load_resistance", {"ohm": 1, "kohm": 1e3, "mohm": 1e-3}),
    "inductance_H": ("inductance", {"H": 1, "mH": 1e-3, "uH": 1e-6, "nH": 1e-9}),
    "capacitance_F": ("capacitance", {"F": 1, "mF": 1e-3, "uF": 1e-6, "nF": 1e-9, "pF": 1e-12}),
}


def convert_quantities(arguments):
    """Convert the model's value/unit pairs to the solver's SI arguments."""
    expected_fields = {quantity for quantity, _ in FIELD_UNITS.values()}
    if not isinstance(arguments, dict) or set(arguments) != expected_fields:
        raise ValueError("Expected source resistance, load resistance, inductance and capacitance.")
    converted = {}
    for si_field, (quantity, factors) in FIELD_UNITS.items():
        pair = arguments[quantity]
        if not isinstance(pair, dict) or set(pair) != {"value", "unit"}:
            raise ValueError(f"{quantity} must contain a value and unit.")
        value, unit = pair["value"], pair["unit"]
        if type(value) not in (float, int) or not math.isfinite(value) or value <= 0:
            raise ValueError(f"{quantity} must have a finite positive numeric value.")
        if not isinstance(unit, str):
            raise ValueError(f"{quantity} must have a unit string.")
        unit = unit.strip().replace("µ", "u").replace("μ", "u").replace("Ω", "ohm")
        if unit not in factors:
            raise ValueError(f"Unsupported unit for {quantity}: {pair['unit']!r}")
        converted[si_field] = value * factors[unit]
    return converted



def retrieve_knowledge(query, limit=3, directory=None):
    """Rank Markdown documents by word overlap using TF-IDF cosine similarity."""
    directory = directory or ROOT / "knowledge"
    paths = sorted(directory.glob("*.md"))
    if not paths:
        raise ValueError(f"No Markdown files found in {directory}.")
    stopwords = set("a an and are as at be by for from in is it of on or the to with you your".split())

    def terms(text):
        return [word for word in re.findall(r"[a-z0-9]+", text.lower())
                if len(word) > 1 and word not in stopwords]

    documents = [(path, path.read_text(encoding="utf-8-sig")) for path in paths]
    counts = [Counter(terms(content)) for _, content in documents]
    query_counts = Counter(terms(query))
    frequencies = Counter(word for counts_for_doc in counts for word in counts_for_doc)
    weights = {word: math.log((1 + len(documents)) / (1 + count)) + 1
               for word, count in frequencies.items()}
    query_vector = {word: (1 + math.log(count)) * weights[word]
                    for word, count in query_counts.items() if word in weights}
    query_norm = math.sqrt(sum(value * value for value in query_vector.values()))
    matches = []
    for (path, content), document_counts in zip(documents, counts):
        vector = {word: (1 + math.log(count)) * weights[word]
                  for word, count in document_counts.items()}
        norm = math.sqrt(sum(value * value for value in vector.values()))
        dot = sum(value * vector.get(word, 0) for word, value in query_vector.items())
        score = dot / (query_norm * norm) if query_norm and norm else 0
        if score > 0:
            matches.append({"file": str(path.relative_to(ROOT)), "score": score, "content": content})
    matches.sort(key=lambda item: (-item["score"], item["file"]))
    if not matches:
        raise ValueError("No knowledge documents matched the task.")
    return matches[:limit]

def get_token():
    if os.environ.get("HF_TOKEN", "").strip():
        return os.environ["HF_TOKEN"].strip()
    hf_home = Path(os.environ.get("HF_HOME") or
                   Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") /
                   "huggingface").expanduser()
    path = Path(os.environ.get("HF_TOKEN_PATH") or hf_home / "token").expanduser()
    if path.is_file() and (token := path.read_text(encoding="utf-8").strip()):
        return token
    raise ValueError("No Hugging Face token found. Set HF_TOKEN or reuse an existing hf auth login.")


def get_json(request, token=""):
    try:
        with urlopen(request, timeout=120) as response:
            return json.load(response)
    except HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        if token:
            detail = detail.replace(token, "[redacted]")
        raise ValueError(f"HTTP {error.code}: {detail}") from None


def complete(messages, token, trace, max_tokens=2048):
    payload = {
        "model": f"{MODEL}:{PROVIDER}",
        "messages": messages,
        "reasoning_effort": "none",
        "chat_template_kwargs": {"enable_thinking": False},
        "temperature": 0.2,
        "max_tokens": max_tokens,
    }
    entry = {"request": payload}
    trace.append(entry)
    request = Request(
        f"{ROUTER}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    entry["response"] = get_json(request, token)
    return completed_text(entry["response"])


def completed_text(response):
    choice = response["choices"][0]
    content = choice["message"].get("content")
    if choice.get("finish_reason") != "stop" or not isinstance(content, str) or not content.strip():
        raise ValueError(f"No complete final text. Finish reason: {choice.get('finish_reason')}")
    return content


def parse_extraction(response_text):
    """Read one JSON object from plain text or a leading Markdown fence."""
    response_text = response_text.strip()
    first_line, _, rest = response_text.partition("\n")
    if first_line.rstrip().lower() in ("```json", "```"):
        lines = rest.splitlines()
        for index, line in enumerate(lines):
            if line.strip() == "```":
                response_text = "\n".join(lines[:index])
                break
        else:
            raise ValueError("The extraction response contains an unclosed JSON fence.")
    try:
        return json.loads(response_text)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Invalid JSON in the extraction response at line {error.lineno}, "
            f"column {error.colno}. See the saved response."
        ) from None


def execute(mode, rs, record, replay_extraction=None, retrieval_count=3, case=None):
    if mode == "check":
        providers = get_json(f"{ROUTER}/models/{MODEL}")["data"]["providers"]
        provider = next((p for p in providers if p["provider"] == PROVIDER), None)
        if not provider or provider.get("status") != "live":
            raise ValueError(f"{MODEL}:{PROVIDER} is not listed as live.")
        record["provider_listing"] = provider
        print(f"Catalog: {MODEL}:{PROVIDER} is live.")
    token = get_token()
    trace = record["requests"]
    if mode == "check":
        return complete([{"role": "user", "content": "Reply with OK."}], token, trace, 512)

    case = case or {"source_resistance_ohm": rs, "load_resistance_ohm": 50,
                    "inductance_uH": 100, "capacitance_nF": 100}
    task = TASK.format(rs=case["source_resistance_ohm"], load=case["load_resistance_ohm"],
                       inductance=case["inductance_uH"], capacitance=case["capacitance_nF"])
    followup = task
    if mode == "analytical":
        fields = ", ".join(ARGUMENTS)
        request = (
            f"{task}\n\nReturn only one JSON object with a name field equal to "
            f"analyze_lowpass and an arguments object containing {fields}. "
            "Use numbers in SI units. Do not solve the task yet."
        )
        instruction = json.loads(complete([{"role": "user", "content": request}], token, trace))
        if not isinstance(instruction, dict) or instruction.get("name") != "analyze_lowpass":
            raise ValueError("Unexpected analytical function name.")
        arguments = instruction.get("arguments")
    elif mode in ("analytical-units", "analytical-units-context", "rag-analytical"):
        schema = {
            quantity: {"value": "<number>", "unit": "<unit as stated>"}
            for quantity, _ in FIELD_UNITS.values()
        }
        request = (
            f"{task}\n\nExtract the four circuit quantities. Copy each numerical "
            "value and its unit from the task exactly. Do not convert units or solve "
            "the circuit. Return only a JSON object without Markdown or explanation. Use these field names and "
            "replace the placeholders with JSON numbers and unit strings:\n"
            + json.dumps(schema)
        )
        if replay_extraction is None:
            response = complete([{"role": "user", "content": request}], token, trace)
        else:
            saved = json.loads(replay_extraction.read_text(encoding="utf-8-sig"))
            if (saved.get("mode"), saved.get("source_ohm"), saved.get("model"), saved.get("provider")) != (
                "analytical-units", rs, MODEL, PROVIDER
            ):
                raise ValueError("The saved extraction must match the mode, source resistance, model and provider.")
            entry = saved["requests"][0]
            trace.append({**entry, "replayed_from": str(replay_extraction)})
            response = completed_text(entry["response"])
        extracted = parse_extraction(response)
        record["extracted_quantities"] = extracted
        print("Extracted quantities:")
        print(json.dumps(extracted, indent=2, ensure_ascii=True))
        arguments = convert_quantities(extracted)
    elif mode == "reference-inputs":
        arguments = {
            "source_resistance_ohm": case["source_resistance_ohm"],
            "load_resistance_ohm": case["load_resistance_ohm"],
            "inductance_H": case["inductance_uH"] * 1e-6,
            "capacitance_F": case["capacitance_nF"] * 1e-9,
        }

    if mode in ("analytical", "analytical-units", "analytical-units-context", "rag-analytical", "reference-inputs"):
        result = analyze_lowpass(arguments)
        record.update(tool_arguments=arguments, tool_result=result)
        print("Analytical function arguments:")
        print(json.dumps(arguments, indent=2))
        print("Analytical function result:")
        print(json.dumps(result, indent=2))
        followup += (
            "\n\nThe analytical function returned the following JSON. Use it for the "
            "numerical results. State which equations you are confident apply.\n"
            + json.dumps(result)
        )
    if mode in ("context", "analytical-units-context"):
        record["topology_reference"] = TOPOLOGY_REFERENCE
        followup += "\n\nUse this reference for the equations and explanation:\n" + TOPOLOGY_REFERENCE
    if mode in ("rag", "rag-analytical"):
        documents = retrieve_knowledge(task, limit=retrieval_count)
        record["retrieval"] = {"method": "tf-idf cosine, whole document", "query": task,
                               "requested_count": retrieval_count, "documents": documents}
        print("Retrieved documents:")
        for document in documents:
            print(f"  {document['file']} (score {document['score']:.3f})")
        context = "\n\n".join(
            f"Document: {document['file']}\n{document['content']}" for document in documents
        )
        followup += "\n\nUse the following retrieved references when relevant:\n" + context
    return complete([{"role": "user", "content": followup}], token, trace)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("check", "raw", "context", "rag", "rag-analytical", "analytical", "analytical-units", "analytical-units-context", "reference-inputs"))
    parser.add_argument("--source-ohm", type=int, choices=(10, 50), default=None)
    parser.add_argument("--case", help="Case identifier from evaluation_cases.json.")
    parser.add_argument("--case-file", type=Path, default=ROOT / "evaluation_cases.json",
                        help="JSON file containing cases (default: evaluation_cases.json).")
    parser.add_argument(
        "--replay-extraction", type=Path,
        help="Reuse an analytical-units extraction from a saved run and request only the final summary.",
    )
    parser.add_argument("--retrieval-count", type=int, default=3,
                        help="Maximum number of knowledge documents to retrieve (default: 3).")
    args = parser.parse_args()
    if args.case and args.source_ohm is not None:
        parser.error("Choose either --case or --source-ohm.")
    if args.case and (args.mode == "check" or args.replay_extraction):
        parser.error("--case cannot be combined with check or --replay-extraction.")
    case = None
    if args.case:
        try:
            cases = json.loads(args.case_file.read_text(encoding="utf-8-sig"))
            case = cases[args.case]
        except (OSError, ValueError, KeyError) as error:
            parser.error(f"Cannot load case {args.case!r}: {error}")
    source_ohm = args.source_ohm if args.source_ohm is not None else 10
    if args.retrieval_count < 1:
        parser.error("--retrieval-count must be positive.")
    if args.replay_extraction is not None and args.mode not in ("analytical-units", "analytical-units-context", "rag-analytical"):
        parser.error("--replay-extraction requires an analytical-units, analytical-units-context or rag-analytical mode.")
    started = datetime.now(timezone.utc)
    record = {
        "started_utc": started.isoformat(),
        "mode": args.mode,
        "source_ohm": (case["source_resistance_ohm"] if case else source_ohm) if args.mode != "check" else None,
        "case_id": args.case,
        "case_inputs": case,
        "model": MODEL,
        "provider": PROVIDER,
        "requests": [],
    }
    try:
        record["answer"] = execute(args.mode, source_ohm, record, args.replay_extraction, args.retrieval_count, case)
    except (ValueError, KeyError, IndexError, TypeError, ArithmeticError, OSError) as error:
        record["status"] = "error"
        record["error"] = str(error)
        print(record["error"], file=sys.stderr)
        if args.mode != "check":
            print("Final summary unavailable.", file=sys.stderr)
    else:
        record["status"] = "completed"
        if args.mode != "check":
            print("\nModel summary:")
        print(record["answer"])
    if case:
        reference_arguments = {
            "source_resistance_ohm": case["source_resistance_ohm"],
            "load_resistance_ohm": case["load_resistance_ohm"],
            "inductance_H": case["inductance_uH"] * 1e-6,
            "capacitance_F": case["capacitance_nF"] * 1e-9,
        }
        record["reference_result"] = analyze_lowpass(reference_arguments)
        print("\nReference for evaluation:")
        print(json.dumps(record["reference_result"], indent=2))
    out = ROOT / "runs"
    out.mkdir(exist_ok=True)
    stamp = started.strftime("%Y%m%dT%H%M%S_%fZ")
    path = out / f"{stamp}_{args.mode}.json"
    path.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved: {path}")
    return int(record["status"] == "error")


if __name__ == "__main__":
    sys.exit(main())
