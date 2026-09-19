from __future__ import annotations

from pydantic import BaseModel, Field


class TocNode(BaseModel):
    id: str
    title: str
    parent_id: str | None = None
    children: list[str] = Field(default_factory=list)
    content: str = ""
    level: int = 1

    @property
    def is_leaf(self) -> bool:
        return not self.children


class GoldQuery(BaseModel):
    query: str
    gold_leaf_id: str
    note: str = ""


class Document(BaseModel):
    id: str
    title: str
    domain: str
    source: str = "authored"
    summary: str = ""
    nodes: dict[str, TocNode]
    root_ids: list[str]
    gold_queries: list[GoldQuery] = Field(default_factory=list)

    def node(self, node_id: str) -> TocNode:
        return self.nodes[node_id]

    def leaves(self) -> list[TocNode]:
        return [n for n in self.iter_preorder() if n.is_leaf]

    def iter_preorder(self) -> list[TocNode]:
        out: list[TocNode] = []

        def walk(nid: str) -> None:
            node = self.nodes[nid]
            out.append(node)
            for child in node.children:
                walk(child)

        for root in self.root_ids:
            walk(root)
        return out

    def path_ids(self, node_id: str) -> list[str]:
        chain: list[str] = []
        current: str | None = node_id
        seen: set[str] = set()
        while current:
            if current in seen:
                break
            seen.add(current)
            chain.append(current)
            current = self.nodes[current].parent_id
        chain.reverse()
        return chain

    def path_titles(self, node_id: str) -> list[str]:
        return [self.nodes[i].title for i in self.path_ids(node_id)]

    def reading_text(self) -> str:
        parts: list[str] = []
        for node in self.iter_preorder():
            heading = f"{node.id} {node.title}".strip()
            parts.append(heading)
            if node.content.strip():
                parts.append(node.content.strip())
        return "\n\n".join(parts)


class Issue(BaseModel):
    code: str
    severity: str
    message: str
    node_id: str | None = None


class ValidationReport(BaseModel):
    ok: bool
    leaf_count: int
    node_count: int
    coverage_chars: int
    empty_leaf_count: int
    issues: list[Issue]


class Hit(BaseModel):
    unit_id: str
    title: str
    score: float
    text: str
    is_leaf: bool
    path: list[str]
    kind: str
    hallucinated: bool = False


class RetrievalResult(BaseModel):
    method: str
    label: str
    query: str
    document_id: str
    hits: list[Hit]
    selected: Hit | None
    notes: list[str] = Field(default_factory=list)


class MethodComparison(BaseModel):
    query: str
    document_id: str
    results: list[RetrievalResult]


class GroundedAnswer(BaseModel):
    query: str
    document_id: str
    leaf_id: str
    title: str
    path: list[str]
    evidence: str
    answer: str
    score: float
    notes: list[str] = Field(default_factory=list)
