"""Model yönlendirici arayüzü. Asıl (öğrenilmiş) yönlendirici sonra eklenecek; burada protokol ve iki basit örnek var.

İstemci açıkça bir model adı verdiyse ona uyulur; "auto" / "sayzek-auto" ya da boş ise yönlendirici seçer.
"""
from typing import Protocol

AUTO = {"", "auto", "sayzek-auto"}


class Router(Protocol):
    name: str

    def choose(self, body: dict) -> str: ...


class FixedRouter:
    def __init__(self, model: str):
        self.model, self.name = model, "sabit"

    def choose(self, body: dict) -> str:
        m = body.get("model") or ""
        return self.model if m in AUTO else m


class RuleRouter:
    """Örnek kural: kısa ve kod içermeyen istekler küçük modele, diğerleri büyük modele."""

    def __init__(self, small: str, large: str, max_chars: int = 400):
        self.small, self.large, self.max_chars, self.name = small, large, max_chars, "kural"

    def choose(self, body: dict) -> str:
        m = body.get("model") or ""
        if m not in AUTO:
            return m
        text = " ".join(str(x.get("content") or "") for x in body.get("messages") or [])
        long_or_code = len(text) > self.max_chars or "```" in text or "def " in text
        return self.large if long_or_code else self.small
