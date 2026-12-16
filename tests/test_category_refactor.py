import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REQUIREMENTS = ROOT / "requirements"


def requirement_uids(path):
    return set(re.findall(r"^UID: (.+)$", path.read_text(encoding="utf-8"), re.MULTILINE))


class CategoryRefactorTests(unittest.TestCase):
    def test_terminal_categories_and_class_allocations(self):
        all_requirements = "\n".join(
            path.read_text(encoding="utf-8")
            for path in REQUIREMENTS.rglob("*.sdoc")
        )
        self.assertNotRegex(all_requirements, r"(?m)^UID: (?:C[0-3]-)?VEH-")

        class0 = (REQUIREMENTS / "class_0_telematics/class_0_telematics.sdoc").read_text(
            encoding="utf-8"
        )
        class1 = (REQUIREMENTS / "class_1_wireless_multiseg/class_1_wireless_multiseg.sdoc").read_text(
            encoding="utf-8"
        )
        self.assertIn("UID: C0-COMMS-AC-010", class0)
        self.assertIn("UID: C0-SCP-100", class0)
        self.assertNotIn("UID: C1-COMMS-", class1)
        self.assertNotIn("UID: C0-CLOUD-", class0)
        self.assertNotIn("UID: C0-MOBILE-", class0)
        self.assertFalse((REQUIREMENTS / "common/vehicle_bus_connection.sdoc").exists())
        self.assertFalse((REQUIREMENTS / "common/cloud_backend.sdoc").exists())
        self.assertFalse((REQUIREMENTS / "common/mobile_app.sdoc").exists())
        self.assertFalse((REQUIREMENTS / "all_common/vehicle_bus_connection.sdoc").exists())
        self.assertFalse((REQUIREMENTS / "all_common/cloud_backend.sdoc").exists())
        self.assertFalse((REQUIREMENTS / "all_common/mobile_app.sdoc").exists())
        self.assertTrue((REQUIREMENTS / "cloud/cloud.sdoc").exists())
        self.assertTrue((REQUIREMENTS / "mobile/mobile_app.sdoc").exists())

    def test_terminal_requirements_are_in_cascade_baseline(self):
        terminal_uids = (
            requirement_uids(
                REQUIREMENTS / "cloud/cloud.sdoc"
            )
            | requirement_uids(REQUIREMENTS / "mobile/mobile_app.sdoc")
        )
        class0_uids = requirement_uids(
            REQUIREMENTS / "class_0_telematics/class_0_telematics.sdoc"
        )
        expected = {
            uid
            for uid in class0_uids
            if uid.startswith("C0-COMMS-")
        } | {"C0-SCP-100"} | terminal_uids

        baseline = json.loads(
            (ROOT / "tests/reference_baselines.json").read_text(encoding="utf-8")
        )["telematics"]
        self.assertEqual(set(baseline), expected)
        self.assertEqual(len(expected), len(baseline))

    def test_new_categories_have_heuristics_and_examples(self):
        cloud = (REQUIREMENTS / "cloud/cloud.sdoc").read_text(encoding="utf-8")
        mobile = (REQUIREMENTS / "mobile/mobile_app.sdoc").read_text(encoding="utf-8")

        for document in (cloud, mobile):
            self.assertIn("Applicability heuristic:", document)
            self.assertIn("Examples include", document)

        self.assertIn(
            "Any internet-connected service (and its systems) that interfaces with the truck.",
            cloud,
        )
        self.assertIn("PC-based OEM diagnostic software", mobile)

    def test_canonical_and_refined_requirements_have_concise_titles(self):
        canonical_paths = {
            Path("requirements/all_common/baseline_ecu.sdoc"),
            Path("requirements/all_common/vehicle_gateway_controls.sdoc"),
        }
        simple_allocation = re.compile(
            r"^(?:"
            r"Class [0-7] devices SHALL satisfy (?:baseline )?requirement [^.]+\."
            r"|Class 0 telematics systems SHALL satisfy "
            r"(?:baseline )?requirement [^.]+\."
            r"|Class 0 wireless interfaces SHALL satisfy requirement [^.]+\."
            r"|This Cloud or Back-end component must satisfy requirement [^.]+\s*"
            r"|This MOBILE / PC Software category must satisfy "
            r"requirement [^.]+\s*"
            r")$"
        )
        records = {}
        for path in REQUIREMENTS.rglob("*.sdoc"):
            for block in path.read_text(encoding="utf-8").split("[REQUIREMENT]")[1:]:
                uid_match = re.search(r"^UID: (.+)$", block, re.MULTILINE)
                statement_match = re.search(r"^STATEMENT:", block, re.MULTILINE)
                self.assertIsNotNone(uid_match, path)
                uid = uid_match.group(1)
                self.assertIsNotNone(statement_match, f"{path}: {uid}")
                title_match = re.search(
                    r"^TITLE: (.+)$",
                    block[:statement_match.start()],
                    re.MULTILINE,
                )
                statement_field = block[statement_match.start():].splitlines()
                if statement_field[0].startswith("STATEMENT: >>>"):
                    statement_end = block.index("\n<<<", statement_match.end())
                    statement_start = block.index("\n", statement_match.start()) + 1
                    statement = " ".join(
                        block[statement_start:statement_end].split()
                    )
                else:
                    statement = " ".join(statement_field[0].split(":", 1)[1].split())
                is_simple = simple_allocation.fullmatch(statement) is not None
                if path.relative_to(ROOT) in canonical_paths or not is_simple:
                    self.assertIsNotNone(title_match, f"{path}: {uid}")
                    self.assertLessEqual(
                        len(title_match.group(1)),
                        60,
                        f"{path}: {uid}",
                    )
                    self.assertLess(
                        title_match.start(),
                        statement_match.start(),
                        f"{path}: {uid}",
                    )
                else:
                    self.assertIsNone(
                        title_match,
                        f"Pure allocation {path}: {uid} should omit TITLE",
                    )
                records[uid] = {
                    "title": title_match.group(1) if title_match else None,
                    "parents": re.findall(
                        r"^  VALUE: (.+)$",
                        block,
                        re.MULTILINE,
                    ),
                }

        for uid, record in records.items():
            if not record["title"]:
                continue
            for parent in record["parents"]:
                if parent in records and records[parent]["title"]:
                    self.assertNotEqual(
                        record["title"],
                        records[parent]["title"],
                        f"Refined requirement {uid} repeats parent title",
                    )


if __name__ == "__main__":
    unittest.main()
