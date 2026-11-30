#!/usr/bin/env python3
"""Set mtp_num_hidden_layers to 0 when a saved model has no MTP weights.

Qwen/Qwen3.5-2B ships one multi-token-prediction (MTP) layer (`mtp.*` tensors)
and declares `mtp_num_hidden_layers: 1`. Loading it as `AutoModelForCausalLM`
drops those tensors, but `save_pretrained` keeps the base config, so a merged
model says it has an MTP layer that is not in its weights. llama.cpp's GGUF
converter trusts the config, adds a 25th block, and the GGUF then fails to load
with "missing tensor blk.24.attn_norm.weight".
"""
from __future__ import annotations

import argparse
import json
import struct
from pathlib import Path


def tensor_names(model_dir: Path) -> list[str]:
    index = model_dir / "model.safetensors.index.json"
    if index.is_file():
        return list(json.loads(index.read_text())["weight_map"])
    single = model_dir / "model.safetensors"
    if single.is_file():
        with single.open("rb") as f:
            (length,) = struct.unpack("<Q", f.read(8))
            header = json.loads(f.read(length))
        return [name for name in header if name != "__metadata__"]
    raise FileNotFoundError(f"No safetensors weights in {model_dir}")


def drop_missing_mtp_layers(model_dir: Path) -> bool:
    """Return True if config.json was changed."""
    config_path = model_dir / "config.json"
    config = json.loads(config_path.read_text())
    sections = [config]
    if isinstance(config.get("text_config"), dict):
        sections.append(config["text_config"])
    if not any(s.get("mtp_num_hidden_layers") for s in sections):
        return False
    if any(name.startswith("mtp.") or ".mtp." in name for name in tensor_names(model_dir)):
        return False
    for s in sections:
        if "mtp_num_hidden_layers" in s:
            s["mtp_num_hidden_layers"] = 0
    config_path.write_text(json.dumps(config, indent=2) + "\n")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model_dir", type=Path)
    args = parser.parse_args()
    if drop_missing_mtp_layers(args.model_dir):
        print(f"set mtp_num_hidden_layers to 0 in {args.model_dir / 'config.json'} (no MTP weights saved)")
    else:
        print("config.json already matches the saved weights")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
