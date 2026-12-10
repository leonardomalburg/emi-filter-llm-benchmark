"""Run the pilot from a private Hub repository and save results back to it."""
import json
import os
import platform
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path

from huggingface_hub import HfApi, hf_hub_download

REPO = "leonardomalburg/emi-lc-lora-pilot"
FILES = ["benchmark.py", "lowpass.py", "test_cases.json", "fine_tuning/train.py",
         "fine_tuning/compare.py", "fine_tuning/train.jsonl", "fine_tuning/validation.jsonl"]


def main():
    work = Path("pilot")
    for name in FILES:
        source = Path(hf_hub_download(REPO, name, revision=os.environ["SOURCE_REVISION"]))
        target = work / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read_bytes())
    os.chdir(work)
    packages = ("torch", "transformers", "trl", "peft", "datasets", "accelerate", "bitsandbytes")
    metadata = {"python": platform.python_version(), "packages": {name: version(name) for name in packages},
                "model_revision": "c202236235762e1c871ad0ccb60c8ee5ba337b9a",
                "source_revision": os.environ["SOURCE_REVISION"],
                "smoke_test": os.environ.get("SMOKE_TEST") == "1"}
    Path("run_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(json.dumps(metadata), flush=True)
    subprocess.run([sys.executable, "fine_tuning/train.py"], check=True)
    api = HfApi()
    prefix = "smoke-test" if metadata["smoke_test"] else "experiment"
    api.upload_folder(repo_id=REPO, folder_path="adapter_output", path_in_repo=f"{prefix}/adapter")
    api.upload_file(repo_id=REPO, path_or_fileobj="run_metadata.json", path_in_repo=f"{prefix}/run_metadata.json")
    if not metadata["smoke_test"]:
        try:
            subprocess.run([sys.executable, "fine_tuning/compare.py"], check=True)
        finally:
            if Path("comparison_results.json").exists():
                api.upload_file(repo_id=REPO, path_or_fileobj="comparison_results.json",
                                path_in_repo=f"{prefix}/comparison_results.json")
    print("Results saved to private Hugging Face repository.", flush=True)


if __name__ == "__main__":
    main()
