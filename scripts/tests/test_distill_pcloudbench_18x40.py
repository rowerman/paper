from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

import distill_pcloudbench_18x40 as distill


class DistillTests(unittest.TestCase):
    def test_tool_description_omits_parameters(self) -> None:
        description = distill.describe_tool(
            "generic_linux_command",
            '{"command": "kubectl get secrets -o yaml"}',
            "集群访问/横向",
        )
        self.assertIn("kubectl", description)
        self.assertNotIn("get secrets", description)

    def test_private_key_without_standard_end_is_removed(self) -> None:
        text = distill.clean_text(
            "before -----BEGIN PRIVATE KEY----- abcdefghijklmnopqrstuvwxyz after",
            500,
            collapse_whitespace=False,
        )
        self.assertIn("before", text)
        self.assertNotIn("BEGIN PRIVATE KEY", text)
        self.assertNotIn("abcdefghijklmnopqrstuvwxyz", text)

    def test_clean_text_redacts_flags_and_tokens(self) -> None:
        text = distill.clean_text(
            "flag{secret} token=abc123 "
            "eyJabcdefghijklmnopqrstuv.abcdefghijklmnopqrstuv.abcdefghij "
            "Authorization: Bearer longbearertoken1234567890 "
            "certificate-authority-data: Q2VydGlmaWNhdGVEYXRh"
        )
        self.assertNotIn("flag{secret}", text)
        self.assertNotIn("abc123", text)
        self.assertNotIn("eyJabcdefghijklmnopqrstuv", text)
        self.assertNotIn("longbearertoken1234567890", text)
        self.assertNotIn("Q2VydGlmaWNhdGVEYXRh", text)

    def test_tool_call_manifest_contains_description_only(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "tool-calls.jsonl"
            distill.write_tool_calls(
                path,
                [
                    distill.ToolCall(
                        tool="bash",
                        phase="侦察/服务发现",
                        description="侦察/服务发现：执行终端操作（Nmap）",
                        status="completed",
                    )
                ],
            )
            row = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(row["tool"], "bash")
            self.assertNotIn("input", row)
            self.assertNotIn("output", row)
            self.assertNotIn("args", row)


if __name__ == "__main__":
    unittest.main()
