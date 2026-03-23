import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useSimulationState } from "../hooks/useSimulationState";
import RetroLayout from "../components/RetroLayout";
import RetroButton from "../components/RetroButton";
import ShareModal from "../components/ShareModal";
import type { CandidateMetadata } from "../types";

const IMAGE_MAP: Record<string, string> = {
  emmanuel_gregoire: "sprite_4.png",
  rachida_dati: "dati_128.png",
  pierre_yves_bournazel: "pierre_pix.png",
  sophia_chikirou: "sophia_pix.png",
  thierry_mariani: "thiery_128.png",
  sarah_knafo: "sarah_pix.png",
};

const LIFESTYLE_ICON_MAP: Record<string, string> = {
  commuter: "computer.png",
  resident_active: "resident_actif.png",
  night_owl: "night_owl.png",
  homebody: "homebody.png",
};

const LIFESTYLE_EMOJI: Record<string, string> = {
  tourist: "🧳",
  commuter: "🚇",
  resident_active: "🏃",
  night_owl: "🦉",
  homebody: "🏠",
};

const BAR_CONFIG = [
  { key: "F" as const, label: "Buffet à rats", color: "#0033aa" },
  { key: "R" as const, label: "Alerte crado", color: "#b060b0" },
  { key: "H" as const, label: "Planques vertes", color: "#0033aa" },
  { key: "S" as const, label: "Autoroutes d'égout", color: "#b060b0" },
  { key: "M" as const, label: "Métro des rats", color: "#0033aa" },
  { key: "X" as const, label: "Chantiers chaos", color: "#b060b0" },
  { key: "C" as const, label: "Poigne municipale", color: "#0033aa" },
] as const;

function HealthBar({
  label,
  value,
  color,
}: {
  label: string;
  value: number;
  color: string;
}) {
  const width = Math.max(0, Math.min(100, ((value - 0.6) / (1.4 - 0.6)) * 100));
  return (
    <div className="flex items-center gap-2 mb-1">
      <span className="text-[7px] sm:text-[8px] text-gray-300 w-10 sm:w-12 text-right shrink-0 leading-tight">
        {label}
      </span>
      <div
        className="flex-1 h-3 bg-sf-black border border-gray-600"
        style={{ borderWidth: "2px" }}
      >
        <div
          className="h-full"
          style={{
            width: `${width}%`,
            backgroundColor: color,
            imageRendering: "pixelated",
          }}
        />
      </div>
      <span className="text-[9px] text-gray-500 w-8 shrink-0">
        {value.toFixed(2)}
      </span>
    </div>
  );
}

function CandidatePortrait({ candidate }: { candidate: CandidateMetadata }) {
  const img = IMAGE_MAP[candidate.candidate_id] ?? "sprite_4.png";
  return (
    <div className="flex flex-col items-center gap-2">
      <img
        src={`/candidates/${img}`}
        alt={candidate.name}
        className="w-20 h-20 sm:w-24 sm:h-24 object-cover border-3 border-sf-blue"
        style={{ imageRendering: "pixelated" }}
      />
      <div className="text-center">
        <div className="font-pixel text-[9px] sm:text-[10px] text-sf-yellow leading-relaxed">
          {candidate.name}
        </div>
        <div className="text-[10px] sm:text-xs text-gray-400 mt-1">
          {candidate.party}
        </div>
      </div>
    </div>
  );
}

export default function ResultCardPage() {
  const {
    metadata,
    simulationResult,
    candidateId,
    arrondissementId,
    lifestyleId,
    reset,
  } = useSimulationState();
  const navigate = useNavigate();
  const [shareOpen, setShareOpen] = useState(false);
  const [iconError, setIconError] = useState(false);
  const cardRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!simulationResult) navigate("/", { replace: true });
  }, [simulationResult, navigate]);

  if (!simulationResult || !metadata) return null;

  const candidate = metadata.candidates.find(
    (c) => c.candidate_id === candidateId,
  );
  const arrondissement = metadata.arrondissements.find(
    (a) => a.arrondissement_id === arrondissementId,
  );
  const lifestyle = metadata.lifestyles.find(
    (l) => l.lifestyle_id === lifestyleId,
  );

  if (!candidate || !arrondissement || !lifestyle) return null;

  const breakdown = simulationResult.formula_breakdown;
  const outingsPerWeek = Math.round(lifestyle.outings_per_year / 52);

  return (
    <RetroLayout>
      <div className="w-full max-w-lg">
        {/* Title */}
        <div className="font-pixel text-[9px] sm:text-[11px] text-sf-yellow text-center mb-4 leading-relaxed">
          Combien de Rats Selon Mon Candidat à la Mairie
        </div>

        {/* Main 2×2 Card */}
        <div ref={cardRef} className="border-3 border-sf-blue bg-sf-deepblue">
          <div className="grid grid-cols-2">
            {/* Top-left: Mon Candidat */}
            <div className="border-b-3 border-r-3 border-sf-blue p-3 sm:p-4">
              <div className="font-pixel text-[7px] sm:text-[8px] text-sf-gold text-center mb-3">
                Mon Candidat
              </div>
              <CandidatePortrait candidate={candidate} />
            </div>

            {/* Top-right: Score de Rats */}
            <div className="border-b-3 border-sf-blue p-3 sm:p-4 flex flex-col items-center">
              <div className="font-pixel text-[7px] sm:text-[8px] text-sf-gold text-center mb-3">
                Score de Rats
              </div>
              <div className="flex-1 flex flex-col items-center justify-center">
                <div className="flex items-center gap-2 mb-2">
                  <div className="font-pixel text-4xl sm:text-5xl text-sf-yellow leading-none">
                    {Math.round(simulationResult.annual_rat_encounters)}
                  </div>
                  <img
                    src="/rat-icon.png"
                    alt="rat"
                    className="w-16 h-16 object-contain"
                    style={{ imageRendering: "pixelated" }}
                  />
                </div>
                <div className="text-[10px] sm:text-xs text-gray-400 text-center leading-snug">
                  rencontres de rats
                  <br />
                  par an
                </div>
              </div>
            </div>

            {/* Bottom-left: Mon Profil */}
            <div className="border-r-3 border-sf-blue p-3 sm:p-4">
              <div className="font-pixel text-[7px] sm:text-[8px] text-sf-gold text-center mb-3">
                Mon Profil
              </div>
              <div className="flex flex-col items-center gap-2">
                {!iconError ? (
                  <img
                    src={`/lifestyles/${LIFESTYLE_ICON_MAP[lifestyleId!]}`}
                    alt={lifestyle.label_fr}
                    className="w-16 h-16 sm:w-20 sm:h-20 object-contain"
                    style={{ imageRendering: "pixelated" }}
                    onError={() => setIconError(true)}
                  />
                ) : (
                  <span className="text-4xl sm:text-5xl">
                    {(lifestyleId && LIFESTYLE_EMOJI[lifestyleId]) ?? "🐀"}
                  </span>
                )}
                <div className="text-center">
                  <div className="font-pixel text-[8px] sm:text-[9px] text-sf-yellow leading-relaxed">
                    {lifestyle.label_fr}
                  </div>
                  <div className="text-[10px] text-gray-400 mt-1">
                    {outingsPerWeek} sorties/semaine
                  </div>
                  <div className="text-[10px] text-gray-400 mt-0.5">
                    {arrondissement.name_fr}
                  </div>
                </div>
              </div>
            </div>

            {/* Bottom-right: Profil Ratatologique */}
            <div className="p-3 sm:p-4">
              <div className="font-pixel text-[7px] sm:text-[8px] text-sf-gold text-center mb-3">
                Profil Ratatologique
              </div>
              <div className="space-y-0.5">
                {BAR_CONFIG.map(({ key, label, color }) => (
                  <HealthBar
                    key={key}
                    label={label}
                    value={breakdown[key]}
                    color={color}
                  />
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Buttons */}
        <div className="mt-6">
          <RetroButton
            variant="secondary"
            onClick={() => {
              reset();
              navigate("/");
            }}
            className="w-full"
          >
            Lancer une autre simulation
          </RetroButton>
        </div>

        <div className="flex gap-3 mt-4">
          <RetroButton
            variant="secondary"
            onClick={() => navigate("/graphe")}
            className="flex-1"
          >
            Voir le calcul
          </RetroButton>
          <RetroButton onClick={() => setShareOpen(true)} className="flex-1">
            Partager
          </RetroButton>
        </div>

        <div className="mt-4 text-[9px] leading-relaxed text-gray-500 text-center px-2">
          Ce projet citoyen non officiel n'est affilié à aucun parti politique
          ni candidat. Les données présentées sont indicatives et non
          scientifiques.
        </div>
      </div>

      <ShareModal
        isOpen={shareOpen}
        onClose={() => setShareOpen(false)}
        shareSlug={simulationResult.share_slug}
        cardRef={cardRef}
      />
    </RetroLayout>
  );
}
