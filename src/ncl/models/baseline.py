# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
A0: Baselines lineales y reglas lingüísticas.
- TF-IDF (palabras + caracteres n-grams)
- Regresión Logística / Linear SVM / Naive Bayes
- Reglas lingüísticas acotadas para español
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import json
import re
import pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.calibration import CalibratedClassifierCV
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, f1_score
import numpy as np

from ncl.core.schema import NCLInput, NCLOutput, UtteranceAnalysis, CommunicativeAct, Polarity, ModalityType, EvidenceSpan, Decision, DialogueUpdate
from ncl.data.loaders import UtteranceExample


@dataclass
class BaselineConfig:
    """Configuración del baseline."""
    tfidf_word_ngram_range: Tuple[int, int] = (1, 2)
    tfidf_char_ngram_range: Tuple[int, int] = (3, 5)
    tfidf_max_features: int = 10000
    tfidf_min_df: int = 2
    classifier: str = "logreg"  # "logreg", "svm", "nb"
    calibrate: bool = True
    confidence_threshold: float = 0.7


# --- Reglas lingüísticas acotadas para español ---

NEGATION_PATTERNS = [
    r"\bno\b",
    r"\bni\b",
    r"\bnadie\b",
    r"\bnada\b",
    r"\bnunca\b",
    r"\btampoco\b",
    r"\bning[uú]n\b",
    r"\bninguna\b",
]

CONDITION_PATTERNS = [
    r"(?<!no\s[sS][eé]\s)(?<!preguntarme\s)(?<!pregunto\s)(?<!saber\s)\bsi\b(?!\s*te\s+gusta)",  # "si" condicional (no "sí", ni "no sé si", ni "me pregunto si")
    r"\baunque\b",
    r"\ba\s+pesar\s+de\b",
    r"\bsiempre\s+que\b",
    r"\ba\s+menos\s+que\b",
    r"\bsalvo\s+que\b",
    r"\bcon\s+tal\s+de\b",
    r"\bexcepto\s+si\b",
    r"\bsolo\s+si\b",
    r"\ben\s+caso\s+de\b",
]

TEMPORAL_PATTERNS = [
    r"\bcuando\b",
    r"\bmientras\b",
    r"\bantes\s+de\b",
    r"\bdespu[eé]s\s+de\b",
    r"\bhasta\s+que\b",
    r"\bdesde\s+que\b",
    r"\ben\s+cuanto\b",
    r"\bma[nñ]ana\b",
    r"\bahora\b",
    r"\bhoy\b",
    r"\bayer\b",
]

MODALITY_OBLIGATION = [r"\bdebe[rs]?\b", r"\btengo\s+que\b", r"\bhay\s+que\b", r"\bes\s+obligatorio\b"]
MODALITY_PERMISSION = [r"\bpuede[s]?\b", r"\bpuedo\b", r"\bme\s+dejas\b", r"\bestá\s+permitido\b"]
MODALITY_ABILITY = [r"\bpuedo\b", r"(?<!\bno\s)\bs[ée]\b", r"\bsaber\b"]
MODALITY_DESIRE = [r"\bquiero\b", r"\bme\s+gustar[íi]a\b", r"\bdesear[íi]a\b"]
MODALITY_CERTAINTY = [r"\bseguro\b", r"\bclaro\s+que\s+s[íi]\b", r"\bpor\s+supuesto\b"]
MODALITY_DOUBT = [r"\bquiz[áa]s\b", r"\btal\s+vez\b", r"\bno\s+s[ée]\b", r"\bpuede\s+ser\b"]

QUESTION_PATTERNS = [
    r"^\s*[¿?]",
    r"\bqu[eé]\b.*\?",
    r"\bc[uó]al\b.*\?",
    r"\bc[uó]mo\b.*\?",
    r"\bd[oó]nde\b.*\?",
    r"\bcu[aá]ndo\b.*\?",
    r"\bpor\s+qu[eé]\b.*\?",
]

IMPERATIVE_PATTERNS = [
    r"^\s*(?P<verb>haz(?:lo|la|me)?|ve|ven|di(?:me|lo)?|pon(?:lo|la)?|deja(?:lo|la)?|cancela(?:lo|la)?|"
    r"env[ií]a(?:lo|la|me)?|manda(?:lo|la|me)?|abre|cierra|borra(?:lo|la)?|crea|guarda(?:lo|la)?|"
    r"busca|muestra(?:me)?|explica(?:me)?|repite(?:lo)?|confirma(?:lo)?|espera|sigue|det[eé]n)\b",
]

LITOTES_PATTERNS = [
    r"\bno\s+(?:est[áa]|es)\s+(?:mal|malo|mala|dif[íi]cil|imposible)\b",
    r"\bnada\s+mal\b",
]

CONTRAST_MARKERS_PATTERNS = [
    r"\bpero\b",
    r"\baunque\b",
    r"\bsin\s+embargo\b",
    r"\ba\s+pesar\s+de\b",
]

COURTESY_PATTERNS = [
    r"\bpor\s+favor\b",
    r"\bgracias\b",
    r"\bpodr[íi]as?\b",
    r"\bme\s+gustar[íi]a\b",
]


def compile_patterns(patterns: List[str]) -> List[re.Pattern]:
    """Compila lista de patrones regex con flags."""
    return [re.compile(p, re.IGNORECASE) for p in patterns]


NEGATION_REGEX = compile_patterns(NEGATION_PATTERNS)
CONDITION_REGEX = compile_patterns(CONDITION_PATTERNS)
TEMPORAL_REGEX = compile_patterns(TEMPORAL_PATTERNS)
OBLIGATION_REGEX = compile_patterns(MODALITY_OBLIGATION)
PERMISSION_REGEX = compile_patterns(MODALITY_PERMISSION)
ABILITY_REGEX = compile_patterns(MODALITY_ABILITY)
DESIRE_REGEX = compile_patterns(MODALITY_DESIRE)
CERTAINTY_REGEX = compile_patterns(MODALITY_CERTAINTY)
DOUBT_REGEX = compile_patterns(MODALITY_DOUBT)
QUESTION_REGEX = compile_patterns(QUESTION_PATTERNS)
IMPERATIVE_REGEX = compile_patterns(IMPERATIVE_PATTERNS)
COURTESY_REGEX = compile_patterns(COURTESY_PATTERNS)
LITOTES_REGEX = compile_patterns(LITOTES_PATTERNS)
CONTRAST_MARKERS_REGEX = compile_patterns(CONTRAST_MARKERS_PATTERNS)


def detect_negation(text: str) -> Tuple[bool, List[EvidenceSpan]]:
    """Detecta negación en el texto."""
    evidence = []
    for pattern in NEGATION_REGEX:
        for match in pattern.finditer(text):
            evidence.append(EvidenceSpan(
                text=match.group(),
                role="negación",
                start_char=match.start(),
                end_char=match.end(),
                confidence=0.9
            ))
    return len(evidence) > 0, evidence


def detect_temporal(text: str) -> Tuple[bool, List[EvidenceSpan], List[str]]:
    """Detecta marcadores temporales separados de condiciones lógicas."""
    evidence = []
    markers = []
    for pattern in TEMPORAL_REGEX:
        for match in pattern.finditer(text):
            evidence.append(EvidenceSpan(
                text=match.group(),
                role="temporal",
                start_char=match.start(),
                end_char=match.end(),
                confidence=0.85
            ))
            markers.append(match.group())
    return len(evidence) > 0, evidence, markers


def detect_condition(text: str) -> Tuple[bool, List[EvidenceSpan], List[str]]:
    """Detecta condiciones y extrae el texto de la condición."""
    evidence = []
    conditions = []
    for pattern in CONDITION_REGEX:
        for match in pattern.finditer(text):
            evidence.append(EvidenceSpan(
                text=match.group(),
                role="condición",
                start_char=match.start(),
                end_char=match.end(),
                confidence=0.85
            ))
            # Extraer cláusula condicional (simplificado)
            start = match.start()
            end = min(len(text), match.end() + 50)
            clause = text[start:end].split(".")[0].split(",")[0].strip()
            if clause:
                conditions.append(clause)
    return len(evidence) > 0, evidence, conditions


# Mapeo de etiquetas españolas a ModalityType enum
MODALITY_MAP = {
    "obligación": ModalityType.OBLIGATION,
    "permiso": ModalityType.PERMISSION,
    "habilidad": ModalityType.ABILITY,
    "deseo": ModalityType.DESIRE,
    "certeza": ModalityType.CERTAINTY,
    "duda": ModalityType.DOUBT,
    "condicional": ModalityType.CONDITIONAL,
    "posibilidad": ModalityType.POSSIBILITY,
}


def detect_modality(text: str) -> Tuple[List[str], List[EvidenceSpan]]:
    """Detecta modalidades: obligación, permiso, habilidad, deseo, certeza, duda."""
    modalities = []
    evidence = []

    checks = [
        ("obligación", OBLIGATION_REGEX),
        ("permiso", PERMISSION_REGEX),
        ("habilidad", ABILITY_REGEX),
        ("deseo", DESIRE_REGEX),
        ("certeza", CERTAINTY_REGEX),
        ("duda", DOUBT_REGEX),
    ]

    for label, patterns in checks:
        for pattern in patterns:
            for match in pattern.finditer(text):
                if label not in modalities:
                    modalities.append(label)
                evidence.append(EvidenceSpan(
                    text=match.group(),
                    role=f"modalidad_{label}",
                    start_char=match.start(),
                    end_char=match.end(),
                    confidence=0.8
                ))
    return modalities, evidence


def detect_question(text: str) -> Tuple[bool, List[EvidenceSpan]]:
    """Detecta si es una pregunta."""
    evidence = []
    is_question = False

    # Signos de interrogación
    if "?" in text or "¿" in text:
        is_question = True
        for i, ch in enumerate(text):
            if ch in "¿?":
                evidence.append(EvidenceSpan(
                    text=ch,
                    role="signo_interrogación",
                    start_char=i,
                    end_char=i+1,
                    confidence=1.0
                ))

    # Patrones léxicos
    for pattern in QUESTION_REGEX:
        if pattern.search(text):
            is_question = True
            for match in pattern.finditer(text):
                evidence.append(EvidenceSpan(
                    text=match.group(),
                    role="palabra_interrogativa",
                    start_char=match.start(),
                    end_char=match.end(),
                    confidence=0.9
                ))

    return is_question, evidence


def detect_imperative(text: str) -> Tuple[bool, List[EvidenceSpan]]:
    """Detecta imperativos (órdenes/peticiones directas) preservando offsets originales."""
    evidence = []
    for pattern in IMPERATIVE_REGEX:
        match = pattern.search(text)
        if match:
            start, end = match.span("verb") if "verb" in match.groupdict() else match.span()
            evidence.append(EvidenceSpan(
                text=text[start:end],
                role="imperativo",
                start_char=start,
                end_char=end,
                confidence=0.7
            ))
    return len(evidence) > 0, evidence


def detect_courtesy(text: str) -> Tuple[bool, List[EvidenceSpan]]:
    """Detecta marcadores de cortesía."""
    evidence = []
    for pattern in COURTESY_REGEX:
        for match in pattern.finditer(text):
            evidence.append(EvidenceSpan(
                text=match.group(),
                role="cortesía",
                start_char=match.start(),
                end_char=match.end(),
                confidence=0.85
            ))
    return len(evidence) > 0, evidence


def rule_based_analysis(text: str) -> Dict[str, Any]:
    """Análisis completo basado en reglas."""
    has_neg, neg_ev = detect_negation(text)
    has_cond, cond_ev, conditions = detect_condition(text)
    has_temp, temp_ev, temporal = detect_temporal(text)
    modalities, mod_ev = detect_modality(text)
    is_q, q_ev = detect_question(text)
    is_imp, imp_ev = detect_imperative(text)
    has_courtesy, cour_ev = detect_courtesy(text)

    all_evidence = neg_ev + cond_ev + temp_ev + mod_ev + q_ev + imp_ev + cour_ev

    # Determinar acto comunicativo
    acts = []
    if is_q:
        acts.append(CommunicativeAct.QUESTION)
    elif is_imp:
        acts.append(CommunicativeAct.ORDER)
    elif has_courtesy and ("deseo" in modalities or "permiso" in modalities):
        acts.append(CommunicativeAct.REQUEST)
    else:
        acts.append(CommunicativeAct.INFORM)

    # Polaridad sensible a lítote, contraste y preguntas indirectas
    has_litotes = any(p.search(text) for p in LITOTES_REGEX)
    has_contrast = any(p.search(text) for p in CONTRAST_MARKERS_REGEX)
    if has_litotes:
        polarity = Polarity.POSITIVE
    elif has_neg and has_contrast:
        polarity = Polarity.MIXED
    elif has_neg and is_q:
        polarity = Polarity.NEUTRAL
    elif has_neg:
        polarity = Polarity.NEGATIVE
    elif modalities and "duda" in modalities:
        polarity = Polarity.MIXED
    else:
        polarity = Polarity.POSITIVE

    return {
        "acts": acts,
        "polarity": polarity,
        "modality": [MODALITY_MAP.get(m, ModalityType.CONDITIONAL) for m in modalities] if modalities else [],
        "conditions": conditions,
        "temporal": temporal,
        "evidence": all_evidence,
        "has_negation": has_neg,
        "has_condition": has_cond,
        "has_temporal": has_temp,
        "is_question": is_q,
        "is_imperative": is_imp,
        "has_courtesy": has_courtesy,
    }


# --- Modelo TF-IDF + Clasificador ---

class TFIDFBaseline:
    """Baseline TF-IDF + clasificador lineal."""

    def __init__(self, config: BaselineConfig = None):
        self.config = config or BaselineConfig()
        self.pipeline: Optional[Pipeline] = None
        self.label_encoder: Dict[str, int] = {}
        self.labels: List[str] = []
        self.is_fitted = False

    def _build_pipeline(self, n_samples: int = 0, n_classes: int = 0) -> Pipeline:
        """Construye pipeline TF-IDF + clasificador."""
        from sklearn.pipeline import FeatureUnion

        word_tfidf = TfidfVectorizer(
            analyzer="word",
            ngram_range=self.config.tfidf_word_ngram_range,
            max_features=self.config.tfidf_max_features,
            min_df=self.config.tfidf_min_df,
            sublinear_tf=True,
        )
        char_tfidf = TfidfVectorizer(
            analyzer="char_wb",
            ngram_range=self.config.tfidf_char_ngram_range,
            max_features=self.config.tfidf_max_features // 2,
            min_df=self.config.tfidf_min_df,
            sublinear_tf=True,
        )

        features = FeatureUnion([
            ("word", word_tfidf),
            ("char", char_tfidf),
        ])

        # Clasificador
        if self.config.classifier == "logreg":
            clf = LogisticRegression(
                max_iter=1000,
                C=1.0,
                class_weight="balanced",
                random_state=42,
            )
        elif self.config.classifier == "svm":
            clf = LinearSVC(
                C=1.0,
                class_weight="balanced",
                random_state=42,
                max_iter=5000,
                dual="auto",
            )
        elif self.config.classifier == "nb":
            clf = MultinomialNB(alpha=0.1)
        else:
            raise ValueError(f"Clasificador desconocido: {self.config.classifier}")

        # Calibración opcional: solo si hay suficientes muestras por clase (>=3 para 3-fold CV)
        # Regla práctica: al menos 3 * cv_folds muestras por clase
        min_samples_per_class_for_calibration = 9  # 3 folds * 3 min
        can_calibrate = (
            self.config.calibrate 
            and self.config.classifier in ("logreg", "svm")
            and n_samples >= min_samples_per_class_for_calibration * n_classes
        )

        if can_calibrate:
            clf = CalibratedClassifierCV(clf, cv=3, method="sigmoid")

        return Pipeline([
            ("features", features),
            ("clf", clf),
        ])

    def fit(self, examples: List[UtteranceExample], label_key: str = "intent") -> "TFIDFBaseline":
        """Entrena el modelo."""
        texts = [ex.text for ex in examples]
        labels = [getattr(ex, label_key) for ex in examples]

        # Encoder de etiquetas
        self.labels = sorted(set(labels))
        self.label_encoder = {label: i for i, label in enumerate(self.labels)}
        y = [self.label_encoder[label] for label in labels]

        n_samples = len(texts)
        n_classes = len(self.labels)

        self.pipeline = self._build_pipeline(n_samples=n_samples, n_classes=n_classes)
        self.pipeline.fit(texts, y)
        self.is_fitted = True
        return self

    def predict(self, texts: List[str]) -> List[Dict[str, Any]]:
        """Predice intenciones con confianza."""
        if not self.is_fitted:
            raise RuntimeError("Modelo no entrenado. Llama a fit() primero.")

        preds = self.pipeline.predict(texts)

        # Intentar obtener probabilidades
        has_proba = hasattr(self.pipeline.named_steps["clf"], "predict_proba")
        if has_proba:
            probs = self.pipeline.predict_proba(texts)
        else:
            # Para SVM sin calibración, usar decision_function
            try:
                decisions = np.asarray(self.pipeline.decision_function(texts))
                if decisions.ndim == 1:
                    decisions = np.column_stack([-decisions, decisions])
                # Convertir a pseudo-probabilidades via softmax
                from scipy.special import softmax
                probs = softmax(decisions, axis=1)
            except AttributeError:
                # Fallback: confianza uniforme
                probs = np.ones((len(texts), len(self.labels))) / len(self.labels)

        results = []
        for i, text in enumerate(texts):
            pred_idx = preds[i]
            pred_label = self.labels[pred_idx]
            confidence = float(probs[i, pred_idx])

            # Top-3 alternativas
            top3_idx = np.argsort(probs[i])[::-1][:3]
            alternatives = [
                {"label": self.labels[idx], "confidence": float(probs[i, idx])}
                for idx in top3_idx
            ]

            results.append({
                "label": pred_label,
                "confidence": confidence,
                "alternatives": alternatives,
            })
        return results

    def predict_single(self, text: str) -> Dict[str, Any]:
        return self.predict([text])[0]

    def save(self, path: Path):
        """Guarda modelo serializado."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("wb") as f:
            pickle.dump({
                "pipeline": self.pipeline,
                "labels": self.labels,
                "label_encoder": self.label_encoder,
                "config": self.config,
                "is_fitted": self.is_fitted,
            }, f)

    @classmethod
    def load(cls, path: Path) -> "TFIDFBaseline":
        """Carga modelo serializado."""
        with path.open("rb") as f:
            data = pickle.load(f)
        model = cls(data["config"])
        model.pipeline = data["pipeline"]
        model.labels = data["labels"]
        model.label_encoder = data["label_encoder"]
        model.is_fitted = data["is_fitted"]
        return model


# --- Pipeline híbrido: Reglas + TF-IDF ---

class HybridBaseline:
    """
    Pipeline híbrido: reglas primero (alta confianza), luego TF-IDF.
    """

    def __init__(self, tfidf_config: BaselineConfig = None, rule_threshold: float = 0.9):
        self.tfidf = TFIDFBaseline(tfidf_config)
        self.rule_threshold = rule_threshold
        self.is_fitted = False

    def fit(self, examples: List[UtteranceExample], label_key: str = "intent") -> "HybridBaseline":
        self.tfidf.fit(examples, label_key)
        self.is_fitted = True
        return self

    def analyze(self, text: str) -> Dict[str, Any]:
        """Análisis completo: reglas + ML."""
        # 1. Reglas lingüísticas
        rule_result = rule_based_analysis(text)

        # 2. ML (si entrenado)
        ml_result = None
        if self.is_fitted:
            ml_result = self.tfidf.predict_single(text)

        # 3. Combinar: si reglas dan alta confianza, usar reglas
        # En implementación real, comparar confianzas calibradas
        return {
            "text": text,
            "rules": rule_result,
            "ml": ml_result,
            "combined": self._combine(rule_result, ml_result),
        }

    def _combine(self, rules: Dict, ml: Optional[Dict]) -> Dict[str, Any]:
        """Combina resultados de reglas y ML."""
        # Por ahora: reglas para actos/polaridad/modalidad, ML para intención
        return {
            "acts": rules.get("acts", []),
            "polarity": rules.get("polarity", Polarity.UNKNOWN),
            "modality": rules.get("modality", []),
            "conditions": rules.get("conditions", []),
            "intent": ml.get("label") if ml else None,
            "intent_confidence": ml.get("confidence") if ml else 0.0,
            "intent_alternatives": ml.get("alternatives", []) if ml else [],
            "evidence": rules.get("evidence", []),
        }


def train_baseline_experiment(examples: List[UtteranceExample],
                              output_dir: Path,
                              label_key: str = "intent",
                              config: BaselineConfig = None) -> Dict[str, Any]:
    """
    Entrena baseline y evalúa en split holdout.
    """
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import classification_report, confusion_matrix
    from collections import Counter

    # Split - sin estratificación si hay pocas muestras por clase
    labels = [getattr(e, label_key) for e in examples]
    label_counts = Counter(labels)
    min_count = min(label_counts.values())
    use_stratify = min_count >= 2

    if use_stratify:
        train_ex, test_ex = train_test_split(examples, test_size=0.2, random_state=42, stratify=labels)
    else:
        train_ex, test_ex = train_test_split(examples, test_size=0.2, random_state=42)

    # Entrenar
    model = TFIDFBaseline(config)
    model.fit(train_ex, label_key)

    # Evaluar
    test_texts = [ex.text for ex in test_ex]
    test_labels = [getattr(ex, label_key) for ex in test_ex]
    preds = model.predict(test_texts)
    pred_labels = [p["label"] for p in preds]

    report = classification_report(test_labels, pred_labels, output_dict=True, zero_division=0)
    macro_f1 = report["macro avg"]["f1-score"]

    # Guardar
    output_dir.mkdir(parents=True, exist_ok=True)
    model.save(output_dir / "tfidf_baseline.pkl")

    with (output_dir / "metrics.json").open("w") as f:
        json.dump({
            "macro_f1": macro_f1,
            "classification_report": report,
            "config": config.__dict__ if config else {},
            "n_train": len(train_ex),
            "n_test": len(test_ex),
        }, f, indent=2)

    return {
        "model": model,
        "macro_f1": macro_f1,
        "report": report,
    }