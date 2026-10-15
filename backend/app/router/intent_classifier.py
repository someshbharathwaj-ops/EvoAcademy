"""Intent classification and query routing module.

Responsible for discerning learner intent behind evolutionary algorithm inquiries
(e.g., conceptual questions vs. applicability vs. procedural how-to vs. code debugging vs. out-of-scope).
"""

from abc import ABC, abstractmethod
import re
from typing import Optional

from app.models.query import IntentType, Query


class BaseIntentClassifier(ABC):
    """Abstract interface for intent classification strategies."""

    @abstractmethod
    def classify(self, query: str | Query) -> IntentType:
        """Classify a raw query or Query object into an IntentType.

        Args:
            query: User question string or Query domain model.

        Returns:
            Resolved IntentType classification.
        """
        raise NotImplementedError

    @abstractmethod
    def classify_with_confidence(self, query: str | Query) -> tuple[IntentType, float]:
        """Classify query and return both IntentType and confidence score [0.0 - 1.0]."""
        raise NotImplementedError


# Core Evolutionary Computation keywords, entities, and optimization concepts
EC_KEYWORDS = {
    # Algorithms & families
    "genetic algorithm", "genetic algorithms", "ga", "cma-es", "cma es", "covariance matrix adaptation",
    "differential evolution", "de", "evolution strategy", "evolution strategies", "es", "(1+1)-es", "(mu, lambda)-es",
    "genetic programming", "gp", "nsga", "nsga-ii", "nsga2", "nsga-iii", "spea2", "moea/d", "pso",
    "particle swarm", "ant colony", "metaheuristic", "metaheuristics", "evolutionary", "evolutionary computation",
    "evolutionary algorithm", "evolutionary algorithms", "ea", "eas", "island model", "cellular ga",
    "asynchronous ea", "asynchronous eas", "parallel ea", "parallel eas", "master-worker", "steady-state",
    "grammatical evolution",

    # Operators & mechanics
    "crossover", "recombination", "sbx", "simulated binary crossover", "mutation", "mutation rate",
    "mutation probability", "bit-flip", "polynomial mutation", "gaussian mutation", "selection",
    "tournament selection", "roulette wheel", "fitness proportionate", "truncation selection",
    "rank selection", "elitism", "elite individuals", "elite", "next_generation", "offspring", "parent",
    "parents", "chromosome", "chromosomes", "allele", "alleles", "genotype", "phenotype", "population",
    "population size", "generation", "generations", "candidate solution",

    # Fitness & Landscapes
    "fitness", "fitness function", "fitness loop", "fitness evaluation", "objective function",
    "fitness landscape", "ruggedness", "epistasis", "schema theorem", "building block hypothesis",
    "premature convergence", "diversity", "genetic drift", "selection pressure", "stagnation", "stagnate",
    "hypervolume", "crowding distance", "non-dominated sorting", "non-dominated", "pareto", "pareto front",
    "pareto dominance", "multi-objective", "1/5th success rule", "1/5 success rule", "penalty functions", "surrogate model",

    # Researchers & specialized literature concepts in corpus
    "rechenberg", "karns", "desell", "glasmachers", "kenny", "vmes", "evaluation time bias",
    "cutting planes", "stochastic programming",

    # Problem structures
    "combinatorial optimization", "traveling salesperson", "travelling salesperson", "tsp", "knapsack",
    "continuous optimization", "constrained optimization", "benchmark functions", "latin hypercube"
}

# Explicit non-EC / off-topic domain indicators
OUT_OF_SCOPE_TRIGGERS = [
    # Web, networking, backend, frontend
    r"\brest\s+api\b", r"\bnode(\.js)?\b", r"\bexpress\b", r"\breact\b", r"\buseeffect\b",
    r"\bhook\b", r"\bnginx\b", r"\bssl\b", r"\bssl\s+termination\b", r"\bdocker\b",
    r"\bkubernetes\b", r"\bhtml\b", r"\bcss\b", r"\bvue\b", r"\bangular\b", r"\bdjango\b",
    r"\bflask\b", r"\bsql\b", r"\bdatabase\b", r"\bmongodb\b",

    # Quantum computing & unrelated physics
    r"\bshor('s)?\b", r"\bquantum\s+factoring\b", r"\bquantum\s+computing\b", r"\bgrover\b",

    # Geography, trivia, civics
    r"\bcapital\s+of\b", r"\bpresident\s+of\b", r"\bprime\s+minister\b", r"\bpopulation\s+of\b",
    r"\baustralia\b", r"\bweather\b", r"\bforecast\b",

    # Humanities, literature, arts
    r"\bshakespeare('s)?\b", r"\bmacbeth\b", r"\bhamlet\b", r"\bessay\b", r"\bpoem\b",
    r"\b(reading|writing)\s+a\s+novel\b",
    r"\bmovie\b", r"\bfilm\b", r"\bsong\b", r"\bactor\b", r"\bdirector\b",

    # Everyday life, food, finance
    r"\brecipe\b", r"\bcake\b", r"\bcookies\b", r"\bcook(ing)?\b", r"\bchocolate\b",
    r"\bstock\s+price\b", r"\bapple\s+stock\b", r"\bbitcoin\b", r"\bcrypto\b",
    r"\bhoroscope\b", r"\brestaurant\b", r"\bpolitics\b", r"\belection\b"
]

# Code debugging, syntax troubleshooting, and runtime performance diagnostics
CODE_HELP_PATTERNS = [
    # Explicit debugging tokens & error messages
    r"\bdebug\b", r"\bhelp\s+me\s+debug\b", r"\bfix\s+(my\s+)?code\b", r"\bsyntax\s+error\b",
    r"\btraceback\b", r"\bexception\b", r"\berror\s+in\s+my\b", r"\bbug\s+in\b", r"\bsegfault\b",
    r"\bindexerror\b", r"\blist\s+index\s+out\s+of\s+range\b", r"\bunclosed\s+parenthesis\b",
    r"\btypeerror\b", r"\bvalueerror\b", r"\battributeerror\b",
    r"\b(nans?|infs?)\b", r"\bidentical\s+clones\b", r"\bcheck\s+this\b.*\b(syntax|function|operator)\b",
    r"\bwhat(\'s|\s+is)\s+wrong\b",
    r"\bwhat\s+is\s+wrong\s+(with\s+)?(my\s+)?([a-zA-Z0-9_\-\s]{1,30})?(code|algorithm|implementation|operator|loop|function|crossover|mutation|selection)\b",
    r"\bhas\s+a\s+bug\b", r"\boff-by-one\b",
    r"\bdiagnos(e|ing)\b",

    # Code structures & snippets
    r"\bdef\s+[a-zA-Z_]\w*\s*\(", r"\bdef\s+[a-zA-Z_]\w*\b", r"\bclass\s+[a-zA-Z_]\w*:",
    r"\breturn\s+\[.*for.*in", r"\blambda\s+[a-zA-Z_]\w*:", r"```python",
    r"\bwhile\s+true\b",

    # Implementation / runtime bug symptoms in EC programs
    r"\bwhy\s+does\s+my\b",
    r"\bwhy\s+is\s+my\b",
    r"\bwhy\s+did\b.*\b(break|fail|corrupt|produce|ruin|violate)\b",
    r"\bwhy\s+does\b.*\b(mutate\s+every|stagnate|get\s+stuck|freeze|fail|crash|loop)\b",
    r"\bmy\s+.*\b(loop\s+is\s+too\s+slow|too\s+slow\s+in\s+python|never\s+finishes|infinite\s+loop|stagnates?|freeze|nans?|infs?)\b",
    r"\b(running|executing)\s+(extremely\s+|too\s+)?slowly\b",
    r"\b(speed\s+up|vectorize|optimize)\s+(my\s+)?(fitness\s+)?(evaluations?|loop|sorting)\b",
    r"\bhow\s+do\s+i\s+ensure\b.*\b(aren't|not)\s+mutated\s+in\s+python\b",
    r"\bwithout\s+copying\s+the\s+entire\s+population\b",
    r"\bwhat\s+could\s+cause\b.*\b(infinite\s+loop|loop\s+to\s+freeze|freeze)\b",
    r"\bget\s+stuck\s+choosing\s+the\s+same\s+individual\b",
    r"\bgets?\s+stuck\s+in\s+a\s+local\s+(minimum|optimum)\b",
    r"\b(stuck|converging)\s+to\s+(the\s+exact\s+same|the\s+same|identical)\b",
    r"\b(duplicate\s+(cities|genes|individuals|solutions)|broken\s+permutations)\b",
    r"\bcode\s+snippet\b", r"\bcode\s+help\b"
]

CAN_I_USE_PATTERNS = [
    r"\bcan\s+i\s+use\b", r"\bcan\s+we\s+use\b", r"\bcan\s+[a-zA-Z0-9_\-\s]{1,40}\s+be\s+used\b",
    r"\bis\s+[a-zA-Z0-9_\-\s]{1,40}\s+(suitable|appropriate)\b",
    r"\bshould\s+i\s+use\b", r"\bapplicability\s+of\b", r"\bwhen\s+to\s+use\b",
    r"\bcan\s+[a-zA-Z0-9_\-\s]{1,40}\s+handle\b", r"\bsuitable\s+for\b"
]

HOW_TO_PATTERNS = [
    r"\bhow\s+do\s+i\b", r"\bhow\s+to\b", r"\bhow\s+can\s+i\b", r"\bhow\s+should\s+i\b",
    r"\bhow\s+do\s+you\b", r"\bhow\s+would\s+i\b",
    r"\bsteps\s+to\b", r"\bguide\s+me\b", r"\bprocedure\s+(to|for)\b",
    r"\b(explain\s+)?how\s+([a-zA-Z0-9_\-\s]{1,40})\s+(generates?|creates?|models?|computes?|calculates?|adjusts?|updates?|works?|operates?|executes?|samples?|produces?|handles?)\b",
    r"\bhow\s+(does|do)\b.*\b(adjust|operate|create|maintain|handle|represent|compute|calculate|update|work|apply|execute|mitigate|model|generate|sample|produce|evaluate)\b",
    r"\bmitigation\s+strategy\b",
    r"\bformulate\b", r"\bdesign\s+a\b", r"\bimplement\s+a\b",
    r"\bimplement(ing)?\b.*\b(in\s+my\s+algorithm|in\s+an?\s+algorithm|in\s+python|operator|rule|strategy|crossover|selection|mutation)\b",
    r"\bhow\s+do\s+i\s+(select|tune|prevent|measure|implement|formulate|design|apply)\b"
]

WHAT_IS_PATTERNS = [
    r"\bwhat\s+is\b", r"\bwhat\s+are\b", r"\bdefine\b", r"\bdefinition\s+of\b",
    r"\bexplain\b", r"\bmeaning\s+of\b", r"\bwhat\s+does\b.*\bmean\b",
    r"\bconcept\s+of\b", r"\bintuition\s+behind\b", r"\btell\s+me\s+about\b",
    r"\bdescribe\b", r"\bwhat\s+do\s+we\s+mean\s+by\b",
    r"\bwhy\s+is\s+[a-zA-Z0-9_\-]+\s+proven\s+to\b"
]


def has_ec_keyword(text: str) -> bool:
    """Check whether text contains recognized Evolutionary Computation terms."""
    lowered = text.lower()
    tokens = set(re.findall(r"\b[a-z0-9_-]+\b", lowered))
    for kw in EC_KEYWORDS:
        if len(kw) <= 2:
            if kw in tokens:
                return True
        else:
            if kw in lowered:
                return True
    return False


class IntentClassifier(BaseIntentClassifier):
    """Deterministic, priority-based intent classifier for EvoAcademy.

    Dispatches learner inquiries into supported mentor intents:
        - WHAT_IS: Conceptual inquiries requiring definition, intuition, and examples.
        - CAN_I_USE: Applicability inquiries analyzing fitness landscape suitability.
        - HOW_TO: Procedural inquiries requiring pedagogical problem formulation.
        - CODE_HELP: Implementation debugging, syntax troubleshooting, and code structure.
        - OUT_OF_SCOPE: Queries unrelated to Evolutionary Computation.
    """

    def __init__(
        self,
        confidence_threshold: float = 0.70,
        default_intent: IntentType = IntentType.WHAT_IS,
    ) -> None:
        self.confidence_threshold = confidence_threshold
        self.default_intent = default_intent

    def _extract_text(self, query: str | Query) -> str:
        if isinstance(query, Query):
            return query.text
        return str(query)

    def classify_with_confidence(self, query: str | Query) -> tuple[IntentType, float]:
        raw_text = self._extract_text(query).strip()
        if not raw_text:
            return IntentType.OUT_OF_SCOPE, 1.0

        lowered = raw_text.lower()
        is_ec = has_ec_keyword(lowered)

        # 1. OUT_OF_SCOPE: check for explicit off-topic triggers
        for pat in OUT_OF_SCOPE_TRIGGERS:
            if re.search(pat, lowered):
                return IntentType.OUT_OF_SCOPE, 0.98

        # 2. Check CODE_HELP patterns (high priority over generic HOW_TO / WHAT_IS)
        for pat in CODE_HELP_PATTERNS:
            if re.search(pat, lowered):
                return IntentType.CODE_HELP, 0.95

        # 3. Check CAN_I_USE patterns (applicability & suitability)
        for pat in CAN_I_USE_PATTERNS:
            if re.search(pat, lowered):
                # Verify that it is not completely foreign to optimization
                if is_ec or any(w in lowered for w in ["problem", "optimization", "algorithm", "objective"]):
                    return IntentType.CAN_I_USE, 0.94
                return IntentType.OUT_OF_SCOPE, 0.90

        # 4. Check HOW_TO patterns (procedural formulation)
        for pat in HOW_TO_PATTERNS:
            if re.search(pat, lowered):
                if is_ec or any(w in lowered for w in ["algorithm", "optimization", "problem", "population"]):
                    return IntentType.HOW_TO, 0.92
                return IntentType.OUT_OF_SCOPE, 0.90

        # 5. Check WHAT_IS patterns (conceptual definition)
        for pat in WHAT_IS_PATTERNS:
            if re.search(pat, lowered):
                if is_ec:
                    return IntentType.WHAT_IS, 0.94
                # Interrogative without EC concepts -> OUT_OF_SCOPE
                return IntentType.OUT_OF_SCOPE, 0.92

        # 6. Keyword presence fallback for queries that directly name EC concepts
        if is_ec:
            return self.default_intent, 0.78

        # 7. Unmatched & no domain signal -> OUT_OF_SCOPE
        return IntentType.OUT_OF_SCOPE, 0.90

    def classify(self, query: str | Query) -> IntentType:
        """Classify a raw query or Query domain model into an IntentType."""
        intent, confidence = self.classify_with_confidence(query)
        if confidence < self.confidence_threshold:
            return self.default_intent
        return intent
