import argparse
import os
import sys
from typing import Iterator, Optional

import xlsxwriter
from strictdoc.api import (
    ALL_EDGES,
    DocumentTreeError,
    ExcelGenerator,
    GraphLinkType,
    Parallelizer,
    ProjectConfig,
    ProjectConfigLoader,
    SDocDocument,
    SDocDocumentIterator,
    SDocNode,
    TraceabilityIndex,
    TraceabilityIndexBuilder,
)


class ExportQuestionnaires:
    def __init__(self, project_config: ProjectConfig, parallelizer: Parallelizer):
        self.project_config = project_config
        self.parallelizer = parallelizer
        self.traceability_index: Optional[TraceabilityIndex] = None

    def build_index(self) -> None:
        try:
            traceability_index: TraceabilityIndex = (
                TraceabilityIndexBuilder.create(
                    project_config=self.project_config,
                    parallelizer=self.parallelizer,
                )
            )
            self.traceability_index = traceability_index
        except DocumentTreeError as exc:
            print(exc.to_print_message())  # noqa: T201
            sys.exit(1)

    def requirement_chain(self, node: SDocNode) -> list[SDocNode]:
        """Return the requirement and all ancestors in leaf-to-root order."""
        assert self.traceability_index is not None

        chain = [node]
        pending = [node]
        visited = {id(node)}
        while pending:
            current = pending.pop(0)
            parents = list(
                self.traceability_index.graph_database.get_link_values(
                    link_type=GraphLinkType.NODE_TO_PARENT_NODES,
                    lhs_node=current,
                    edge=ALL_EDGES,
                )
            )
            parents.sort(key=lambda parent: parent.reserved_uid or "")
            for parent in parents:
                marker = id(parent)
                if marker in visited:
                    continue
                visited.add(marker)
                chain.append(parent)
                pending.append(parent)
        return chain

    @staticmethod
    def _meta(node: SDocNode, field: str) -> str:
        return (node.get_meta_field_value_by_title(field) or "").strip()

    def _chain_entries(self, node: SDocNode) -> Iterator[tuple[SDocNode, str]]:
        """Yield deduplicated statements in root-to-leaf order."""
        entries = []
        for ancestor in reversed(self.requirement_chain(node)):
            statement = self._meta(ancestor, "STATEMENT")
            normalized = " ".join(statement.split())
            if normalized and normalized not in {
                " ".join(existing.split()) for _, existing in entries
            }:
                entries.append((ancestor, statement))
        yield from entries

    def cascaded_requirement_text(self, node: SDocNode) -> str:
        """
        Render the effective requirement chain for a questionnaire recipient.

        The normative root statement is shown first, followed by every
        non-duplicated refinement that scopes it to the questionnaire row.
        """
        entries = list(self._chain_entries(node))
        parts = []
        for index, (entry_node, statement) in enumerate(entries):
            title = self._meta(entry_node, "TITLE") or self._meta(
                entry_node, "CATEGORY"
            )
            uid = entry_node.reserved_uid or "(no UID)"
            heading = f"{uid} - {title}" if title else uid
            if index == 0 and len(entries) > 1:
                heading = f"Cascaded requirement: {heading}"
            elif len(entries) > 1:
                heading = f"Refinement: {heading}"
            parts.append(f"{heading}\n{statement}")
        return "\n\n".join(parts)

    def resolve_ancestor_meta(self, node: SDocNode):
        """
        Resolve the display criticality and cascaded requirement text.
        """
        chain = self.requirement_chain(node)
        criticality = next(
            (
                self._meta(entry, "CRITICALITY")
                for entry in chain
                if self._meta(entry, "CRITICALITY")
            ),
            "None",
        )
        return criticality, self.cascaded_requirement_text(node)

    def export(self) -> None:
        assert self.traceability_index is not None

        output_dir = self.project_config.output_dir or "docs/html"
        os.makedirs(output_dir, exist_ok=True)
        workbook_path = os.path.join(output_dir, "vcr_questionnaires.xlsx")

        fields = [
            "UID",
            "Criticality",
            "Cascaded Requirement",
            "Yes",
            "In-Part",
            "No",
            "N/A",
            "Notes",
        ]
        column_widths = ExcelGenerator._init_columns_width(fields)
        column_widths["Cascaded Requirement"].update(
            {"max_width": column_widths["Cascaded Requirement"]["max_width"] * 5}
        )
        column_widths["Notes"].update(
            {"max_width": column_widths["Notes"]["max_width"] * 4}
        )

        criticality_order = {"High": 3, "Medium": 2, "Low": 1, "None": 0}

        with xlsxwriter.Workbook(workbook_path) as workbook:
            workbook.set_properties(
                {
                    "title": "NMFTA Vehicle Cybersecurity Requirements Questionnaires",
                    "comments": (
                        "Created with StrictDoc from sources in "
                        "https://github.com/nmfta-repo/nmfta-vehicle_cybersecurity_requirements ."
                    ),
                }
            )
            wrap_format = workbook.add_format({"text_wrap": True})

            def write_sheet(sheet_name: str, nodes: list):
                if not nodes:
                    return

                # Clean sheet name and truncate to 31 chars (Excel limit)
                safe_name = sheet_name[:31].replace(":", "-").replace("/", "-")
                worksheet = workbook.add_worksheet(name=safe_name)

                for idx, field in enumerate(fields):
                    worksheet.write(0, idx, field)
                worksheet.freeze_panes(1, 0)

                # Sort by criticality descending
                def sort_key(node: SDocNode):
                    crit_str, _ = self.resolve_ancestor_meta(node)
                    return criticality_order.get(crit_str, 0)

                nodes.sort(key=sort_key, reverse=True)

                row = 0
                for row, node in enumerate(nodes):
                    uid = node.reserved_uid or ""
                    crit_str, display_text = self.resolve_ancestor_meta(node)

                    worksheet.write(row + 1, 0, uid, wrap_format)
                    worksheet.write(row + 1, 1, crit_str, wrap_format)
                    worksheet.write(row + 1, 2, display_text, wrap_format)

                if nodes:
                    worksheet.add_table(
                        0,
                        0,
                        row + 1,
                        len(fields) - 1,
                        {
                            "columns": ExcelGenerator._init_headers(fields),
                            "style": "Table Style Medium 4",
                        },
                    )

                ExcelGenerator._set_columns_width(
                    workbook, worksheet, column_widths, fields
                )

            # Define order of classes
            for document in self.traceability_index.document_tree.document_list:
                if not document.title.startswith("Class "):
                    continue

                if "Class 0" in document.title:
                    # Class 0 decomposes into 4 architectural components matching the TSRM model
                    component_map = {
                        "Vehicle Bus Connection": "Class 0 - Vehicle Connection",
                        "Wireless Connectivity": "Class 0 - Connectivity",
                        "Cloud Component": "Class 0 - Cloud Back-end",
                        "Mobile Application": "Class 0 - Mobile App",
                    }
                    for section in document.section_contents:
                        if not hasattr(section, "section_contents") or not section.section_contents:
                            continue
                        sec_title = section.get_meta_field_value_by_title("TITLE") or ""
                        matched_name = None
                        for key, tab_name in component_map.items():
                            if key in sec_title:
                                matched_name = tab_name
                                break
                        if matched_name:
                            req_nodes = [
                                n for n in section.section_contents
                                if isinstance(n, SDocNode) and n.node_type == "REQUIREMENT"
                            ]
                            write_sheet(matched_name, req_nodes)
                else:
                    document_iterator = SDocDocumentIterator(document)
                    req_nodes = []
                    for node, _ in document_iterator.all_content(print_fragments=False):
                        if isinstance(node, SDocNode) and node.node_type == "REQUIREMENT":
                            req_nodes.append(node)

                    if req_nodes:
                        write_sheet(document.title, req_nodes)

        print(f"Exported questionnaires to {workbook_path}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        sys.argv.pop(1)

    parser = argparse.ArgumentParser(
        description="Export questionnaires from SDoc documents."
    )
    parser.add_argument("input_path", type=str, help="Path to input path.")
    parser.add_argument(
        "--output-dir",
        type=str,
        default="docs/html",
        help="Optional directory to save output.",
    )

    args = parser.parse_args()

    project_config = ProjectConfigLoader.load(
        input_path=args.input_path, output_dir=args.output_dir
    )
    parallelizer = Parallelizer.create(False)

    exporter = ExportQuestionnaires(
        project_config=project_config, parallelizer=parallelizer
    )
    exporter.build_index()
    exporter.export()
