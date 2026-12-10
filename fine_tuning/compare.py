"""Run the same six questions on a base model and a saved LoRA adapter."""
import json
import os
import sys
from pathlib import Path

import torch
from peft import PeftModel
from transformers import AutoModelForImageTextToText, AutoTokenizer, BitsAndBytesConfig, set_seed

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from benchmark import TASK

MODEL = "Qwen/Qwen3.5-9B"
REVISION = "c202236235762e1c871ad0ccb60c8ee5ba337b9a"


def main():
    case_file = ROOT / "fine_tuning" / "expanded" / "test_cases.json" if os.environ.get("EXPANDED_DATA") == "1" else ROOT / "test_cases.json"
    cases = json.loads(case_file.read_text(encoding="utf-8-sig"))
    quantization = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.bfloat16,
        bnb_4bit_use_double_quant=True,
    )
    model = AutoModelForImageTextToText.from_pretrained(
        MODEL, revision=REVISION, quantization_config=quantization, device_map="auto"
    )
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION)
    answers = []

    def evaluate(label, current_model):
        current_model.eval()
        for case_id, case in cases.items():
            prompt = TASK.format(
                rs=case["source_resistance_ohm"], load=case["load_resistance_ohm"],
                inductance=case["inductance_uH"], capacitance=case["capacitance_nF"]
            )
            text = tokenizer.apply_chat_template(
                [{"role": "user", "content": prompt}], tokenize=False,
                add_generation_prompt=True, enable_thinking=False
            )
            inputs = tokenizer(text, return_tensors="pt").to(current_model.device)
            set_seed(42)
            with torch.inference_mode():
                generated = current_model.generate(
                    **inputs, do_sample=True, temperature=0.2, max_new_tokens=2048,
                    pad_token_id=tokenizer.eos_token_id
                )
            new_tokens = generated[0, inputs["input_ids"].shape[1]:]
            answer = tokenizer.decode(new_tokens, skip_special_tokens=True)
            eos_ids = current_model.generation_config.eos_token_id
            eos_ids = eos_ids if isinstance(eos_ids, list) else [eos_ids]
            complete = bool(len(new_tokens) and new_tokens[-1].item() in eos_ids)
            answers.append({"model": label, "case_id": case_id, "prompt": prompt,
                            "answer": answer, "complete": complete,
                            "generated_tokens": len(new_tokens)})
            Path("comparison_results.json").write_text(
                json.dumps(answers, indent=2, ensure_ascii=False), encoding="utf-8"
            )
            if os.environ.get("EXPANDED_DATA") == "1" and len(answers) % 10 == 0:
                from huggingface_hub import HfApi
                HfApi().upload_file(repo_id="leonardomalburg/emi-lc-lora-pilot",
                                    path_or_fileobj="comparison_results.json",
                                    path_in_repo="expanded-experiment/comparison_results.json")
            print(label, case_id, "complete" if complete else "incomplete", flush=True)

    evaluate("base", model)
    model = PeftModel.from_pretrained(model, "adapter_output")
    evaluate("adapter", model)


if __name__ == "__main__":
    main()
