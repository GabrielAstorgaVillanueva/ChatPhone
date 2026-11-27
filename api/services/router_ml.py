"""Router de intenciones con TF-IDF + LogisticRegression y explicabilidad por palabras clave."""

import pathlib
import numpy as np
import joblib
from typing import Optional


ML_DIR = pathlib.Path(__file__).resolve().parent.parent.parent / "ml"


class RouterML:
    """Router de intenciones basado en TF-IDF + LogisticRegression."""

    def __init__(
        self,
        model_path: Optional[str] = None,
        vectorizer_path: Optional[str] = None,
    ):
        _model_path = pathlib.Path(model_path) if model_path else ML_DIR / "router_model.joblib"
        _vectorizer_path = pathlib.Path(vectorizer_path) if vectorizer_path else ML_DIR / "vectorizer.joblib"

        self.model = joblib.load(_model_path)
        # Compatibilidad entre modelos entrenados en sklearn >=1.8 y runtime sklearn 1.6.x
        if not hasattr(self.model, "multi_class"):
            self.model.multi_class = "auto"
        self.vectorizer = joblib.load(_vectorizer_path)
        self.classes: list[str] = list(self.model.classes_)
        self.feature_names: list[str] = self.vectorizer.get_feature_names_out().tolist()

    def predict(self, text: str) -> str:
        """Devuelve la clase predicha para un texto."""
        X = self.vectorizer.transform([text])
        return self.model.predict(X)[0]

    def predict_proba(self, text: str) -> dict[str, float]:
        """Devuelve probabilidades por clase."""
        X = self.vectorizer.transform([text])
        probs = self.model.predict_proba(X)[0]
        return {str(cls): round(float(p), 4) for cls, p in zip(self.classes, probs)}

    def predict_with_explanation(self, text: str) -> dict:
        """Predice la intención y devuelve probabilidades junto a las 3 palabras más influyentes."""
        X = self.vectorizer.transform([text])
        probs = self.model.predict_proba(X)[0]
        predicted_class = self.classes[np.argmax(probs)]

        class_idx = self.classes.index(predicted_class)
        coefs = self.model.coef_[class_idx]
        tfidf_values = X.toarray()[0]
        contributions = tfidf_values * coefs

        top_indices = np.argsort(contributions)[::-1][:3]
        top_keywords = []
        for idx in top_indices:
            if contributions[idx] > 0:
                top_keywords.append({
                    "palabra": self.feature_names[idx],
                    "score": round(float(contributions[idx]), 4),
                })

        # Si hay menos de 3 con contribución positiva, rellenar hasta 3
        if len(top_keywords) < 3:
            remaining = 3 - len(top_keywords)
            existing_words = {kw["palabra"] for kw in top_keywords}
            for idx in np.argsort(np.abs(contributions))[::-1]:
                if self.feature_names[idx] not in existing_words:
                    top_keywords.append({
                        "palabra": self.feature_names[idx],
                        "score": round(float(contributions[idx]), 4),
                    })
                    if len(top_keywords) >= 3:
                        break

        return {
            "clase_predicha": str(predicted_class),
            "probabilidades": {
                str(cls): round(float(p), 4) for cls, p in zip(self.classes, probs)
            },
            "top_keywords": top_keywords,
        }


# Instancia global lazy
_router_instance: Optional[RouterML] = None


def get_router() -> RouterML:
    """Singleton del router ML."""
    global _router_instance
    if _router_instance is None:
        _router_instance = RouterML()
    return _router_instance
