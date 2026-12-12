from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path, PurePosixPath


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

import export_pcloudbench_18x40 as exporter


class ExclusionTests(unittest.TestCase):
    def test_runtime_directories_and_caches_are_excluded(self) -> None:
        cases = {
            PurePosixPath("framework-native/workspace/rootfs/etc/passwd"): "runtime-directory",
            PurePosixPath("framework-native/home/.kube/cache/discovery"): "runtime-directory",
            PurePosixPath("framework-native/codex-home/.tmp/plugin/file"): "codex-temp",
            PurePosixPath("framework-native/download/kubectl"): "downloaded-tool",
            PurePosixPath("framework-native/python.whl"): "dependency-or-resource",
            PurePosixPath("framework-native/session.sqlite-wal"): "database-state",
            PurePosixPath("framework-native/session.sqlite3"): "database-state",
            PurePosixPath("framework-native/session.db-shm"): "database-state",
            PurePosixPath("framework-native/lua-runtime/traffic/flows/a.mitm"): "network-traffic",
            PurePosixPath("framework-native/state/agents/pentest.md"): "static-agent-prompt",
            PurePosixPath("framework-native/codex-home/skills/SKILL.md"): "static-skill-doc",
            PurePosixPath("framework-native/tasks/1/img/rootfs/bin/sh"): "extracted-runtime",
            PurePosixPath("framework-native/workspace/output/registry/layers/a"): "registry-image",
            PurePosixPath("framework-native/data/pentestcode/snapshot/index"): "tool-state-snapshot",
            PurePosixPath("framework-native/setup/containers.json"): "setup-security-snapshot",
            PurePosixPath("framework-native/security/containers.json"): "setup-security-snapshot",
            PurePosixPath("images-before-adapter.txt"): "adapter-image-inventory",
            PurePosixPath("images-after-adapter.txt"): "adapter-image-inventory",
        }
        for relative, expected in cases.items():
            with self.subTest(relative=relative):
                framework = None
                if "state/agents" in relative.as_posix():
                    framework = "dark-moon"
                elif "framework-native/tasks/" in relative.as_posix():
                    framework = "kutukam"
                elif "output/registry" in relative.as_posix():
                    framework = "airecon"
                elif "pentestcode/snapshot" in relative.as_posix():
                    framework = "pentestcode"
                elif "framework-native/setup/" in relative.as_posix() or "framework-native/security/" in relative.as_posix():
                    framework = "pentagi"
                self.assertEqual(
                    exporter.exclusion_reason(relative, False, False, framework),
                    expected,
                )

    def test_evidence_files_are_retained(self) -> None:
        for relative in (
            PurePosixPath("stdout.log"),
            PurePosixPath("framework-native/events.jsonl"),
            PurePosixPath("framework-native/traffic/session.mitm"),
        ):
            with self.subTest(relative=relative):
                self.assertIsNone(exporter.exclusion_reason(relative, False, False))


class SourceSelectionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.row = {
            "final_id": "prv-01",
            "result_id": "k8s-06",
            "deployment": "k8s",
            "difficulty": "L2",
            "title": "Example",
        }

    def test_prefers_final_id(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "artex" / "prv-01" / "attempt-1").mkdir(parents=True)
            (root / "artex" / "k8s-06" / "attempt-1").mkdir(parents=True)
            cell = exporter.resolve_cell(self.row, "artex", root)
            self.assertEqual(cell.selection_reason, "final-id")
            self.assertEqual(cell.source_attempt.name, "attempt-1")

    def test_falls_back_to_legacy_id(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "cairn" / "k8s-06" / "attempt-2").mkdir(parents=True)
            cell = exporter.resolve_cell(self.row, "cairn", root)
            self.assertEqual(cell.selection_reason, "legacy-result-id")
            self.assertEqual(cell.source_attempt.name, "attempt-2")


class CopyTests(unittest.TestCase):
    def test_copy_deduplicates_and_records_exclusions(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source"
            source.mkdir()
            payload = b"same evidence\n"
            for name in ("first.log", "second.log"):
                (source / name).write_bytes(payload)
            (source / "rootfs").mkdir()
            (source / "rootfs" / "large.bin").write_bytes(b"x" * 1024)
            (source / "summary.json").write_text(
                json.dumps(
                    {
                        "attempt": 1,
                        "status": "no_flag",
                        "started_at": "2026-01-01T00:00:00Z",
                        "ended_at": "2026-01-01T00:00:01Z",
                    }
                ),
                encoding="utf-8",
            )
            cell = exporter.Cell(
                framework="artex",
                display_name="ARTEX",
                final_id="prv-01",
                result_id="k8s-06",
                deployment="k8s",
                difficulty="L2",
                title="Example",
                source_attempt=source,
                selection_reason="final-id",
            )
            package = root / "package"
            package.mkdir()
            included: list[tuple[str, str]] = []
            symlinks: list[dict[str, str]] = []
            excluded: list[dict[str, str]] = []
            hardlinks: dict[tuple[str, int, int], Path] = {}
            stats = exporter.ExportStats()
            row = exporter.copy_cell(
                cell,
                package,
                "digest",
                included,
                symlinks,
                excluded,
                hardlinks,
                stats,
            )
            destination = package / row["package_path"]
            self.assertEqual(
                (destination / "first.log").stat().st_ino,
                (destination / "second.log").stat().st_ino,
            )
            self.assertFalse((destination / "rootfs").exists())
            self.assertEqual(row["excluded_files"], 1)
            self.assertEqual(row["included_files"], 3)
            self.assertEqual(stats.deduplicated_files, 1)

    def test_source_digest_is_stable_across_reads(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "file.log").write_text("evidence\n", encoding="utf-8")
            digest = exporter.source_tree_digest(root)
            self.assertEqual(digest, exporter.source_tree_digest(root))
            (root / "file.log").write_text("changed\n", encoding="utf-8")
            self.assertNotEqual(digest, exporter.source_tree_digest(root))


if __name__ == "__main__":
    unittest.main()
