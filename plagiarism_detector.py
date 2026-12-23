"""Code similarity signals for Python source submissions."""

import ast
import io
import keyword
import tokenize
from collections import Counter
from typing import TypedDict


class ComparisonResult(TypedDict):
    token: float
    ast: float
    final: float
    verdict: str


_IGNORED_NODE_TYPES = (ast.Name, ast.Constant, ast.Load, ast.Store, ast.Del)
_IGNORED_TOKEN_TYPES = {
    tokenize.COMMENT,
    tokenize.ENCODING,
    tokenize.ENDMARKER,
    tokenize.INDENT,
    tokenize.DEDENT,
    tokenize.NEWLINE,
    tokenize.NL,
}


def _normalized_tokens(source: str) -> list[str]:
    normalized = []
    try:
        tokens = tokenize.generate_tokens(io.StringIO(source).readline)
        for token in tokens:
            if token.type in _IGNORED_TOKEN_TYPES:
                continue
            if token.type == tokenize.NAME:
                normalized.append(token.string if keyword.iskeyword(token.string) else "ID")
            elif token.type == tokenize.NUMBER:
                normalized.append("NUMBER")
            elif token.type == tokenize.STRING:
                normalized.append("STRING")
            else:
                normalized.append(token.string)
    except (tokenize.TokenError, IndentationError):
        pass
    return normalized


def _shingles(tokens: list[str], size: int) -> Counter[tuple[str, ...]]:
    return Counter(tuple(tokens[index : index + size]) for index in range(len(tokens) - size + 1))


def _dice_similarity(left: Counter[object], right: Counter[object]) -> float:
    left_size = sum(left.values())
    right_size = sum(right.values())
    if not left_size or not right_size:
        return 0.0
    shared = sum((left & right).values())
    return 2 * shared / (left_size + right_size)


def _token_similarity(source_a: str, source_b: str) -> float:
    tokens_a = _normalized_tokens(source_a)
    tokens_b = _normalized_tokens(source_b)
    if not tokens_a or not tokens_b:
        return 0.0
    shingle_size = min(4, len(tokens_a), len(tokens_b))
    return _dice_similarity(
        _shingles(tokens_a, shingle_size),
        _shingles(tokens_b, shingle_size),
    )


def _structure_features(tree: ast.AST) -> Counter[str]:
    features: Counter[str] = Counter()
    for node in ast.walk(tree):
        if isinstance(node, _IGNORED_NODE_TYPES):
            continue
        if isinstance(node, ast.Module) and not node.body:
            continue
        features[f"node:{type(node).__name__}"] += 1
        for field, value in ast.iter_fields(node):
            children = value if isinstance(value, list) else [value]
            for child in children:
                if isinstance(child, ast.AST) and not isinstance(
                    child, _IGNORED_NODE_TYPES
                ):
                    features[
                        f"edge:{type(node).__name__}.{field}>{type(child).__name__}"
                    ] += 1
    return features


def _structure_similarity(source_a: str, source_b: str) -> float:
    try:
        features_a = _structure_features(ast.parse(source_a))
    except SyntaxError:
        features_a = Counter()
    try:
        features_b = _structure_features(ast.parse(source_b))
    except SyntaxError:
        features_b = Counter()
    return _dice_similarity(features_a, features_b)


def compare_two(source_a: str, source_b: str) -> ComparisonResult:
    """Compare two Python programs and return normalized similarity signals."""
    token_score = _token_similarity(source_a, source_b)
    structure_score = _structure_similarity(source_a, source_b)
    final_score = 0.4 * token_score + 0.6 * structure_score

    if final_score >= 0.7:
        verdict = "HIGH - strong similarity; review the pair manually."
    elif final_score >= 0.5:
        verdict = "MEDIUM - notable similarity; review the pair manually."
    else:
        verdict = "LOW - limited similarity signal."

    return {
        "token": token_score,
        "ast": structure_score,
        "final": final_score,
        "verdict": verdict,
    }
