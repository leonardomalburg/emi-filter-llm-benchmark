"""Run a small, paired local-GPU comparison; save every completed condition."""
import json
import os
import sys
from contextlib import nullcontext
from pathlib import Path
from importlib.metadata import version

import torch
from huggingface_hub import HfApi, hf_hub_download, snapshot_download
from peft import PeftModel
from transformers import AutoModelForImageTextToText, AutoTokenizer, BitsAndBytesConfig, set_seed

REPO = "leonardomalburg/emi-lc-lora-pilot"
REVISION = "c202236235762e1c871ad0ccb60c8ee5ba337b9a"
SOURCE_REVISION = os.environ["SOURCE_REVISION"]
OUTPUT_PATH = "rag-experiment/results.json"
CASES = ("test_001", "test_002", "test_003", "test_004")
CONDITIONS = (("raw", "raw", False), ("old_rag", "rag", False),
              ("new_rag", "rag", True), ("solver", "analytical-units", False),
              ("old_rag_solver", "rag-analytical", False),
              ("new_rag_solver", "rag-analytical", True))


def main():
    work = Path("rag_evaluation")
    names = ["benchmark.py", "lowpass.py", "test_cases.json",
             "knowledge_improved/loaded_lc_reference.md"]
    names += ["knowledge/" + name for name in (
        "conducted_noise_modes.md", "cutoff_frequency_second_order.md",
        "emi_filter_topology_selection.md", "frequency_and_unit_conversion.md",
        "loaded_lc_lowpass.md", "loaded_rc_lowpass.md", "quality_factor_and_damping.md",
        "second_order_response.md", "termination_and_insertion_loss.md")]
    for name in names:
        source = hf_hub_download(REPO, "rag-experiment/input/" + name, revision=SOURCE_REVISION)
        dest = work / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(Path(source).read_bytes())
    sys.path.insert(0, str(work.resolve()))
    import benchmark
    cases = json.loads((work / "test_cases.json").read_text(encoding="utf-8-sig"))
    adapter_dir = snapshot_download(REPO, revision=SOURCE_REVISION,
                                    allow_patterns="expanded-experiment/adapter/*", local_dir=work / "repo")
    quant = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                               bnb_4bit_compute_dtype=torch.bfloat16, bnb_4bit_use_double_quant=True)
    base = AutoModelForImageTextToText.from_pretrained("Qwen/Qwen3.5-9B", revision=REVISION,
                                                       quantization_config=quant, device_map="auto")
    model = PeftModel.from_pretrained(base, str(Path(adapter_dir) / "expanded-experiment/adapter"))
    model.eval()
    tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen3.5-9B", revision=REVISION)
    result = {"metadata": {"base_model": "Qwen/Qwen3.5-9B", "base_revision": REVISION,
              "source_revision": SOURCE_REVISION, "adapter": "expanded-experiment/adapter",
              "cases": CASES, "temperature": 0.2, "seed": 42, "max_new_tokens": 768,
              "quantization": "4-bit NF4", "packages": {p: version(p) for p in
              ("torch", "transformers", "peft", "accelerate", "bitsandbytes")}}, "responses": []}
    api = HfApi()
    local = work / "results.json"
    original_retrieve = benchmark.retrieve_knowledge
    benchmark.get_token = lambda: "local"

    def complete(messages, token, trace, max_tokens=2048):
        entry = {"messages": messages}
        trace.append(entry)
        prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True,
                                               enable_thinking=False)
        inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
        set_seed(42)
        with torch.inference_mode():
            output = model.generate(**inputs, do_sample=True, temperature=0.2, max_new_tokens=768,
                                    pad_token_id=tokenizer.eos_token_id)
        tokens = output[0, inputs["input_ids"].shape[1]:]
        eos = model.generation_config.eos_token_id
        eos = eos if isinstance(eos, list) else [eos]
        entry.update(text=tokenizer.decode(tokens, skip_special_tokens=True), generated_tokens=len(tokens),
                     complete=bool(len(tokens) and tokens[-1].item() in eos))
        if not entry["complete"] or not entry["text"].strip():
            raise ValueError("Response incomplete or empty; retained in trace.")
        return entry["text"]

    benchmark.complete = complete
    for case_id in CASES:
        for label, mode, new in CONDITIONS:
            for model_name in ("base", "adapter"):
                benchmark.retrieve_knowledge = (lambda query, limit=3: original_retrieve(
                    query, limit, benchmark.ROOT / "knowledge_improved")) if new else original_retrieve
                record = {"case_id": case_id, "case_inputs": cases[case_id], "condition": label,
                          "model": model_name, "requests": []}
                try:
                    with model.disable_adapter() if model_name == "base" else nullcontext():
                        record["answer"] = benchmark.execute(mode, 0, record, case=cases[case_id])
                    record["status"] = "ok"
                except (ValueError, KeyError, TypeError, ArithmeticError, IndexError) as error:
                    record.update(status="error", error=str(error))
                result["responses"].append(record)
                local.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
                api.upload_file(repo_id=REPO, path_or_fileobj=str(local), path_in_repo=OUTPUT_PATH)
                print(case_id, label, model_name, record["status"], flush=True)
    print("Comparison complete", flush=True)


if __name__ == "__main__":
    main()
