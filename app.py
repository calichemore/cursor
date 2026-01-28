from __future__ import annotations

import re
from dataclasses import dataclass
from difflib import SequenceMatcher
from typing import Dict, List

from flask import Flask, render_template, request


app = Flask(__name__)

WORD_RE = re.compile(r"[\wáéíóúüñÁÉÍÓÚÜÑ'-]+", re.UNICODE)
SENTENCE_RE = re.compile(r"[^.!?]+[.!?]?", re.UNICODE)


@dataclass
class EssayMetrics:
    word_count: int
    sentence_count: int
    avg_sentence_length: float
    unique_words: int
    type_token_ratio: float


@dataclass
class AnalysisResult:
    similarity: float
    change_ratio: float
    significant_change: bool
    improvements: List[str]
    metrics_first: EssayMetrics
    metrics_second: EssayMetrics


def tokenize_words(text: str) -> List[str]:
    return [match.group(0).lower() for match in WORD_RE.finditer(text)]


def split_sentences(text: str) -> List[str]:
    return [sentence.strip() for sentence in SENTENCE_RE.findall(text) if sentence.strip()]


def compute_metrics(text: str) -> EssayMetrics:
    words = tokenize_words(text)
    sentences = split_sentences(text)
    word_count = len(words)
    sentence_count = max(len(sentences), 1)
    avg_sentence_length = word_count / sentence_count
    unique_words = len(set(words))
    type_token_ratio = unique_words / word_count if word_count else 0.0
    return EssayMetrics(
        word_count=word_count,
        sentence_count=len(sentences),
        avg_sentence_length=avg_sentence_length,
        unique_words=unique_words,
        type_token_ratio=type_token_ratio,
    )


def compute_similarity(text_a: str, text_b: str) -> float:
    normalized_a = " ".join(tokenize_words(text_a))
    normalized_b = " ".join(tokenize_words(text_b))
    return SequenceMatcher(None, normalized_a, normalized_b).ratio()


def analyze_improvements(first: EssayMetrics, second: EssayMetrics) -> List[str]:
    improvements: List[str] = []

    if second.word_count > first.word_count:
        improvements.append("Mayor extensión: la segunda entrega tiene más palabras.")
    elif second.word_count < first.word_count:
        improvements.append("Menor extensión: la segunda entrega es más breve.")

    if second.type_token_ratio > first.type_token_ratio:
        improvements.append("Mejor diversidad léxica (más vocabulario distinto).")
    elif second.type_token_ratio < first.type_token_ratio:
        improvements.append("Menor diversidad léxica (más repetición de palabras).")

    if second.avg_sentence_length > first.avg_sentence_length + 1:
        improvements.append("Oraciones más elaboradas (mayor longitud promedio).")
    elif second.avg_sentence_length + 1 < first.avg_sentence_length:
        improvements.append("Oraciones más cortas (mayor concisión).")

    if not improvements:
        improvements.append("Cambios menores: los indicadores son muy similares.")

    return improvements


def analyze_texts(first_text: str, second_text: str) -> AnalysisResult:
    metrics_first = compute_metrics(first_text)
    metrics_second = compute_metrics(second_text)
    similarity = compute_similarity(first_text, second_text)
    change_ratio = 1 - similarity
    significant_change = change_ratio >= 0.2
    improvements = analyze_improvements(metrics_first, metrics_second)

    return AnalysisResult(
        similarity=similarity,
        change_ratio=change_ratio,
        significant_change=significant_change,
        improvements=improvements,
        metrics_first=metrics_first,
        metrics_second=metrics_second,
    )


def build_metric_rows(metrics: EssayMetrics) -> Dict[str, str]:
    return {
        "Palabras": f"{metrics.word_count}",
        "Oraciones": f"{metrics.sentence_count}",
        "Promedio palabras/oración": f"{metrics.avg_sentence_length:.1f}",
        "Vocabulario único": f"{metrics.unique_words}",
        "Diversidad léxica": f"{metrics.type_token_ratio:.2f}",
    }


@app.route("/", methods=["GET", "POST"])
def index():
    analysis = None
    first_text = ""
    second_text = ""

    if request.method == "POST":
        first_text = request.form.get("first_text", "")
        second_text = request.form.get("second_text", "")
        analysis = analyze_texts(first_text, second_text)

    return render_template(
        "index.html",
        analysis=analysis,
        first_text=first_text,
        second_text=second_text,
        build_metric_rows=build_metric_rows,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
