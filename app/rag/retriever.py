from dataclasses import dataclass
import re


@dataclass(frozen=True)
class RetrievedDocument:
    doc_id: str
    title: str
    source: str
    text: str
    score: float


class DocumentRetriever:
    def __init__(self, documents: list[RetrievedDocument]) -> None:
        self.documents = documents

    @classmethod
    def demo(cls) -> "DocumentRetriever":
        docs = [
            RetrievedDocument(
                doc_id="earnings-nvda-q1",
                title="NVDA earnings call themes",
                source="demo://earnings/nvda-q1",
                text=(
                    "NVDA demand remains elevated across datacenter AI accelerators. "
                    "Management highlighted supply availability, gross margin durability, "
                    "and hyperscaler concentration as important monitoring items."
                ),
                score=0,
            ),
            RetrievedDocument(
                doc_id="semis-risk-note",
                title="Semiconductor cycle risk note",
                source="demo://research/semis-risk",
                text=(
                    "Semiconductor leaders face export controls, inventory digestion, foundry capacity "
                    "constraints, and abrupt changes in enterprise AI spending."
                ),
                score=0,
            ),
            RetrievedDocument(
                doc_id="rates-market-note",
                title="Rates and valuation note",
                source="demo://macro/rates-valuation",
                text=(
                    "Long-duration growth equities are sensitive to interest-rate expectations. "
                    "High valuation multiples can compress quickly if growth decelerates."
                ),
                score=0,
            ),
        ]
        return cls(docs)

    def search(self, query: str, tickers: list[str], limit: int = 5) -> list[RetrievedDocument]:
        terms = set(re.findall(r"[a-z0-9]+", query.lower()))
        ticker_terms = {ticker.lower() for ticker in tickers}
        scored = []
        for doc in self.documents:
            haystack = f"{doc.title} {doc.text}".lower()
            lexical_hits = sum(1 for term in terms if term in haystack)
            ticker_hits = sum(2 for ticker in ticker_terms if ticker in haystack)
            score = lexical_hits + ticker_hits
            if score > 0:
                scored.append(
                    RetrievedDocument(
                        doc_id=doc.doc_id,
                        title=doc.title,
                        source=doc.source,
                        text=doc.text,
                        score=float(score),
                    )
                )
        return sorted(scored, key=lambda item: item.score, reverse=True)[:limit]
