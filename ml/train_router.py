"""Entrena el clasificador TF-IDF + LogisticRegression y guarda el modelo y sus métricas."""

import json
import pathlib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score,
)
import joblib
import csv

ML_DIR = pathlib.Path(__file__).parent
DATASET_PATH = ML_DIR / "dataset_telco_cl.csv"
MODEL_PATH = ML_DIR / "router_model.joblib"
VECTORIZER_PATH = ML_DIR / "vectorizer.joblib"
METRICS_PATH = ML_DIR / "ml_metrics.json"

RANDOM_STATE = 42
TEST_SIZE = 0.2


def load_dataset() -> tuple[list[str], list[str]]:
    texts, labels = [], []
    with open(DATASET_PATH, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            texts.append(row["texto_consulta"])
            labels.append(row["clase_intencion"])
    return texts, labels


def train():
    print("📊 Cargando dataset...")
    texts, labels = load_dataset()
    print(f"   Total de muestras: {len(texts)}")

    # Split estratificado
    X_train, X_test, y_train, y_test = train_test_split(
        texts, labels,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=labels,
    )
    print(f"   Train: {len(X_train)} | Test: {len(X_test)}")

    # Vectorización TF-IDF
    print("🔤 Ajustando TF-IDF vectorizer...")
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=3000,
        strip_accents="unicode",
        lowercase=True,
        sublinear_tf=True,
    )
    X_train_tfidf = vectorizer.fit_transform(X_train)
    X_test_tfidf = vectorizer.transform(X_test)

    # Entrenamiento
    print("🧠 Entrenando LogisticRegression...")
    model = LogisticRegression(
        C=1.0,
        max_iter=500,
        random_state=RANDOM_STATE,
        solver="lbfgs",
    )
    model.fit(X_train_tfidf, y_train)

    # Predicción
    y_pred = model.predict(X_test_tfidf)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"✅ Accuracy: {accuracy:.4f}")

    # Reporte de clasificación
    report = classification_report(
        y_test, y_pred,
        output_dict=True,
        zero_division=0,
    )

    # Matriz de confusión
    classes = sorted(set(labels))
    cm = confusion_matrix(y_test, y_pred, labels=classes)

    # Compilar métricas
    metrics = {
        "accuracy": round(accuracy, 4),
        "classification_report": {},
        "confusion_matrix": {
            "labels": classes,
            "matrix": cm.tolist(),
        },
        "train_size": len(X_train),
        "test_size": len(X_test),
        "total_samples": len(texts),
        "model_params": {
            "vectorizer": "TfidfVectorizer(ngram_range=(1,2), max_features=3000)",
            "classifier": "LogisticRegression(C=1.0, max_iter=500)",
            "test_size": TEST_SIZE,
            "random_state": RANDOM_STATE,
        },
    }

    # Métricas por clase
    for cls in classes:
        if cls in report:
            metrics["classification_report"][cls] = {
                "precision": round(report[cls]["precision"], 4),
                "recall": round(report[cls]["recall"], 4),
                "f1-score": round(report[cls]["f1-score"], 4),
                "support": int(report[cls]["support"]),
            }

    # Métricas globales
    for avg_type in ["macro avg", "weighted avg"]:
        if avg_type in report:
            metrics["classification_report"][avg_type] = {
                "precision": round(report[avg_type]["precision"], 4),
                "recall": round(report[avg_type]["recall"], 4),
                "f1-score": round(report[avg_type]["f1-score"], 4),
                "support": int(report[avg_type]["support"]),
            }

    # Guardar artefactos
    joblib.dump(model, MODEL_PATH)
    print(f"💾 Modelo guardado: {MODEL_PATH}")

    joblib.dump(vectorizer, VECTORIZER_PATH)
    print(f"💾 Vectorizer guardado: {VECTORIZER_PATH}")

    with open(METRICS_PATH, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)
    print(f"📋 Métricas exportadas: {METRICS_PATH}")

    # Imprimir reporte
    print("\n" + "=" * 60)
    print("REPORTE DE CLASIFICACIÓN")
    print("=" * 60)
    print(classification_report(y_test, y_pred, zero_division=0))
    print("Matriz de Confusión:")
    print(f"Clases: {classes}")
    for i, row in enumerate(cm):
        print(f"  {classes[i]:20s} → {row.tolist()}")

    return model, vectorizer, metrics


if __name__ == "__main__":
    train()
