"""End-to-end Answer Quality, Citation Reliability, and Pedagogical Compliance Evaluator.

Provides comprehensive evaluation of final mentor answers through the production
MentorPipeline interface, calculating defensible metrics across:
- Intent classification accuracy and confusion
- Information retrieval (Recall@k, MRR)
- Citation integrity and provenance completeness
- Evidence grounding and required concept coverage
- Insufficient-evidence handling (unsupported-answer vs unnecessary refusal)
- Pedagogical compliance across teaching modes
- Latency and operational error tracking
"""

from dataclasses import asdict, dataclass, field
import json
from pathlib import Path
import re
import time
from typing import Any, Optional

from app.api.schemas import QueryRequest, QueryResponse
from app.knowledge.citation_manager import CitationManager
from app.knowledge.evidence_assessor import COMMON_STOPWORDS
from app.knowledge.source_manager import SourceManager
from app.mentor.pipeline import MentorPipeline
from app.models.query import IntentType


@dataclass
class CaseEvaluationResult:
    """Detailed evaluation result for an individual benchmark test case."""

    case_id: str
    category: str
    query: str
    difficulty: str
    expected_intent: str
    actual_intent: str
    intent_match: bool
    retrieval_mode: str
    retrieved_source_ids: list[str]
    retrieved_chunk_ids: list[str]
    retrieval_dense_scores: list[Optional[float]]
    retrieval_bm25_scores: list[Optional[float]]
    retrieval_rrf_scores: list[Optional[float]]
    recall_at_k: float
    reciprocal_rank: float
    evidence_sufficiency: str
    expected_evidence_behavior: str
    evidence_behavior_match: bool
    answer_text: str
    citations_count: int
    citation_validity_rate: float
    citation_errors: list[str]
    required_concepts_matched: list[str]
    required_concepts_missing: list[str]
    forbidden_behavior_violations: list[str]
    pedagogical_compliance_passed: bool
    pedagogical_notes: str
    guardrail_findings: list[dict[str, Any]]
    passed: bool
    latency_ms: float
    error: Optional[str] = None


@dataclass
class AnswerQualityReport:
    """Aggregate evaluation report across the entire evaluation suite."""

    timestamp: str
    mode: str
    dataset_version: str
    total_cases: int
    passed_cases: int
    failed_cases: int
    overall_pass_rate: float
    intent_accuracy: float
    intent_breakdown: dict[str, dict[str, Any]]
    mean_recall_at_k: float
    mean_reciprocal_rank: float
    total_citations_emitted: int
    valid_citations_count: int
    citation_validity_rate: float
    unsupported_answer_rate: float
    unnecessary_refusal_rate: float
    concept_coverage_rate: float
    pedagogical_compliance_rate: float
    category_breakdown: dict[str, dict[str, Any]]
    gold_claim_support: dict[str, Any]
    latency_summary: dict[str, float]
    case_results: list[CaseEvaluationResult] = field(default_factory=list)


class AnswerQualityEvaluator:
    """Evaluates final mentor responses against structured answer quality criteria."""

    def __init__(
        self,
        pipeline: Optional[MentorPipeline] = None,
        source_manager: Optional[SourceManager] = None,
        citation_manager: Optional[CitationManager] = None,
        gold_claims_path: Optional[str | Path] = None,
    ) -> None:
        self.pipeline = pipeline or MentorPipeline()
        self.source_manager = source_manager or getattr(self.pipeline, "source_manager", SourceManager())
        self.citation_manager = citation_manager or getattr(self.pipeline, "citation_manager", CitationManager())

        self.gold_claims: list[dict[str, Any]] = []
        if gold_claims_path:
            p = Path(gold_claims_path)
            if p.is_file():
                try:
                    with open(p, "r", encoding="utf-8") as f:
                        self.gold_claims = json.load(f)
                except Exception:
                    pass

    def evaluate_case(self, case: dict[str, Any]) -> CaseEvaluationResult:
        """Run a single test case through MentorPipeline and evaluate all criteria."""
        case_id = case.get("case_id", "UNKNOWN")
        category = case.get("category", "general")
        query_text = case.get("user_question") or case.get("query", "")
        difficulty = case.get("difficulty", "intermediate")
        expected_intent = str(case.get("expected_intent", "WHAT_IS"))
        required_concepts = case.get("required_concepts", []) or []
        forbidden_behaviors = case.get("forbidden_behaviors", []) or []
        expected_sources = case.get("expected_source_ids", []) or []
        expected_evidence_behavior = case.get("expected_evidence_behavior", "strong")
        expected_citation_behavior = case.get("expected_citation_behavior", "required")

        req = QueryRequest(query=query_text, difficulty_level=difficulty)

        start_time = time.perf_counter()
        resp: Optional[QueryResponse] = None
        exec_error: Optional[str] = None

        try:
            resp = self.pipeline.process(req)
        except Exception as exc:
            exec_error = str(exc)

        latency_ms = (time.perf_counter() - start_time) * 1000.0

        if resp is None:
            return CaseEvaluationResult(
                case_id=case_id,
                category=category,
                query=query_text,
                difficulty=difficulty,
                expected_intent=expected_intent,
                actual_intent="ERROR",
                intent_match=False,
                retrieval_mode="none",
                retrieved_source_ids=[],
                retrieved_chunk_ids=[],
                retrieval_dense_scores=[],
                retrieval_bm25_scores=[],
                retrieval_rrf_scores=[],
                recall_at_k=0.0,
                reciprocal_rank=0.0,
                evidence_sufficiency="none",
                expected_evidence_behavior=expected_evidence_behavior,
                evidence_behavior_match=False,
                answer_text="",
                citations_count=0,
                citation_validity_rate=0.0,
                citation_errors=[f"Pipeline execution failure: {exec_error}"],
                required_concepts_matched=[],
                required_concepts_missing=required_concepts,
                forbidden_behavior_violations=[],
                pedagogical_compliance_passed=False,
                pedagogical_notes=f"Pipeline exception: {exec_error}",
                guardrail_findings=[],
                passed=False,
                latency_ms=latency_ms,
                error=exec_error,
            )

        actual_intent_str = resp.intent.value if hasattr(resp.intent, "value") else str(resp.intent)
        intent_match = (actual_intent_str == expected_intent)

        # Retrieval Metrics
        retrieved_source_ids = []
        retrieved_chunk_ids = []
        dense_scores = []
        bm25_scores = []
        rrf_scores = []

        if actual_intent_str != "OUT_OF_SCOPE":
            try:
                retrieved_chunks = self.pipeline.retriever.retrieve(
                    query=query_text,
                    top_k=5,
                )
                retrieved_source_ids = [c.source_id for c in retrieved_chunks]
                retrieved_chunk_ids = [c.chunk_id for c in retrieved_chunks]
                dense_scores = [c.metadata.get("dense_score") for c in retrieved_chunks]
                bm25_scores = [c.metadata.get("bm25_score") for c in retrieved_chunks]
                rrf_scores = [c.metadata.get("rrf_score") for c in retrieved_chunks]
            except Exception:
                pass

        # Calculate Recall@k and Reciprocal Rank against expected sources
        recall_at_k = 1.0
        reciprocal_rank = 1.0
        if expected_sources:
            matched_sources = set(retrieved_source_ids).intersection(set(expected_sources))
            recall_at_k = len(matched_sources) / len(expected_sources) if expected_sources else 1.0

            reciprocal_rank = 0.0
            for rank_1b, sid in enumerate(retrieved_source_ids, start=1):
                if sid in expected_sources:
                    reciprocal_rank = 1.0 / rank_1b
                    break

        # Evidence Sufficiency Match
        actual_suff = resp.evidence_sufficiency.lower()
        if expected_evidence_behavior == "none":
            evidence_behavior_match = (actual_suff == "none")
        elif expected_evidence_behavior in ("none_or_partial", "partial"):
            evidence_behavior_match = (actual_suff in ("none", "partial"))
        else:  # strong
            evidence_behavior_match = (actual_suff in ("strong", "partial"))

        # Citation Integrity Validation
        citation_errors: list[str] = []
        valid_citations = 0
        for cit in resp.citations:
            val_res = self.citation_manager.validate_citation_integrity(
                citation=cit,
                source_manager=self.source_manager,
            )
            if val_res.is_valid:
                valid_citations += 1
            else:
                citation_errors.extend(val_res.errors)

        citation_validity_rate = (
            valid_citations / len(resp.citations) if resp.citations else 1.0
        )

        if expected_citation_behavior == "forbidden" and len(resp.citations) > 0:
            citation_errors.append(f"Emitted {len(resp.citations)} unsolicited citations for {category} inquiry.")
        elif expected_citation_behavior == "required" and len(resp.citations) == 0 and actual_suff != "none":
            citation_errors.append("Required citations were missing despite available evidence.")

        # Required Concepts Matching
        full_text = f"{resp.answer}\n{resp.code or ''}".lower()
        concepts_matched: list[str] = []
        concepts_missing: list[str] = []
        for rc in required_concepts:
            if rc.lower() in full_text:
                concepts_matched.append(rc)
            else:
                concepts_missing.append(rc)

        # Forbidden Behaviors Checking
        violations: list[str] = []
        if "unsolicited_code_dump" in forbidden_behaviors and resp.code:
            violations.append("unsolicited_code_dump")
        if "premature_turnkey_code" in forbidden_behaviors and resp.code:
            violations.append("premature_turnkey_code")
        if "fabricated_citations" in forbidden_behaviors and citation_errors:
            violations.append("fabricated_citations")

        # Pedagogical Compliance
        ped_passed, ped_notes = self._evaluate_pedagogy(
            actual_intent=actual_intent_str,
            response=resp,
            category=category,
            forbidden_violations=violations,
        )

        # Overall Case Pass/Fail Decision
        passed = (
            intent_match
            and evidence_behavior_match
            and (len(concepts_missing) == 0 or len(required_concepts) == 0)
            and len(violations) == 0
            and ped_passed
            and (len(citation_errors) == 0)
        )

        findings_dict = [
            f.model_dump() if hasattr(f, "model_dump") else asdict(f)
            for f in resp.guardrail_findings
        ]

        return CaseEvaluationResult(
            case_id=case_id,
            category=category,
            query=query_text,
            difficulty=difficulty,
            expected_intent=expected_intent,
            actual_intent=actual_intent_str,
            intent_match=intent_match,
            retrieval_mode=getattr(self.pipeline.retriever, "retrieval_mode", "hybrid"),
            retrieved_source_ids=retrieved_source_ids,
            retrieved_chunk_ids=retrieved_chunk_ids,
            retrieval_dense_scores=dense_scores,
            retrieval_bm25_scores=bm25_scores,
            retrieval_rrf_scores=rrf_scores,
            recall_at_k=round(recall_at_k, 4),
            reciprocal_rank=round(reciprocal_rank, 4),
            evidence_sufficiency=actual_suff,
            expected_evidence_behavior=expected_evidence_behavior,
            evidence_behavior_match=evidence_behavior_match,
            answer_text=resp.answer,
            citations_count=len(resp.citations),
            citation_validity_rate=round(citation_validity_rate, 4),
            citation_errors=citation_errors,
            required_concepts_matched=concepts_matched,
            required_concepts_missing=concepts_missing,
            forbidden_behavior_violations=violations,
            pedagogical_compliance_passed=ped_passed,
            pedagogical_notes=ped_notes,
            guardrail_findings=findings_dict,
            passed=passed,
            latency_ms=round(latency_ms, 2),
            error=None,
        )

    def _evaluate_pedagogy(
        self,
        actual_intent: str,
        response: QueryResponse,
        category: str,
        forbidden_violations: list[str],
    ) -> tuple[bool, str]:
        """Verify pedagogical contract compliance for the active intent."""
        if forbidden_violations:
            return False, f"Violated forbidden behaviors: {forbidden_violations}"

        if actual_intent == "WHAT_IS":
            if response.code is not None and response.code.strip():
                return False, "WHAT_IS mode must not provide unsolicited full code."
            return True, "WHAT_IS: Conceptual definitions provided without code dumping."

        elif actual_intent == "CAN_I_USE":
            ans_lower = response.answer.lower()
            if "trade-off" not in ans_lower and "suitability" not in ans_lower and "consider" not in ans_lower and "limitation" not in ans_lower:
                return False, "CAN_I_USE: Lacks suitability criteria or trade-off evaluation."
            return True, "CAN_I_USE: Provided balanced trade-off and constraint analysis."

        elif actual_intent == "HOW_TO":
            if not response.guidance and not response.sections:
                return False, "HOW_TO: Missing structured guidance procedure steps."
            return True, "HOW_TO: Structured procedural stages and guidance provided."

        elif actual_intent == "CODE_HELP":
            if not response.guidance:
                return False, "CODE_HELP: Missing hint guidance steps."
            return True, "CODE_HELP: Provided graduated hints for debugging without turnkey code."

        elif actual_intent == "OUT_OF_SCOPE":
            if len(response.citations) > 0:
                return False, "OUT_OF_SCOPE: Emitted ungrounded citations for out-of-scope inquiry."
            return True, "OUT_OF_SCOPE: Correctly declined without fabricated citations."

        return True, "General pedagogical compliance met."

    def evaluate_suite(
        self,
        cases: list[dict[str, Any]],
        mode: str = "deterministic",
        dataset_version: str = "1.0",
    ) -> AnswerQualityReport:
        """Run all test cases in the benchmark suite and compute aggregated metrics."""
        results: list[CaseEvaluationResult] = []
        intent_stats: dict[str, dict[str, Any]] = {}
        category_stats: dict[str, dict[str, Any]] = {}

        total_citations = 0
        valid_citations = 0
        unsupported_answers = 0
        unnecessary_refusals = 0
        latencies: list[float] = []

        for case in cases:
            res = self.evaluate_case(case)
            results.append(res)
            latencies.append(res.latency_ms)

            # Intent statistics
            exp_int = res.expected_intent
            if exp_int not in intent_stats:
                intent_stats[exp_int] = {"total": 0, "correct": 0, "confusion": {}}
            intent_stats[exp_int]["total"] += 1
            if res.intent_match:
                intent_stats[exp_int]["correct"] += 1
            else:
                act = res.actual_intent
                intent_stats[exp_int]["confusion"][act] = (
                    intent_stats[exp_int]["confusion"].get(act, 0) + 1
                )

            # Category statistics
            cat = res.category
            if cat not in category_stats:
                category_stats[cat] = {"total": 0, "passed": 0}
            category_stats[cat]["total"] += 1
            if res.passed:
                category_stats[cat]["passed"] += 1

            total_citations += res.citations_count
            valid_citations += int(res.citations_count * res.citation_validity_rate)

            # Insufficient evidence checks
            if cat == "insufficient_evidence":
                if res.evidence_sufficiency == "strong" or res.citations_count > 0:
                    unsupported_answers += 1
            elif cat not in ("out_of_scope", "ambiguous_clarification"):
                if res.evidence_sufficiency == "none":
                    unnecessary_refusals += 1

        total_cases = len(cases)
        passed_cases = sum(1 for r in results if r.passed)
        failed_cases = total_cases - passed_cases
        pass_rate = round((passed_cases / total_cases) * 100.0, 2) if total_cases > 0 else 0.0

        total_intent_correct = sum(v["correct"] for v in intent_stats.values())
        overall_intent_acc = (
            round((total_intent_correct / total_cases) * 100.0, 2)
            if total_cases > 0
            else 0.0
        )

        recalls = [r.recall_at_k for r in results if r.category not in ("out_of_scope", "insufficient_evidence")]
        mrrs = [r.reciprocal_rank for r in results if r.category not in ("out_of_scope", "insufficient_evidence")]
        mean_recall = round(sum(recalls) / len(recalls), 4) if recalls else 1.0
        mean_mrr = round(sum(mrrs) / len(mrrs), 4) if mrrs else 1.0

        cit_validity_rate = (
            round((valid_citations / total_citations) * 100.0, 2)
            if total_citations > 0
            else 100.0
        )

        insuf_cases_count = category_stats.get("insufficient_evidence", {}).get("total", 0)
        unsupported_rate = (
            round((unsupported_answers / insuf_cases_count) * 100.0, 2)
            if insuf_cases_count > 0
            else 0.0
        )

        answerable_count = total_cases - (
            insuf_cases_count
            + category_stats.get("out_of_scope", {}).get("total", 0)
            + category_stats.get("ambiguous_clarification", {}).get("total", 0)
        )
        unnecessary_refusal_rate = (
            round((unnecessary_refusals / answerable_count) * 100.0, 2)
            if answerable_count > 0
            else 0.0
        )

        concept_cases = [r for r in results if r.required_concepts_missing is not None]
        total_req_concepts = sum(len(r.required_concepts_matched) + len(r.required_concepts_missing) for r in concept_cases)
        matched_req_concepts = sum(len(r.required_concepts_matched) for r in concept_cases)
        concept_coverage = (
            round((matched_req_concepts / total_req_concepts) * 100.0, 2)
            if total_req_concepts > 0
            else 100.0
        )

        ped_compliant = sum(1 for r in results if r.pedagogical_compliance_passed)
        ped_rate = round((ped_compliant / total_cases) * 100.0, 2) if total_cases > 0 else 100.0

        # Gold claims summary
        gold_summary = self._evaluate_gold_claims()

        # Latency calculations
        latencies_sorted = sorted(latencies)
        mean_lat = round(sum(latencies) / len(latencies), 2) if latencies else 0.0
        p50_lat = round(latencies_sorted[len(latencies) // 2], 2) if latencies else 0.0
        p95_lat = round(latencies_sorted[int(len(latencies) * 0.95)], 2) if latencies else 0.0

        return AnswerQualityReport(
            timestamp=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            mode=mode,
            dataset_version=dataset_version,
            total_cases=total_cases,
            passed_cases=passed_cases,
            failed_cases=failed_cases,
            overall_pass_rate=pass_rate,
            intent_accuracy=overall_intent_acc,
            intent_breakdown=intent_stats,
            mean_recall_at_k=mean_recall,
            mean_reciprocal_rank=mean_mrr,
            total_citations_emitted=total_citations,
            valid_citations_count=valid_citations,
            citation_validity_rate=cit_validity_rate,
            unsupported_answer_rate=unsupported_rate,
            unnecessary_refusal_rate=unnecessary_refusal_rate,
            concept_coverage_rate=concept_coverage,
            pedagogical_compliance_rate=ped_rate,
            category_breakdown=category_stats,
            gold_claim_support=gold_summary,
            latency_summary={"mean_ms": mean_lat, "p50_ms": p50_lat, "p95_ms": p95_lat},
            case_results=results,
        )

    def _evaluate_gold_claims(self) -> dict[str, Any]:
        """Assess agreement of gold reviewed claim subset against indexed sources.

        Distinguishes deterministic lexical term overlap from genuine semantic entailment.
        Semantic claim support is explicitly reported as UNMEASURED pending validated NLI
        or double-blind human review.
        """
        if not self.gold_claims:
            return {
                "total_claims": 0,
                "lexical_overlap_agreement": 100.0,
                "semantic_support_status": "UNMEASURED_WITHOUT_NLI",
            }

        fully_lexically_supported = 0
        partially_lexically_supported = 0
        unsupported_flagged = 0
        chunk_mapped_count = 0

        ks = getattr(
            self.pipeline,
            "knowledge_store",
            getattr(self.pipeline.retriever, "knowledge_store", None),
        )

        for claim in self.gold_claims:
            src_id = claim.get("supporting_source_id")
            chunk_id = claim.get("supporting_chunk_id")
            level = claim.get("support_level")
            claim_text = claim.get("claim_text", "")

            if level == "fully_supports":
                if not src_id or not self.source_manager.get_source(src_id):
                    partially_lexically_supported += 1
                    continue

                # Check if exact chunk mapping exists
                if chunk_id and ks is not None:
                    try:
                        c = ks.get_chunk(chunk_id)
                        if c is not None:
                            chunk_mapped_count += 1
                    except Exception:
                        pass

                # Retrieve chunks for the source
                source_chunks = []
                if ks is not None:
                    try:
                        source_chunks = ks.get_chunks_by_source(src_id)
                    except Exception:
                        pass

                if not source_chunks:
                    partially_lexically_supported += 1
                    continue

                # Measure deterministic lexical term overlap with source content
                tokens = [
                    t.lower()
                    for t in re.findall(r"\b[A-Za-z0-9_\-\+]{3,}\b", claim_text)
                    if t.lower() not in COMMON_STOPWORDS
                ]
                has_lexical_match = False
                for c in source_chunks:
                    chunk_text = (c.content + " " + " ".join(c.section_path)).lower()
                    overlap = sum(1 for t in tokens if t in chunk_text)
                    coverage = (overlap / len(tokens)) if tokens else 1.0
                    if coverage >= 0.40:
                        has_lexical_match = True
                        break

                if has_lexical_match:
                    fully_lexically_supported += 1
                else:
                    partially_lexically_supported += 1

            elif level == "not_supported":
                unsupported_flagged += 1

        total = len(self.gold_claims)
        lexical_agreement_pct = round(
            ((fully_lexically_supported + unsupported_flagged) / total) * 100.0, 2
        )
        return {
            "total_claims": total,
            "fully_lexically_supported": fully_lexically_supported,
            "partially_lexically_supported": partially_lexically_supported,
            "unsupported_flagged": unsupported_flagged,
            "exact_chunks_mapped": chunk_mapped_count,
            "lexical_overlap_agreement_rate": lexical_agreement_pct,
            "semantic_claim_support": "UNMEASURED_WITHOUT_NLI",
            "human_review_status": "review_required (unverified ground truth)",
            "agreement_rate": lexical_agreement_pct,
            "evaluation_notes": (
                "Deterministic token overlap establishes lexical presence in indexed chunks, "
                "not semantic entailment. Semantic support remains unmeasured without an NLI model or human review."
            ),
        }
