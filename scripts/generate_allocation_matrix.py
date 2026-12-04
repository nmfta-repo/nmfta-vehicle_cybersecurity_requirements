#!/usr/bin/env python3
"""Generate the rendered requirement allocation matrix from StrictDoc."""

from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path
from typing import Iterable

from strictdoc.api import (
    ALL_EDGES,
    GraphLinkType,
    Parallelizer,
    ProjectConfigLoader,
    SDocDocumentIterator,
    SDocNode,
    TraceabilityIndex,
    TraceabilityIndexBuilder,
)

SOURCE_PATHS = (
    "requirements/all_common/baseline_ecu.sdoc",
    "requirements/all_common/vehicle_gateway_controls.sdoc",
)
CLASS_LABELS = (
    ("C0", "Telematics", "requirements/class_0_"),
    ("C1", "Multi-Segment with Wireless", "requirements/class_1_"),
    ("C2", "Vehicle Gateway", "requirements/class_2_"),
    (
        "C3",
        "Multi-Segment with Untrusted Wired Connection",
        "requirements/class_3_",
    ),
    ("C4", "Multi-Segment", "requirements/class_4_"),
    ("C5", "Single-Segment High Risk", "requirements/class_5_"),
    ("C6", "Single-Segment Medium Risk", "requirements/class_6_"),
    ("C7", "Single-Segment Low Risk", "requirements/class_7_"),
    ("CLOUD", "Cloud Service", "requirements/cloud/cloud.sdoc"),
    (
        "MOBILE",
        "MOBILE / PC Software",
        "requirements/mobile/mobile_app.sdoc",
    ),
)
CRITICALITY_CLASSES = {
    "High": "high",
    "Medium": "medium",
    "Low": "low",
}


def requirement_nodes(document):
    for node, _ in SDocDocumentIterator(document).all_content(print_fragments=False):
        if isinstance(node, SDocNode) and node.node_type == "REQUIREMENT":
            if node.reserved_uid:
                yield node


def normalized(value: str | None) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def node_source_path(root: Path, node: SDocNode) -> str:
    source = Path(node.ng_document_reference._document._tx_filename).resolve()
    return source.relative_to(root).as_posix()


def ancestor_uids(index: TraceabilityIndex, node: SDocNode) -> set[str]:
    result: set[str] = set()
    pending = list(
        index.graph_database.get_link_values(
            link_type=GraphLinkType.NODE_TO_PARENT_NODES,
            lhs_node=node,
            edge=ALL_EDGES,
        )
    )
    visited: set[int] = set()
    while pending:
        parent = pending.pop()
        marker = id(parent)
        if marker in visited:
            continue
        visited.add(marker)
        if parent.reserved_uid:
            result.add(parent.reserved_uid)
        pending.extend(
            index.graph_database.get_link_values(
                link_type=GraphLinkType.NODE_TO_PARENT_NODES,
                lhs_node=parent,
                edge=ALL_EDGES,
            )
        )
    return result


def criticality_badge(criticality: str) -> str:
    css_class = CRITICALITY_CLASSES.get(criticality)
    if css_class is None:
        raise ValueError(f"Unsupported abstract requirement criticality: {criticality!r}")
    letter = criticality[0]
    return (
        f'<span class="vcr-criticality {css_class}" '
        f'title="{html.escape(criticality)}" aria-label="{html.escape(criticality)}">'
        f"{letter}</span>"
    )


def source_link(source_path: str, uid: str) -> tuple[str, ...]:
    output_path = Path(source_path).with_suffix(".sdoc.html")
    href = f"../{output_path.as_posix()}#{uid}"
    return (
        f'<a href="{html.escape(href, quote=True)}">',
        f"  <code>{html.escape(uid)}</code>",
        "</a>",
    )


def render_matrix(root: Path, output_path: Path) -> str:
    project_config = ProjectConfigLoader.load(input_path=str(root))
    relative_output = output_path.relative_to(root).as_posix()
    project_config.include_doc_paths = [
        path
        for path in project_config.include_doc_paths
        if path != relative_output
    ]
    index = TraceabilityIndexBuilder.create(
        project_config=project_config,
        parallelizer=Parallelizer.create(False),
    )

    nodes_by_source: dict[str, list[SDocNode]] = {}
    for document in index.document_tree.document_list:
        nodes = list(requirement_nodes(document))
        if not nodes:
            continue
        source = node_source_path(root, nodes[0])
        nodes_by_source[source] = nodes

    abstract_nodes: list[SDocNode] = []
    for source_path in SOURCE_PATHS:
        abstract_nodes.extend(nodes_by_source[source_path])
    abstract_uids = {node.reserved_uid for node in abstract_nodes}
    if len(abstract_nodes) != 117 or len(abstract_uids) != 117:
        raise ValueError(
            f"Expected 117 unique abstract requirements, found "
            f"{len(abstract_nodes)} nodes and {len(abstract_uids)} unique UIDs."
        )

    allocations: dict[str, set[str]] = {
        class_id: set() for class_id, _, _ in CLASS_LABELS
    }
    for class_id, _, source_match in CLASS_LABELS:
        class_sources = sorted(
            source
            for source in nodes_by_source
            if source == source_match or source.startswith(source_match)
        )
        if len(class_sources) != 1:
            raise ValueError(
                f"Expected one StrictDoc source for {class_id}, "
                f"found {class_sources}."
            )
        for node in nodes_by_source[class_sources[0]]:
            allocations[class_id].update(
                ancestor_uids(index, node) & abstract_uids
            )

    rows: list[str] = []
    for node in abstract_nodes:
        uid = node.reserved_uid
        criticality = normalized(node.get_meta_field_value_by_title("CRITICALITY"))
        title = normalized(node.get_meta_field_value_by_title("TITLE"))
        category = normalized(node.get_meta_field_value_by_title("CATEGORY"))
        display_name = title or category or "Abstract requirement"
        source_path = node_source_path(root, node)
        rows.append(
            f'<tr data-abstract-uid="{html.escape(uid, quote=True)}">'
        )
        rows.extend(
            [
                "  <th scope=\"row\">",
                *(f"    {line}" for line in source_link(source_path, uid)),
                (
                    '    <span class="vcr-matrix-title">'
                    f"{html.escape(display_name)}</span>"
                ),
                "  </th>",
            ]
        )
        for class_id, _, _ in CLASS_LABELS:
            if uid in allocations[class_id]:
                rows.extend(
                    [
                        '  <td class="vcr-allocation vcr-allocation-yes">',
                        f"    {criticality_badge(criticality)}",
                        "  </td>",
                    ]
                )
            else:
                rows.append('  <td class="vcr-allocation vcr-allocation-no"></td>')
        rows.append("</tr>")

    headers = "\n".join(
        (
            '        <th scope="col">'
            f'<span title="{html.escape(label)}">{class_id}</span></th>'
        )
        for class_id, label, _ in CLASS_LABELS
    )
    body = "\n".join(f"         {line}" for line in rows)
    return f"""[DOCUMENT]
TITLE: Requirement Allocation Matrix

[GRAMMAR]
IMPORT_FROM_FILE: @vcr_grammar

[TEXT]
STATEMENT: >>>
.. raw:: html

   <style>
   .vcr-matrix-intro {{ max-width: 70rem; }}
   .vcr-criticality {{
     display: inline-grid;
     place-items: center;
     width: 1.6rem;
     height: 1.6rem;
     border-radius: 50%;
     color: #fff;
     font-size: .72rem;
     font-weight: 700;
     line-height: 1;
   }}
   .vcr-criticality.high {{ background: #b42318; }}
   .vcr-criticality.medium {{ background: #b54708; }}
   .vcr-criticality.low {{ background: #067647; }}
   .vcr-matrix-legend {{
     display: flex;
     gap: 1rem;
     align-items: center;
     margin: .75rem 0 1rem;
   }}
   .vcr-matrix-legend > span {{
     display: inline-flex;
     gap: .4rem;
     align-items: center;
   }}
   .vcr-matrix-wrap {{
     max-width: 100%;
     max-height: 75vh;
     overflow: auto;
     border: 1px solid #d0d5dd;
   }}
   .vcr-matrix {{
     border-collapse: separate;
     border-spacing: 0;
     font-size: .78rem;
     table-layout: fixed;
     width: 100%;
     min-width: 0;
   }}
   .vcr-matrix th, .vcr-matrix td {{
     border-right: 1px solid #d0d5dd;
     border-bottom: 1px solid #d0d5dd;
     padding: .42rem .3rem;
   }}
   .vcr-matrix thead th {{
     position: sticky;
     top: 0;
     z-index: 3;
     background: #172b4d;
     color: #fff;
     text-align: center;
   }}
   .vcr-matrix thead th:first-child {{
     left: 0;
     z-index: 4;
     width: 30%;
     min-width: 0;
     text-align: left;
   }}
   .vcr-matrix tbody th {{
     position: sticky;
     left: 0;
     z-index: 2;
     width: 30%;
     min-width: 0;
     background: #fff;
     text-align: left;
   }}
   .vcr-matrix tbody tr:nth-child(even) th,
   .vcr-matrix tbody tr:nth-child(even) td {{
     background-color: #f8fafc;
   }}
   .vcr-matrix tbody tr:hover th,
   .vcr-matrix tbody tr:hover td {{
     background-color: #fff7d6;
   }}
   .vcr-allocation {{
     width: 7%;
     min-width: 0;
     text-align: center;
   }}
   .vcr-matrix-title {{
     display: block;
     margin-top: .18rem;
     color: #475467;
     font-size: .72rem;
     font-weight: 400;
     white-space: normal;
   }}
   </style>
   <div class="vcr-matrix-intro">
     <p>
       This generated matrix shows the current allocation of all 117 abstract
       requirements to Classes 0 through 7 and the concrete CLOUD and MOBILE
       terminal classes. A blank cell means that the requirement is not
       allocated to that terminal class. A circle means that it is allocated
       and its letter identifies the abstract requirement's criticality.
     </p>
     <div class="vcr-matrix-legend"
          aria-label="Criticality legend">
       <strong>Criticality:</strong>
       <span>
         {criticality_badge("High")} High
       </span>
       <span>
         {criticality_badge("Medium")} Medium
       </span>
       <span>
         {criticality_badge("Low")} Low
       </span>
     </div>
   </div>
   <div class="vcr-matrix-wrap">
     <table class="vcr-matrix"
            aria-label="Requirement allocation by vehicle device class">
       <thead>
         <tr>
           <th scope="col">Abstract requirement</th>
{headers}
         </tr>
       </thead>
       <tbody>
{body}
       </tbody>
     </table>
   </div>
<<<
"""


def parse_args(argv: Iterable[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate the StrictDoc requirement allocation matrix."
    )
    parser.add_argument("root", nargs="?", default=".", help="Repository root.")
    parser.add_argument(
        "--output",
        default="docs/requirement_allocation_matrix.sdoc",
        help="Output path relative to the repository root.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Fail when the checked-in generated file is stale.",
    )
    return parser.parse_args(argv)


def main(argv: Iterable[str] | None = None) -> int:
    args = parse_args(argv)
    root = Path(args.root).resolve()
    output = Path(args.output)
    if not output.is_absolute():
        output = root / output
    output = output.resolve()
    try:
        generated = render_matrix(root, output)
    except (KeyError, OSError, ValueError) as error:
        print(f"Unable to generate allocation matrix: {error}", file=sys.stderr)
        return 1

    if args.check:
        if not output.exists() or output.read_text() != generated:
            print(
                f"{output.relative_to(root)} is stale. Run "
                f"`python scripts/generate_allocation_matrix.py {args.root}`.",
                file=sys.stderr,
            )
            return 1
        print(
            f"Verified {output.relative_to(root)} contains 117 requirements and "
            "10 concrete class columns."
        )
        return 0

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(generated)
    print(f"Wrote {output.relative_to(root)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
