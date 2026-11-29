"""Provider boundary for future optional integrations; no network provider is enabled."""
from typing import Protocol
from .engine import copilot

class CopilotProvider(Protocol):
    def answer(self, records:list, options:dict, summary:dict, question:str, product:str|None=None, artifact_store=None) -> dict: ...

class DeterministicProvider:
    def answer(self, records, options, summary, question, product=None, artifact_store=None):
        return {**copilot(records,options,summary,question,product,artifact_store),'provider':'Deterministic analytics; no generative LLM'}

# A future Gemini adapter can implement the protocol after explicit configuration,
# authorization, grounding, and privacy checks. There is no implicit network fallback.
provider: CopilotProvider = DeterministicProvider()
