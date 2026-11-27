"""Anonimizador de datos personales (RUT, teléfono y correo) para cumplir Ley 19.628."""

import re
from dataclasses import dataclass, field


@dataclass
class AnonymizationResult:
    original: str
    anonymized: str
    replacements: list[dict] = field(default_factory=list)

    @property
    def has_pii(self) -> bool:
        return len(self.replacements) > 0


class Anonymizer:
    # Exige guion en el RUT para no confundirlo con celulares de 9 dígitos
    _RUT_PATTERN = re.compile(
        r'\b(?:\d{1,2}\.?\d{3}\.?\d{3}-[\dkK])\b',
        re.IGNORECASE,
    )

    _PHONE_PATTERN = re.compile(
        r'(?:(?:\+?56\s?)?(?:0?9\s?\d{4}\s?\d{4})|(?:\+?56\s?)?(?:0?[2-9]\d?\s?\d{4}\s?\d{4}))',
        re.IGNORECASE,
    )

    _EMAIL_PATTERN = re.compile(
        r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}',
        re.IGNORECASE,
    )

    def anonymize(self, text: str) -> AnonymizationResult:
        """Reemplaza correos, RUTs y teléfonos por etiquetas genéricas."""
        replacements: list[dict] = []
        result = text

        # Primero correos para que el @ o dígitos no interfieran con otros patrones
        for match in self._EMAIL_PATTERN.finditer(result):
            replacements.append({
                "tipo": "EMAIL",
                "valor_original": match.group(),
                "posicion": match.span(),
            })
        result = self._EMAIL_PATTERN.sub("<EMAIL>", result)

        for match in self._RUT_PATTERN.finditer(result):
            candidate = match.group().replace(".", "").replace("-", "")
            if len(candidate) >= 8:
                replacements.append({
                    "tipo": "RUT",
                    "valor_original": match.group(),
                    "posicion": match.span(),
                })

        def _replace_rut(m: re.Match) -> str:
            candidate = m.group().replace(".", "").replace("-", "")
            return "<RUT>" if len(candidate) >= 8 else m.group()

        result = self._RUT_PATTERN.sub(_replace_rut, result)

        for match in self._PHONE_PATTERN.finditer(result):
            replacements.append({
                "tipo": "TELEFONO",
                "valor_original": match.group(),
                "posicion": match.span(),
            })
        result = self._PHONE_PATTERN.sub("<TELEFONO>", result)

        return AnonymizationResult(
            original=text,
            anonymized=result,
            replacements=replacements,
        )


_anonymizer_instance: Anonymizer | None = None


def get_anonymizer() -> Anonymizer:
    global _anonymizer_instance
    if _anonymizer_instance is None:
        _anonymizer_instance = Anonymizer()
    return _anonymizer_instance
