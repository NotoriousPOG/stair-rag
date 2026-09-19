from __future__ import annotations

import re

from stair_rag.models import Document, Issue, TocNode, ValidationReport

HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
NUMBERED = re.compile(r"^(\d+(?:\.\d+)*)\s+(.*)$")


def _assign_ids(nodes_in_order: list[TocNode]) -> None:
    counters = [0] * 8
    last_level = 0
    for node in nodes_in_order:
        level = node.level
        if level < 1:
            level = 1
        if level > 6:
            level = 6
        node.level = level
        if level <= last_level:
            for i in range(level, len(counters)):
                if i != level - 1:
                    counters[i] = 0
        counters[level - 1] += 1
        for i in range(level, len(counters)):
            counters[i] = 0
        node.id = ".".join(str(counters[i]) for i in range(level) if counters[i])
        last_level = level


def document_from_markdown(
    text: str,
    *,
    doc_id: str = "upload",
    title: str = "Uploaded document",
    domain: str = "upload",
) -> Document:
    lines = text.replace("\r\n", "\n").split("\n")
    raw_nodes: list[TocNode] = []
    buffer: list[str] = []
    preamble: list[str] = []

    def flush() -> None:
        if not raw_nodes:
            if buffer:
                preamble.extend(buffer)
            buffer.clear()
            return
        raw_nodes[-1].content = "\n".join(buffer).strip()
        buffer.clear()

    for line in lines:
        match = HEADING.match(line)
        if match:
            flush()
            hashes, heading = match.group(1), match.group(2).strip()
            numbered = NUMBERED.match(heading)
            title_text = numbered.group(2).strip() if numbered else heading
            raw_nodes.append(
                TocNode(
                    id="tmp",
                    title=title_text or "Untitled",
                    level=len(hashes),
                )
            )
        else:
            buffer.append(line)
    flush()

    if not raw_nodes:
        raise ValueError("No markdown headings found. Add at least one # heading to build a ToC.")

    _assign_ids(raw_nodes)

    stack: list[TocNode] = []
    nodes: dict[str, TocNode] = {}
    roots: list[str] = []
    for node in raw_nodes:
        while stack and stack[-1].level >= node.level:
            stack.pop()
        if stack:
            parent = stack[-1]
            node.parent_id = parent.id
            parent.children.append(node.id)
        else:
            roots.append(node.id)
        nodes[node.id] = node
        stack.append(node)

    summary = " ".join(preamble).strip()
    return Document(
        id=doc_id,
        title=title,
        domain=domain,
        source="markdown",
        summary=summary,
        nodes=nodes,
        root_ids=roots,
    )


def validate_document(doc: Document) -> ValidationReport:
    issues: list[Issue] = []
    if not doc.nodes:
        issues.append(Issue(code="empty", severity="error", message="Document has no ToC nodes."))
    if not doc.root_ids:
        issues.append(Issue(code="no-root", severity="error", message="Document has no root ToC entries."))

    for nid, node in doc.nodes.items():
        if nid != node.id:
            issues.append(
                Issue(
                    code="id-mismatch",
                    severity="error",
                    message=f"Node key {nid} does not match node.id {node.id}.",
                    node_id=nid,
                )
            )
        if node.parent_id:
            parent = doc.nodes.get(node.parent_id)
            if parent is None:
                issues.append(
                    Issue(
                        code="missing-parent",
                        severity="error",
                        message=f"Parent {node.parent_id} is missing.",
                        node_id=nid,
                    )
                )
            elif nid not in parent.children:
                issues.append(
                    Issue(
                        code="orphan-child",
                        severity="error",
                        message=f"{nid} names parent {node.parent_id} but is not listed as a child.",
                        node_id=nid,
                    )
                )
        for child_id in node.children:
            child = doc.nodes.get(child_id)
            if child is None:
                issues.append(
                    Issue(
                        code="missing-child",
                        severity="error",
                        message=f"Child {child_id} is listed under {nid} but missing.",
                        node_id=nid,
                    )
                )
            elif child.parent_id != nid:
                issues.append(
                    Issue(
                        code="parent-pointer",
                        severity="error",
                        message=f"Child {child_id} does not point back to {nid}.",
                        node_id=nid,
                    )
                )
        if node.is_leaf and not node.content.strip():
            issues.append(
                Issue(
                    code="empty-leaf",
                    severity="error",
                    message=f"Leaf {nid} ({node.title}) has no body text.",
                    node_id=nid,
                )
            )
        if not node.is_leaf and node.content.strip() and len(node.content.strip()) > 80:
            issues.append(
                Issue(
                    code="parent-body",
                    severity="warning",
                    message=f"{nid} is a parent with its own body. STAIR retrieves leaves, so this intro is not a hit target.",
                    node_id=nid,
                )
            )
        if node.is_leaf and len(node.content.strip()) < 40:
            issues.append(
                Issue(
                    code="thin-leaf",
                    severity="warning",
                    message=f"Leaf {nid} is shorter than 40 characters.",
                    node_id=nid,
                )
            )

    titles: dict[str, list[str]] = {}
    for node in doc.nodes.values():
        key = node.title.strip().lower()
        titles.setdefault(key, []).append(node.id)
    for title, ids in titles.items():
        if title and len(ids) > 1:
            issues.append(
                Issue(
                    code="duplicate-title",
                    severity="warning",
                    message=f"Title {title!r} is used by {', '.join(ids)}.",
                    node_id=ids[0],
                )
            )

    leaves = [n for n in doc.nodes.values() if n.is_leaf]
    empty_leaves = [n for n in leaves if not n.content.strip()]
    coverage = sum(len(n.content) for n in leaves)
    errors = [i for i in issues if i.severity == "error"]
    return ValidationReport(
        ok=not errors,
        leaf_count=len(leaves),
        node_count=len(doc.nodes),
        coverage_chars=coverage,
        empty_leaf_count=len(empty_leaves),
        issues=issues,
    )
