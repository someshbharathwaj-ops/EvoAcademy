import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = REPO_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

# Ensure evaluation is not erroneously in sys.path shadowing the 'datasets' package
sys.path = [p for p in sys.path if not Path(p).resolve().name == "evaluation"]

from app.knowledge.retriever import KnowledgeRetriever
from app.knowledge.evidence_assessor import EvidenceAssessor
from app.models.query import IntentType

retriever = KnowledgeRetriever()
assessor = EvidenceAssessor()

test_queries = [
    ("Foundational Concept", "What is the general scheme of an evolutionary algorithm?", IntentType.WHAT_IS),
    ("Textbook Algorithm", "Rechenberg 1/5 success rule step size mutation adaptation", IntentType.HOW_TO),
    ("Technical Identifier / Equation", "Holland schema theorem order defining length", IntentType.WHAT_IS),
    ("GECCO Paper Topic", "evaluation time bias asynchronous parallel evolutionary algorithms", IntentType.WHAT_IS),
    ("Standalone IEEE Paper", "Airspace sectoring graph partitioning aircraft control workload", IntentType.HOW_TO),
    ("InTech Research Chapter", "Quantum-inspired differential evolutionary algorithm permutative scheduling", IntentType.WHAT_IS),
    ("Absent / Out of Scope", "How to bake a chocolate chip sourdough bread recipe", IntentType.OUT_OF_SCOPE)
]

print("==================================================")
print("   EvoAcademy Corpus Retrieval Smoke Test         ")
print("==================================================")

for label, query, intent in test_queries:
    print(f"\n--- Query [{label}]: \"{query}\" ---")
    results = retriever.retrieve(query, top_k=3)
    assessment = assessor.assess(query, intent, results)
    print(f"Sufficiency: {assessment.sufficiency.value} | Max Score: {assessment.max_score:.4f} | Reason: {assessment.reason}")
    for i, c in enumerate(results, 1):
        dense_s = c.metadata.get("dense_score")
        bm25_s = c.metadata.get("bm25_score")
        rrf_s = c.metadata.get("rrf_score")
        p_start = c.metadata.get("page_start", "N/A")
        print(f"  [{i}] Source: {c.source_id} | Title: {c.source_title}")
        print(f"      Section: {c.section_path} | Page: {p_start}")
        print(f"      Scores -> dense={dense_s}, bm25={bm25_s}, rrf={rrf_s}")
        snippet = c.content[:130].replace("\n", " ").strip()
        safe_snippet = snippet.encode("ascii", errors="replace").decode("ascii")
        print(f"      Content: {safe_snippet}...")
