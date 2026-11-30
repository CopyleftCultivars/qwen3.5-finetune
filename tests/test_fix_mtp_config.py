"""Merged Qwen3.5 models must not declare an MTP layer their weights lack."""
from __future__ import annotations

import json
import struct
import tempfile
import unittest
from pathlib import Path

from scripts.fix_mtp_config import drop_missing_mtp_layers


def write_model(root: Path, config: dict, names: list[str], sharded: bool = True) -> None:
    (root / "config.json").write_text(json.dumps(config))
    if sharded:
        weight_map = {n: "model-00001-of-00001.safetensors" for n in names}
        (root / "model.safetensors.index.json").write_text(json.dumps({"weight_map": weight_map}))
    else:
        header = json.dumps({n: {"dtype": "BF16", "shape": [1], "data_offsets": [0, 2]} for n in names}).encode()
        (root / "model.safetensors").write_bytes(struct.pack("<Q", len(header)) + header + b"\0\0")


class DropMissingMtpTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def config(self):
        return json.loads((self.root / "config.json").read_text())

    def test_zeroes_declared_layer_when_weights_have_none(self):
        write_model(self.root, {"mtp_num_hidden_layers": 1, "num_hidden_layers": 24},
                    ["model.layers.0.mlp.up_proj.weight"])
        self.assertTrue(drop_missing_mtp_layers(self.root))
        self.assertEqual(self.config()["mtp_num_hidden_layers"], 0)
        self.assertEqual(self.config()["num_hidden_layers"], 24)

    def test_keeps_layer_when_mtp_weights_are_saved(self):
        write_model(self.root, {"mtp_num_hidden_layers": 1},
                    ["model.layers.0.mlp.up_proj.weight", "mtp.layers.0.mlp.up_proj.weight"])
        self.assertFalse(drop_missing_mtp_layers(self.root))
        self.assertEqual(self.config()["mtp_num_hidden_layers"], 1)

    def test_handles_nested_text_config_and_single_file(self):
        write_model(self.root, {"text_config": {"mtp_num_hidden_layers": 1}},
                    ["model.language_model.layers.0.mlp.up_proj.weight"], sharded=False)
        self.assertTrue(drop_missing_mtp_layers(self.root))
        self.assertEqual(self.config()["text_config"]["mtp_num_hidden_layers"], 0)

    def test_no_change_without_mtp_setting(self):
        write_model(self.root, {"num_hidden_layers": 24}, ["model.layers.0.mlp.up_proj.weight"])
        before = (self.root / "config.json").read_text()
        self.assertFalse(drop_missing_mtp_layers(self.root))
        self.assertEqual((self.root / "config.json").read_text(), before)


if __name__ == "__main__":
    unittest.main()
