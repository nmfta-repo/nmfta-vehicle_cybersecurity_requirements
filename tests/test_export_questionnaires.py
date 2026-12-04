import tempfile
import unittest
import zipfile
from pathlib import Path
from xml.etree import ElementTree

from strictdoc.api import (
    Parallelizer,
    ProjectConfigLoader,
    SDocDocumentIterator,
    SDocNode,
)

from scripts.export_questionnaires import ExportQuestionnaires


ROOT = Path(__file__).resolve().parents[1]
EXCEL_NS = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def requirement_nodes(exporter: ExportQuestionnaires):
    assert exporter.traceability_index is not None
    for document in exporter.traceability_index.document_tree.document_list:
        iterator = SDocDocumentIterator(document)
        for node, _ in iterator.all_content(print_fragments=False):
            if isinstance(node, SDocNode) and node.node_type == "REQUIREMENT":
                yield node


class QuestionnaireCascadingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output_dir = tempfile.TemporaryDirectory()
        config = ProjectConfigLoader.load(
            input_path=str(ROOT),
            output_dir=cls.output_dir.name,
        )
        cls.exporter = ExportQuestionnaires(config, Parallelizer.create(False))
        cls.exporter.build_index()
        cls.nodes_by_uid = {
            node.reserved_uid: node for node in requirement_nodes(cls.exporter)
        }

    @classmethod
    def tearDownClass(cls):
        cls.output_dir.cleanup()

    def test_cascaded_text_contains_each_unique_link_in_root_to_leaf_order(self):
        node = self.nodes_by_uid["C0-COMMS-AC-010"]
        chain = self.exporter.requirement_chain(node)
        self.assertGreater(len(chain), 1)

        cascaded = self.exporter.cascaded_requirement_text(node)
        positions = []
        seen_statements = set()
        for ancestor in reversed(chain):
            statement = (ancestor.get_meta_field_value_by_title("STATEMENT") or "").strip()
            normalized = " ".join(statement.split())
            if not normalized or normalized in seen_statements:
                continue
            seen_statements.add(normalized)
            self.assertIn(ancestor.reserved_uid, cascaded)
            self.assertIn(statement, cascaded)
            positions.append(cascaded.index(statement))

        self.assertEqual(positions, sorted(positions))

    def test_cascaded_criticality_is_inherited_from_abstract_requirement(self):
        node = self.nodes_by_uid["C1-AC-010"]
        chain = self.exporter.requirement_chain(node)
        abstract = chain[-1]
        expected = abstract.get_meta_field_value_by_title("CRITICALITY").strip()

        criticality, cascaded = self.exporter.resolve_ancestor_meta(node)

        self.assertEqual(criticality, expected)
        self.assertIn(node.reserved_uid, cascaded)
        self.assertIn(abstract.reserved_uid, cascaded)

    def test_workbook_uses_cascaded_requirement_header(self):
        self.exporter.export()
        workbook = Path(self.output_dir.name) / "vcr_questionnaires.xlsx"
        with zipfile.ZipFile(workbook) as archive:
            shared_strings = ElementTree.fromstring(
                archive.read("xl/sharedStrings.xml")
            )
            strings = [
                "".join(node.text or "" for node in item.iterfind(".//x:t", EXCEL_NS))
                for item in shared_strings.findall("x:si", EXCEL_NS)
            ]

        self.assertIn("Cascaded Requirement", strings)
        self.assertNotIn("Requirement Specification", strings)


if __name__ == "__main__":
    unittest.main()
