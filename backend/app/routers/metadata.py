from fastapi import APIRouter
from app.models.api_models import (
    MetadataResponse,
    CandidateMetadata,
    LifestyleMetadata,
    ArrondissementMetadata,
    FormulaMetadata,
)
from app.services.seed_loader import seed_loader

router = APIRouter()


@router.get("/metadata", response_model=MetadataResponse)
async def get_metadata():
    candidates = [
        CandidateMetadata(
            candidate_id=c.candidate_id,
            name=c.name,
            party=c.party,
            party_short=c.party_short,
            campaign_url=c.campaign_url,
            primary_press_url=c.primary_press_url,
            color_hex=c.color_hex,
            policy_multiplier_overall=c.policy_multiplier_overall,
            notes=c.notes,
        )
        for c in seed_loader.get_all_candidates()
    ]

    lifestyles = [
        LifestyleMetadata(
            lifestyle_id=ls.lifestyle_id,
            label_en=ls.label_en,
            label_fr=ls.label_fr,
            outings_per_year=ls.outings_per_year,
            exposure_multiplier=ls.exposure_multiplier,
            peak_hours=ls.peak_hours,
            description_fr=ls.description_fr,
        )
        for ls in seed_loader.get_all_lifestyles()
    ]

    arrondissements = [
        ArrondissementMetadata(
            arrondissement_id=a.arrondissement_id,
            number=a.number,
            name_fr=a.name_fr,
            area_km2=a.area_km2,
            label_short=a.label_short,
        )
        for a in seed_loader.get_all_arrondissements()
    ]

    formula_metadata = FormulaMetadata(
        base_rate=0.02,
        risk_thresholds={
            "faible": 5.0,
            "modéré": 15.0,
            "élevé": 30.0,
            "très élevé": float("inf"),
        },
        factor_descriptions={
            "F": "Densité alimentaire (restaurants, cafés, boulangeries)",
            "R": "Pression observée (plaintes rats, déchets et salubrité par km²)",
            "H": "Habitat et abris (part d'espaces verts)",
            "S": "Connectivité égouts (proxy APUR/OSM)",
            "M": "Connectivité métro (stations/km²)",
            "X": "Perturbation chantiers (sites actifs/km²)",
            "E": "Exposition (profil de vie)",
            "C": "Politique candidate (multiplicateur agrégé sur 7 sujets)",
        },
    )

    return MetadataResponse(
        candidates=candidates,
        lifestyles=lifestyles,
        arrondissements=arrondissements,
        formula_metadata=formula_metadata,
    )
