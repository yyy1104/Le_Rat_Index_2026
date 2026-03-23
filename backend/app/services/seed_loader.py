import json
from pathlib import Path
from typing import Optional
from functools import lru_cache

from app.models.seed_models import (
    ArrondissementSeed,
    DistrictFactorSeed,
    LifestyleProfileSeed,
    CandidateSeed,
    PolicyTopicSeed,
    CandidatePolicyMeasureSeed,
    CandidateTopicScoreSeed,
)
from app.config import settings


class SeedLoader:
    def __init__(self):
        self._arrondissements: dict[str, ArrondissementSeed] = {}
        self._district_factors: dict[str, list[DistrictFactorSeed]] = {}
        self._lifestyles: dict[str, LifestyleProfileSeed] = {}
        self._candidates: dict[str, CandidateSeed] = {}
        self._topics: dict[str, PolicyTopicSeed] = {}
        self._measures: dict[str, list[CandidatePolicyMeasureSeed]] = {}
        self._topic_scores: dict[str, dict[str, CandidateTopicScoreSeed]] = {}
        self._loaded = False

    def load(self, data_dir: Optional[Path] = None) -> None:
        d = data_dir or settings.DATA_DIR
        self._arrondissements.clear()
        self._district_factors.clear()
        self._lifestyles.clear()
        self._candidates.clear()
        self._topics.clear()
        self._measures.clear()
        self._topic_scores.clear()

        # Arrondissements
        raw = json.loads((d / "arrondissements_seed.json").read_text())
        for item in raw:
            obj = ArrondissementSeed(**item)
            self._arrondissements[obj.arrondissement_id] = obj

        # District factors — keyed by arrondissement_id
        raw = json.loads((d / "district_factors_seed.json").read_text())
        for item in raw:
            obj = DistrictFactorSeed(**item)
            self._district_factors.setdefault(obj.arrondissement_id, []).append(obj)

        # Lifestyles
        raw = json.loads((d / "lifestyles_seed.json").read_text())
        for item in raw:
            obj = LifestyleProfileSeed(**item)
            self._lifestyles[obj.lifestyle_id] = obj

        # Candidates
        raw = json.loads((d / "candidates_seed.json").read_text())
        for item in raw:
            obj = CandidateSeed(**item)
            self._candidates[obj.candidate_id] = obj

        # Topics
        raw = json.loads((d / "policy_topics_seed.json").read_text())
        for item in raw:
            obj = PolicyTopicSeed(**item)
            self._topics[obj.topic_id] = obj

        # Measures — keyed by candidate_id
        raw = json.loads((d / "candidate_policy_measures_seed.json").read_text())
        for item in raw:
            obj = CandidatePolicyMeasureSeed(**item)
            self._measures.setdefault(obj.candidate_id, []).append(obj)

        # Topic scores — keyed by candidate_id then topic_id
        raw = json.loads((d / "candidate_topic_scores_seed.json").read_text())
        for item in raw:
            obj = CandidateTopicScoreSeed(**item)
            self._topic_scores.setdefault(obj.candidate_id, {})[obj.topic_id] = obj

        self._loaded = True

    def _check_loaded(self):
        if not self._loaded:
            raise RuntimeError("SeedLoader.load() must be called before accessing data")

    def get_arrondissement(self, arr_id: str) -> Optional[ArrondissementSeed]:
        self._check_loaded()
        return self._arrondissements.get(arr_id)

    def get_all_arrondissements(self) -> list[ArrondissementSeed]:
        self._check_loaded()
        return sorted(self._arrondissements.values(), key=lambda a: a.number)

    def get_factors(self, arr_id: str) -> list[DistrictFactorSeed]:
        self._check_loaded()
        return self._district_factors.get(arr_id, [])

    def get_lifestyle(self, lifestyle_id: str) -> Optional[LifestyleProfileSeed]:
        self._check_loaded()
        return self._lifestyles.get(lifestyle_id)

    def get_all_lifestyles(self) -> list[LifestyleProfileSeed]:
        self._check_loaded()
        return list(self._lifestyles.values())

    def get_candidate(self, candidate_id: str) -> Optional[CandidateSeed]:
        self._check_loaded()
        return self._candidates.get(candidate_id)

    def get_all_candidates(self) -> list[CandidateSeed]:
        self._check_loaded()
        return list(self._candidates.values())

    def get_topic(self, topic_id: str) -> Optional[PolicyTopicSeed]:
        self._check_loaded()
        return self._topics.get(topic_id)

    def get_all_topics(self) -> list[PolicyTopicSeed]:
        self._check_loaded()
        return list(self._topics.values())

    def get_measures_for_candidate(self, candidate_id: str) -> list[CandidatePolicyMeasureSeed]:
        self._check_loaded()
        return self._measures.get(candidate_id, [])

    def get_topic_score(
        self, candidate_id: str, topic_id: str
    ) -> Optional[CandidateTopicScoreSeed]:
        self._check_loaded()
        return self._topic_scores.get(candidate_id, {}).get(topic_id)

    def get_all_topic_scores_for_candidate(
        self, candidate_id: str
    ) -> list[CandidateTopicScoreSeed]:
        self._check_loaded()
        return list(self._topic_scores.get(candidate_id, {}).values())


seed_loader = SeedLoader()
