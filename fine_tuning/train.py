"""Train a small QLoRA adapter on the loaded LC examples.

Run on a GPU after installing torch, transformers, trl, peft, datasets,
accelerate and bitsandbytes. The output directory must be saved before a
temporary GPU machine is stopped.
"""
import os
from pathlib import Path

import torch
from datasets import load_dataset
from peft import LoraConfig
from transformers import AutoModelForImageTextToText, AutoTokenizer, BitsAndBytesConfig
from trl import SFTConfig, SFTTrainer

MODEL = "Qwen/Qwen3.5-9B"
REVISION = "c202236235762e1c871ad0ccb60c8ee5ba337b9a"
DATA = Path(__file__).resolve().parent


def main():
    data_directory = DATA / "expanded" if os.environ.get("EXPANDED_DATA") == "1" else DATA
    quantization = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.bfloat16,
        bnb_4bit_use_double_quant=True,
    )
    model = AutoModelForImageTextToText.from_pretrained(
        MODEL, revision=REVISION, quantization_config=quantization, device_map="auto"
    )
    model.config.use_cache = False
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION)
    datasets = load_dataset("json", data_files={
        "train": str(data_directory / "train.jsonl"),
        "validation": str(data_directory / "validation.jsonl"),
    })
    datasets = datasets.map(lambda row: {"chat_template_kwargs": {"enable_thinking": False}})
    adapter = LoraConfig(
        r=8,
        lora_alpha=16,
        lora_dropout=0.05,
        target_modules=r".*language_model.*\.(q_proj|v_proj)$",
        task_type="CAUSAL_LM",
    )
    settings = SFTConfig(
        output_dir="adapter_output",
        num_train_epochs=2,
        per_device_train_batch_size=1,
        gradient_accumulation_steps=4,
        learning_rate=0.0001,
        bf16=True,
        gradient_checkpointing=True,
        logging_steps=5,
        eval_strategy="epoch",
        save_strategy="no",
        report_to="none",
        seed=42,
        max_steps=1 if os.environ.get("SMOKE_TEST") == "1" else -1,
    )
    trainer = SFTTrainer(
        model=model,
        processing_class=tokenizer,
        train_dataset=datasets["train"],
        eval_dataset=datasets["validation"],
        peft_config=adapter,
        args=settings,
    )
    trainer.train()
    trainer.save_model("adapter_output")
    tokenizer.save_pretrained("adapter_output")


if __name__ == "__main__":
    main()
