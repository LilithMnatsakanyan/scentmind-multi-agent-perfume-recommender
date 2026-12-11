"""
Orchestrator — Բոլոր 3 agent-ների կոորդինատոր
Հոսք:
1. Expert Agent — ընտրությունների վերլուծություն → profile
2. ML Agent — profile-ի հիման վրա top-5 → perfumes
3. LLM Agent — perfumes-ի բնութագրում → final result
"""

from agents.expert_agent import ExpertAgent
from agents.ml_agent import MLAgent
from agents.llm_agent import LLMAgent


class Orchestrator:

    def __init__(self):
        print("[Orchestrator] Initializing agents...")
        self.expert = ExpertAgent()
        self.ml = MLAgent()
        self.llm = LLMAgent()
        print("[Orchestrator] All agents ready.")

    def get_quiz_scents(self):
        """Հարցաշարի հոտերը UI-ի համար"""
        return self.expert.get_quiz_scents()

    def run(self, chosen_scent_names: list) -> dict:
        """
        Ամբողջ pipeline-ի գործարկում
        
        Args:
            chosen_scent_names: օգտատիրոջ ընտրությունները
        
        Returns:
            dict: {
                "profile": {...},          ← Expert Agent
                "expert_text": "...",      ← Expert Agent
                "perfumes": [...],         ← ML + LLM Agents
                "summary": "..."           ← LLM Agent
            }
        """
        print(f"\n[Orchestrator] User chose: {chosen_scent_names}")

        # Step 1 — Expert Agent
        print("[Orchestrator] Step 1: Expert Agent analyzing...")
        profile = self.expert.analyze_choices(chosen_scent_names)
        expert_text = self.expert.get_expert_recommendation_text(profile)
        print(f"[Orchestrator] Profile: {profile['primary_family']}")

        # Step 2 — ML Agent
        print("[Orchestrator] Step 2: ML Agent finding perfumes...")
        raw_perfumes = self.ml.recommend(profile, top_n=5)
        print(f"[Orchestrator] Found {len(raw_perfumes)} perfumes")

        # Step 3 — LLM Agent
        print("[Orchestrator] Step 3: LLM Agent generating descriptions...")
        enriched_perfumes = self.llm.describe_perfumes(raw_perfumes, profile)
        summary = self.llm.generate_overall_summary(profile, enriched_perfumes)

        result = {
            "profile": profile,
            "expert_text": expert_text,
            "perfumes": enriched_perfumes,
            "summary": summary,
            "chosen": chosen_scent_names
        }

        print("[Orchestrator] Pipeline complete!\n")
        return result
