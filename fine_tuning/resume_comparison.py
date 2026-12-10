"""Resume the expanded evaluation in base/adapter pairs, preserving prior answers."""
import json
import os
from pathlib import Path

import torch
from huggingface_hub import HfApi, hf_hub_download, snapshot_download
from peft import PeftModel
from transformers import AutoModelForImageTextToText, AutoTokenizer, BitsAndBytesConfig, set_seed

REPO = "leonardomalburg/emi-lc-lora-pilot"
REVISION = "c202236235762e1c871ad0ccb60c8ee5ba337b9a"
SOURCE_REVISION = os.environ["SOURCE_REVISION"]
OUTPUT_PATH = "expanded-experiment/comparison_results.json"


def main():
    import sys
    from importlib.metadata import version

    work = Path("paired_evaluation")
    work.mkdir(exist_ok=True)
    for name in ("benchmark.py", "lowpass.py", "fine_tuning/expanded/test_cases.json"):
        source = Path(hf_hub_download(REPO, name, revision=SOURCE_REVISION))
        destination = work / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(source.read_bytes())
    sys.path.insert(0, str(work.resolve()))
    from benchmark import TASK

    cases = json.loads((work / "fine_tuning/expanded/test_cases.json").read_text(encoding="utf-8-sig"))
    prior = hf_hub_download(REPO, OUTPUT_PATH, revision=SOURCE_REVISION)
    answers = json.loads(Path(prior).read_text(encoding="utf-8"))
    keys = {(item["model"], item["case_id"]) for item in answers}
    if len(keys) != len(answers) or any(case not in cases for _, case in keys):
        raise ValueError("The saved responses contain duplicates or unknown cases.")
    for item in answers:
        c = cases[item["case_id"]]
        expected = TASK.format(rs=c["source_resistance_ohm"], load=c["load_resistance_ohm"],
                               inductance=c["inductance_uH"], capacitance=c["capacitance_nF"])
        if item["prompt"] != expected:
            raise ValueError(f"Saved prompt does not match {item['case_id']}.")

    adapter_dir = snapshot_download(REPO, revision=SOURCE_REVISION,
                                    allow_patterns="expanded-experiment/adapter/*", local_dir=work / "repo")
    quantization = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                     bnb_4bit_compute_dtype=torch.bfloat16, bnb_4bit_use_double_quant=True)
    base = AutoModelForImageTextToText.from_pretrained(
        "Qwen/Qwen3.5-9B", revision=REVISION, quantization_config=quantization, device_map="auto")
    model = PeftModel.from_pretrained(base, str(Path(adapter_dir) / "expanded-experiment/adapter"))
    model.eval()
    tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen3.5-9B", revision=REVISION)
    print(json.dumps({"mode": "paired-resume", "source_revision": SOURCE_REVISION,
                      "packages": {p: version(p) for p in ("torch", "transformers", "trl", "peft", "datasets", "accelerate", "bitsandbytes")}}), flush=True)
    api = HfApi()
    local = work / "comparison_results.json"
    unsaved = 0

    def save():
        nonlocal unsaved
        local.write_text(json.dumps(answers, indent=2, ensure_ascii=False), encoding="utf-8")
        api.upload_file(repo_id=REPO, path_or_fileobj=str(local), path_in_repo=OUTPUT_PATH)
        unsaved = 0

    def generate(label, case_id, prompt):
        text = tokenizer.apply_chat_template([{"role": "user", "content": prompt}], tokenize=False,
                                             add_generation_prompt=True, enable_thinking=False)
        inputs = tokenizer(text, return_tensors="pt").to(model.device)
        set_seed(42)
        with torch.inference_mode():
            output = model.generate(**inputs, do_sample=True, temperature=0.2, max_new_tokens=2048,
                                    pad_token_id=tokenizer.eos_token_id)
        tokens = output[0, inputs["input_ids"].shape[1]:]
        eos = model.generation_config.eos_token_id
        eos = eos if isinstance(eos, list) else [eos]
        return {"model": label, "case_id": case_id, "prompt": prompt,
                "answer": tokenizer.decode(tokens, skip_special_tokens=True),
                "complete": bool(len(tokens) and tokens[-1].item() in eos), "generated_tokens": len(tokens)}

    try:
        for case_id, c in cases.items():
            prompt = TASK.format(rs=c["source_resistance_ohm"], load=c["load_resistance_ohm"],
                                 inductance=c["inductance_uH"], capacitance=c["capacitance_nF"])
            for label in ("base", "adapter"):
                if (label, case_id) in keys:
                    continue
                if label == "base":
                    with model.disable_adapter():
                        record = generate(label, case_id, prompt)
                else:
                    record = generate(label, case_id, prompt)
                answers.append(record)
                keys.add((label, case_id))
                unsaved += 1
                print(label, case_id, "complete" if record["complete"] else "incomplete", flush=True)
                if unsaved >= 5:
                    save()
    finally:
        if unsaved:
            save()
    print(f"Saved {len(answers)} responses.", flush=True)


if __name__ == "__main__":
    main()
