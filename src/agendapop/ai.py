"""Recurso opcional: pede à OpenAI o link de reunião quando as regras não acharam."""
from __future__ import annotations

import hashlib
import html
import json
import logging
from dataclasses import replace
from pathlib import Path

from .links import platform_of
from .models import Event

log = logging.getLogger(__name__)

PROMPT = (
    "Você recebe o local e a descrição de um evento de agenda. Se houver um link para entrar "
    "numa reunião online (videochamada), responda só com JSON {\"url\": \"<link exato>\"}. "
    "Se não houver, responda {\"url\": null}. Não invente links."
)


class LinkAI:
    def __init__(self, api_key: str, model: str, cache_path: Path, client=None):
        self.model = model
        self.cache_path = Path(cache_path)
        self._client = client
        self._api_key = api_key
        try:
            self._cache: dict = json.loads(self.cache_path.read_text(encoding="utf-8"))
        except (FileNotFoundError, ValueError):
            self._cache = {}

    def _get_client(self):
        if self._client is None:
            from openai import OpenAI

            self._client = OpenAI(api_key=self._api_key, timeout=10, max_retries=0)
        return self._client

    def _ask(self, text: str) -> str | None:
        resp = self._get_client().chat.completions.create(
            model=self.model,
            messages=[{"role": "system", "content": PROMPT}, {"role": "user", "content": text[:4000]}],
            response_format={"type": "json_object"},
            temperature=0,
        )
        url = json.loads(resp.choices[0].message.content or "{}").get("url")
        if isinstance(url, str) and url.startswith("http") and url in text:
            return url
        return None

    def enrich(self, events: list[Event]) -> list[Event]:
        out, dirty = [], False
        for e in events:
            text = html.unescape(f"{e.location}\n{e.description}")
            if e.meeting_url or "http" not in text:
                out.append(e)
                continue
            ck = f"{e.uid}:{hashlib.sha1(text.encode()).hexdigest()}"
            if ck in self._cache:
                url = self._cache[ck]
            else:
                try:
                    url = self._ask(text)
                except Exception as exc:  # sem rede, sem crédito, chave errada…
                    log.info("OpenAI indisponível: %s", exc)
                    out.append(e)
                    continue
                self._cache[ck] = url
                dirty = True
            out.append(replace(e, meeting_url=url, platform=platform_of(url) or "Videochamada") if url else e)
        if dirty:
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            self.cache_path.write_text(json.dumps(self._cache), encoding="utf-8")
        return out
