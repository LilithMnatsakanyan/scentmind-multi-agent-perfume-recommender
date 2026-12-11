"""
LLM Agent — Ollama (local, անվճար) կամ template fallback
Ollama-ն local-ում աշխատող LLM է — տեղադրելու համար՝
  1. ollama.com → download
  2. terminal-ում: ollama pull llama3.2
  3. Ollama-ն պետք է աշխատի (tray-ում պիտի երևա)

Եթե Ollama չկա — ավտոմատ անցնում է template բնութագրերի
"""

import urllib.request
import urllib.error
import json


OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3.2"  # կամ "mistral", "phi3" եթե ուրիշ ներբեռնել ես


def _ollama_available() -> bool:
    """Ստուգել՝ Ollama-ն աշխատո՞ւմ է"""
    try:
        req = urllib.request.urlopen("http://localhost:11434/", timeout=2)
        return True
    except Exception:
        return False


def _ollama_generate(prompt: str) -> str:
    """Ollama API-ին հարցում ուղարկել"""
    payload = json.dumps({
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.7, "num_predict": 120}
    }).encode("utf-8")

    req = urllib.request.Request(
        OLLAMA_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data.get("response", "").strip()


class LLMAgent:
    """
    LLM Agent — Ollama (local) կամ template fallback
    """

    def __init__(self):
        self.use_ollama = _ollama_available()
        if self.use_ollama:
            print(f"[LLMAgent] Ollama found — using {OLLAMA_MODEL}")
        else:
            print("[LLMAgent] Ollama not running — using template descriptions")

    def describe_perfumes(self, perfumes: list, user_profile: dict) -> list:
        """Ամեն օծանելիքի համար բնութագիր գեներացնել"""
        primary_family = user_profile.get("primary_family", "floral")
        enriched = []
        for perfume in perfumes:
            description = self._generate_description(perfume, primary_family)
            perfume_copy = dict(perfume)
            perfume_copy["description"] = description
            enriched.append(perfume_copy)
        return enriched

    def _generate_description(self, perfume: dict, user_family: str) -> str:
        """Մեկ օծանելիքի բնութագիր"""
        if not self.use_ollama:
            return self._template_description(perfume)

        name = perfume.get("name", "Unknown")
        brand = perfume.get("brand", "")
        notes = perfume.get("notes", [])
        notes_str = ", ".join(notes[:6]) if notes else "various notes"

        prompt = (
            f'Describe the perfume "{name}" by {brand} in exactly 2 sentences. '
            f'Key notes: {notes_str}. Scent family: {user_family}. '
            f'Be poetic and vivid. Mention the opening and the mood it creates. '
            f'Write only the description, nothing else.'
        )

        try:
            return _ollama_generate(prompt)
        except Exception as e:
            print(f"[LLMAgent] Ollama error for {name}: {e}")
            return self._template_description(perfume)

    def generate_overall_summary(self, user_profile: dict, perfumes: list) -> str:
        """Ամբողջ recommendation-ի summary"""
        family = user_profile.get("primary_family", "floral")
        description = user_profile.get("description", "")
        names = [p.get("name", "") for p in perfumes[:3]]

        if not self.use_ollama:
            return self._template_summary(family, description, names)

        prompt = (
            f"A user loves {family} scents ({description}). "
            f"We recommend: {', '.join(names)}. "
            f"Write 2 warm, encouraging sentences explaining why these suit their personality. "
            f"Write only the sentences, nothing else."
        )

        try:
            return _ollama_generate(prompt)
        except Exception as e:
            print(f"[LLMAgent] Summary error: {e}")
            return self._template_summary(family, description, names)

    # ── Template fallback-ներ (Ollama-ի բացակայության դեպքում) ──

    def _template_description(self, perfume: dict) -> str:
        name = perfume.get("name", "This perfume")
        notes = perfume.get("notes", [])
        if len(notes) >= 3:
            opening = notes[0].capitalize()
            heart = notes[1].capitalize()
            base = notes[2].capitalize()
            return (f"{name} opens with bright {opening}, evolving into a heart of {heart}. "
                    f"The base of {base} leaves a warm, lasting impression on the skin.")
        elif notes:
            return (f"{name} is a refined composition built around {notes[0]}. "
                    f"Elegant and distinctive, it suits those with a cultivated taste.")
        else:
            return (f"{name} is a carefully crafted fragrance with a unique character. "
                    f"A sophisticated choice for any occasion.")

    def _template_summary(self, family: str, description: str, names: list) -> str:
        names_str = ", ".join(names) if names else "these fragrances"
        return (f"Your {family} scent personality — {description.lower()} — "
                f"is beautifully captured in our selection. "
                f"{names_str} were chosen to perfectly match your unique preferences.")

