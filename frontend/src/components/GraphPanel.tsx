import { useEffect, useRef, useState, useCallback } from "react";
import ForceGraph2D from "react-force-graph-2d";
import { fetchSubgraph } from "../api/client";
import { useIsMobile } from "../hooks/useIsMobile";
import type { SubgraphResponse, GraphNode } from "../types";

interface Props {
  entityIds?: string[];
  depth?: number;
  onNodeClick?: (node: GraphNode) => void;
  onNodeHover?: (node: GraphNode | null) => void;
}

const NODE_TYPE_ALIASES: Record<string, string> = {
  EspacesVerts: "Espaces verts",
  Egouts: "Égouts",
};

const NODE_COLORS: Record<string, string> = {
  Candidat: "#cc0000",
  SujetPolitique: "#0033aa",
  MesurePolitique: "#7c3aed",
  FacteurSimulation: "#059669",
  Arrondissement: "#ffd700",
  Restaurants: "#ff6600",
  Plaintes: "#cc0000",
  "Espaces verts": "#22c55e",
  "Égouts": "#0f766e",
  Stations: "#06b6d4",
  Chantiers: "#e6b800",
  unknown: "#6b7280",
};

interface ForceNode {
  id: string;
  label: string;
  nodeType: string;
  originalNode: GraphNode;
  x?: number;
  y?: number;
}

interface ForceLink {
  source: string;
  target: string;
  relation: string;
}

interface ForceGraphData {
  nodes: ForceNode[];
  links: ForceLink[];
}

function truncate(s: string, max: number) {
  return s.length > max ? s.slice(0, max) + "…" : s;
}

export default function GraphPanel({
  entityIds = [],
  depth = 1,
  onNodeClick,
  onNodeHover,
}: Props) {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const fgRef = useRef<any>();
  const [graphData, setGraphData] = useState<ForceGraphData | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [hoveredId, setHoveredId] = useState<string | null>(null);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [hoveredNode, setHoveredNode] = useState<GraphNode | null>(null);
  const [pinnedNode, setPinnedNode] = useState<GraphNode | null>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const graphWrapperRef = useRef<HTMLDivElement>(null);
  const isMobile = useIsMobile();
  const [dimensions, setDimensions] = useState(() => ({
    width: Math.min(window.innerWidth - 32, 600),
    height:
      window.innerWidth < 768 ? 450 : Math.min(window.innerHeight * 0.8, 800),
  }));

  useEffect(() => {
    setLoading(true);
    fetchSubgraph(entityIds, depth)
      .then((data: SubgraphResponse) => {
        const nodes: ForceNode[] = data.nodes.map((n) => ({
          id: n.id,
          label: n.label,
          nodeType: NODE_TYPE_ALIASES[n.node_type] ?? n.node_type,
          originalNode: n,
        }));
        const links: ForceLink[] = data.edges.map((e) => ({
          source: e.source,
          target: e.target,
          relation: e.relation,
        }));
        setGraphData({ nodes, links });
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [entityIds.join(","), depth]);

  useEffect(() => {
    if (!graphData || !fgRef.current) return;
    fgRef.current.d3Force("charge")?.strength(isMobile ? -60 : -120);
    fgRef.current.d3Force("link")?.distance(isMobile ? 50 : 80);
    fgRef.current.d3ReheatSimulation();
  }, [graphData, isMobile]);

  // Responsive width & height
  useEffect(() => {
    if (!graphWrapperRef.current) return;
    let timer: ReturnType<typeof setTimeout>;
    const observer = new ResizeObserver((entries) => {
      clearTimeout(timer);
      timer = setTimeout(() => {
        const { width, height } = entries[0].contentRect;
        if (width > 0 && height > 0) setDimensions({ width, height });
      }, 150);
    });
    observer.observe(graphWrapperRef.current);
    return () => {
      clearTimeout(timer);
      observer.disconnect();
    };
  }, []);

  const handleHover = useCallback(
    (node: ForceNode | null) => {
      setHoveredId(node?.id ?? null);
      setHoveredNode(node?.originalNode ?? null);
      onNodeHover?.(node?.originalNode ?? null);
    },
    [onNodeHover],
  );

  const handleClick = useCallback(
    (node: ForceNode) => {
      setSelectedId(node.id);
      setPinnedNode(node.originalNode);
      onNodeClick?.(node.originalNode);
    },
    [onNodeClick],
  );

  const paintNode = useCallback(
    (node: ForceNode, ctx: CanvasRenderingContext2D) => {
      const x = node.x ?? 0;
      const y = node.y ?? 0;
      const r = 6;
      const color = NODE_COLORS[node.nodeType] ?? NODE_COLORS.unknown;
      const isHighlighted = node.id === hoveredId || node.id === selectedId;

      // Highlight ring
      if (isHighlighted) {
        ctx.beginPath();
        ctx.arc(x, y, r + 3, 0, 2 * Math.PI);
        ctx.fillStyle = "rgba(255, 215, 0, 0.3)";
        ctx.fill();
        ctx.strokeStyle = "#ffd700";
        ctx.lineWidth = 1.5;
        ctx.stroke();
      }

      // Node circle
      ctx.beginPath();
      ctx.arc(x, y, r, 0, 2 * Math.PI);
      ctx.fillStyle = color;
      ctx.fill();

      // Label
      const label = truncate(node.label, 20);
      ctx.font = "10px sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "top";
      ctx.fillStyle = "#d1d5db";
      ctx.fillText(label, x, y + r + 2);
    },
    [hoveredId, selectedId],
  );

  const pointerAreaRadius = isMobile ? 14 : 8;

  if (loading) {
    return (
      <div className="border-3 border-sf-blue bg-sf-deepblue rounded-sm h-96 flex items-center justify-center">
        <div className="text-sf-yellow font-pixel text-[10px] pulse-sf">
          Chargement du graphe…
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="border-3 border-sf-red bg-sf-black rounded-sm h-48 flex items-center justify-center">
        <div className="text-sf-red text-sm">{error}</div>
      </div>
    );
  }

  const graphHeight = isMobile ? 450 : Math.min(window.innerHeight * 0.8, 800);

  return (
    <div className="border-3 border-sf-blue bg-sf-black rounded-sm overflow-hidden">
      <div className="px-4 py-2 border-b-3 border-sf-blue flex items-center justify-between">
        <span className="font-pixel text-[8px] text-sf-yellow">
          Graphe de connaissances
        </span>
        {graphData && (
          <span className="text-[10px] text-gray-500">
            {graphData.nodes.length} nœuds · {graphData.links.length} liens
          </span>
        )}
      </div>

      <div
        ref={containerRef}
        className="flex flex-col md:flex-row w-full"
        style={{ height: isMobile ? "auto" : `${graphHeight}px` }}
      >
        {/* Graph canvas */}
        <div
          ref={graphWrapperRef}
          className="relative flex-[5] min-w-0 overflow-hidden"
          style={{
            background: "#0a0a0a",
            height: isMobile ? `${graphHeight}px` : "100%",
            minHeight: isMobile ? `${graphHeight}px` : undefined,
          }}
        >
          {graphData && (
            <ForceGraph2D
              ref={fgRef}
              graphData={graphData}
              nodeCanvasObject={paintNode}
              nodePointerAreaPaint={(
                node: ForceNode,
                color: string,
                ctx: CanvasRenderingContext2D,
              ) => {
                const x = node.x ?? 0;
                const y = node.y ?? 0;
                ctx.beginPath();
                ctx.arc(x, y, pointerAreaRadius, 0, 2 * Math.PI);
                ctx.fillStyle = color;
                ctx.fill();
              }}
              onNodeHover={handleHover}
              onNodeClick={handleClick}
              linkColor={() => "#0033aa"}
              linkDirectionalArrowLength={4}
              linkDirectionalArrowColor={() => "#0033aa"}
              linkLabel="relation"
              linkCanvasObjectMode={() => "after"}
              linkCanvasObject={(link: any, ctx: CanvasRenderingContext2D) => {
                const start = link.source;
                const end = link.target;
                if (start.x == null || end.x == null) return;
                const mx = (start.x + end.x) / 2;
                const my = (start.y + end.y) / 2;
                ctx.font = "8px sans-serif";
                ctx.textAlign = "center";
                ctx.textBaseline = "middle";
                ctx.fillStyle = "rgba(180,180,255,0.85)";
                ctx.fillText(link.relation, mx, my);
              }}
              backgroundColor="#0a0a0a"
              width={dimensions.width}
              height={dimensions.height}
              d3AlphaDecay={0.01}
              d3VelocityDecay={0.2}
              cooldownTicks={300}
              onEngineStop={() => fgRef.current?.zoomToFit(400, 80)}
            />
          )}
        </div>

        {/* Info panel */}
        <div
          className="w-full md:flex-[2] md:flex-shrink-0 border-t md:border-t-0 md:border-l border-sf-blue overflow-y-auto overflow-x-hidden max-h-[300px] md:max-h-none min-w-0"
          style={{
            background: "rgba(0,0,20,0.92)",
            padding: "16px",
          }}
        >
          <div className="font-pixel text-[8px] text-sf-yellow mb-3">
            Informations
            {pinnedNode && (
              <button
                onClick={() => setPinnedNode(null)}
                className="ml-2 text-gray-500 hover:text-sf-red text-[8px] font-pixel"
              >
                [x]
              </button>
            )}
          </div>

          {(() => {
            const displayNode = pinnedNode ?? hoveredNode;
            if (!displayNode) {
              return (
                <div className="text-xs text-gray-600 italic">
                  {isMobile
                    ? "Touchez un nœud pour voir ses détails"
                    : "Survolez un nœud pour voir ses détails"}
                </div>
              );
            }
            return (
              <div className="space-y-2">
                <div className="flex items-center gap-2 min-w-0">
                  <div
                    className="w-3 h-3 rounded-full flex-shrink-0"
                    style={{
                      backgroundColor:
                        NODE_COLORS[displayNode.node_type] ??
                        NODE_COLORS.unknown,
                    }}
                  />
                  <span className="font-pixel text-[9px] text-white break-all min-w-0">
                    {displayNode.label}
                  </span>
                </div>

                <div className="text-xs text-gray-400 break-words">
                  Type: {displayNode.node_type}
                </div>

                {pinnedNode && (
                  <div className="text-[10px] text-sf-yellow">Épinglé</div>
                )}

                <div className="border-t border-sf-blue/30 pt-2 space-y-1">
                  {Object.entries(displayNode.properties).map(([k, v]) => (
                    <div key={k} className="text-xs min-w-0 break-words">
                      <span className="text-gray-500 break-all">{k}:</span>{" "}
                      <span className="text-gray-300 break-all">
                        {String(v)}
                      </span>
                    </div>
                  ))}
                  {Object.keys(displayNode.properties).length === 0 && (
                    <div className="text-xs text-gray-600 italic">
                      Aucune propriété
                    </div>
                  )}
                </div>
              </div>
            );
          })()}
        </div>
      </div>

      <div className="px-4 py-2 border-t-3 border-sf-blue flex flex-wrap gap-2 md:gap-3">
        {Object.entries(NODE_COLORS)
          .filter(([k]) => k !== "unknown")
          .map(([type, color]) => (
            <div
              key={type}
              className="flex items-center gap-1.5 text-[8px] md:text-[10px] text-gray-400"
            >
              <div
                className="w-3 h-3 rounded-sm"
                style={{ backgroundColor: color }}
              />
              <span>{type}</span>
            </div>
          ))}
      </div>
    </div>
  );
}
