import json
from pathlib import Path
from typing import Optional

from app.config import settings


class FallbackService:
    def __init__(self):
        self._index: Optional[dict] = None

    def load(self, data_dir: Optional[Path] = None) -> None:
        d = data_dir or settings.DATA_DIR
        path = d / "evidence_index.json"
        if path.exists():
            self._index = json.loads(path.read_text())
        else:
            self._index = {"candidate_summaries": {}, "arrondissement_summaries": {}}

    def _ensure_loaded(self):
        if self._index is None:
            self.load()

    def get_candidate_explanation_local(self, candidate_id: str) -> dict:
        self._ensure_loaded()
        summaries = self._index.get("candidate_summaries", {})
        return summaries.get(candidate_id, {
            "summary_fr": "Aucune information disponible.",
            "key_measures": [],
            "sources": [],
        })

    def get_arrondissement_explanation_local(self, arr_id: str) -> dict:
        self._ensure_loaded()
        summaries = self._index.get("arrondissement_summaries", {})
        return summaries.get(arr_id, {
            "summary_fr": "Aucune information disponible.",
            "risk_profile": "unknown",
        })

    def get_arrondissement_summary_local(self, arr_id: str) -> dict:
        self._ensure_loaded()
        return self._index.get("arrondissement_summaries", {}).get(arr_id, {})

    def get_all_arrondissement_summaries_local(self) -> dict:
        self._ensure_loaded()
        return self._index.get("arrondissement_summaries", {})


fallback_service = FallbackService()
