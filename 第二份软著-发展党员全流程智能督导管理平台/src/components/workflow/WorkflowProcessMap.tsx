import type { WorkflowNodeMetric, WorkflowNodeRiskLevel } from "@/lib/calculations";
import { cn } from "@/lib/utils";

interface WorkflowProcessMapProps {
  metrics: WorkflowNodeMetric[];
  selectedNodeId?: string;
  onSelectNode: (nodeId: string) => void;
  variant?: "dashboard" | "full";
}

const mapWidth = 1040;
const stageXs = [100, 310, 520, 730, 940];
const fullNodeYs = [145, 235, 325, 415, 505];
const dashboardNodeYs = [145, 215, 285, 355, 425];

const riskStyles: Record<WorkflowNodeRiskLevel, string> = {
  empty: "border-stone-200 bg-stone-50 text-stone-500",
  normal: "border-emerald-200 bg-emerald-50 text-emerald-900",
  reminder: "border-red-200 bg-red-50 text-red-900",
  warning: "border-amber-300 bg-amber-50 text-amber-900",
  overdue: "border-red-500 bg-red-100 text-red-950",
};

const riskDotStyles: Record<WorkflowNodeRiskLevel, string> = {
  empty: "bg-stone-300",
  normal: "bg-emerald-500",
  reminder: "bg-red-500",
  warning: "bg-amber-500",
  overdue: "bg-red-700",
};

export function WorkflowProcessMap({ metrics, selectedNodeId, onSelectNode, variant = "dashboard" }: WorkflowProcessMapProps) {
  const sortedMetrics = [...metrics].sort((left, right) => left.nodeOrder - right.nodeOrder);
  const maxCount = Math.max(...sortedMetrics.map((node) => node.count), 1);
  const mapHeight = variant === "full" ? 620 : 500;
  const nodeYs = variant === "full" ? fullNodeYs : dashboardNodeYs;
  const heightClass = variant === "full" ? "h-[650px]" : "h-[500px]";
  const nodeWidth = variant === "full" ? "w-40" : "w-36";
  const nodeMinHeight = variant === "full" ? 94 : 78;

  return (
    <div className="overflow-x-auto rounded-xl border border-red-100 bg-[linear-gradient(180deg,#fff,#fff8f3)] p-4">
      <div className={cn("relative min-w-[1040px]", heightClass)} style={{ width: mapWidth }}>
        <svg aria-hidden className="pointer-events-none absolute inset-0" height={mapHeight} viewBox={`0 0 ${mapWidth} ${mapHeight}`} width={mapWidth}>
          <defs>
            <linearGradient id="workflowLine" x1="0" x2="1" y1="0" y2="0">
              <stop offset="0%" stopColor="#991b1b" stopOpacity="0.62" />
              <stop offset="55%" stopColor="#d97706" stopOpacity="0.46" />
              <stop offset="100%" stopColor="#991b1b" stopOpacity="0.62" />
            </linearGradient>
          </defs>
          {stageXs.map((x, stageIndex) => (
            <g key={`lane-${x}`}>
              <line stroke="#f3d8d1" strokeDasharray="5 7" strokeWidth="2" x1={x} x2={x} y1={variant === "full" ? 86 : 68} y2={variant === "full" ? 552 : 462} />
              {stageIndex < stageXs.length - 1 ? (
                <path
                  d={`M ${x} ${nodeYs[nodeYs.length - 1]} C ${x + 70} ${nodeYs[nodeYs.length - 1] + 42}, ${stageXs[stageIndex + 1] - 70} ${nodeYs[0] - 42}, ${stageXs[stageIndex + 1]} ${nodeYs[0]}`}
                  fill="none"
                  stroke="url(#workflowLine)"
                  strokeLinecap="round"
                  strokeWidth="4"
                />
              ) : null}
            </g>
          ))}
          {sortedMetrics.slice(0, -1).map((node, index) => {
            const current = getNodePoint(node, nodeYs);
            const next = getNodePoint(sortedMetrics[index + 1], nodeYs);
            const strokeWidth = 2 + Math.min(5, (Math.max(node.count, sortedMetrics[index + 1].count) / maxCount) * 5);

            if (current.x !== next.x) {
              return null;
            }

            return (
              <line
                key={`edge-${node.nodeId}`}
                stroke="url(#workflowLine)"
                strokeLinecap="round"
                strokeWidth={strokeWidth}
                x1={current.x}
                x2={next.x}
                y1={current.y}
                y2={next.y}
              />
            );
          })}
        </svg>

        {groupStages(sortedMetrics).map((stage) => (
          <div
            key={stage.stageId}
            className="absolute top-4 w-40 -translate-x-1/2 rounded-xl border border-red-100 bg-white/90 px-3 py-2 text-center shadow-sm"
            style={{ left: stageXs[stage.stageOrder - 1], top: variant === "full" ? 16 : 8 }}
          >
            <p className="text-xs font-semibold text-red-700">第 {stage.stageOrder} 阶段</p>
            <p className="mt-1 text-sm font-bold text-slate-950">{stage.stageName}</p>
            <p className="mt-1 text-xs text-slate-500">{stage.nodes.length} 个节点 / {stage.total} 人</p>
          </div>
        ))}

        {sortedMetrics.map((node) => {
          const point = getNodePoint(node, nodeYs);
          const selected = selectedNodeId === node.nodeId;

          return (
            <button
              key={node.nodeId}
              className={cn(
                "absolute flex -translate-x-1/2 -translate-y-1/2 flex-col rounded-2xl border px-3 py-2 text-left shadow-sm transition hover:-translate-y-[52%] hover:shadow-dashboard",
                nodeWidth,
                riskStyles[node.riskLevel],
                selected ? "ring-4 ring-red-200" : "",
              )}
              onClick={() => onSelectNode(node.nodeId)}
              style={{ left: point.x, top: point.y, minHeight: nodeMinHeight + Math.min(12, (node.count / maxCount) * 12) }}
              type="button"
            >
              <div className="flex items-start justify-between gap-2">
                <span className="text-[11px] font-semibold text-slate-500">#{String(node.nodeOrder).padStart(2, "0")}</span>
                <span className={cn("h-2.5 w-2.5 rounded-full", riskDotStyles[node.riskLevel])} />
              </div>
              <span className={cn("mt-1 line-clamp-2 text-sm font-bold leading-5", variant === "full" ? "min-h-9" : "min-h-7")}>{node.nodeName}</span>
              <div className="mt-2 flex items-center justify-between text-xs">
                <span>{node.count} 人停留</span>
                {node.riskTotal > 0 ? <span className="rounded-full bg-white/80 px-2 py-0.5 font-semibold text-red-700">{node.riskTotal} 风险</span> : null}
              </div>
              <div className="mt-2 h-1.5 overflow-hidden rounded-full bg-white/70">
                <div
                  className={cn("h-full rounded-full", node.riskLevel === "normal" ? "bg-emerald-500" : node.riskLevel === "warning" ? "bg-amber-500" : "bg-red-700")}
                  style={{ width: `${Math.max(8, node.riskIntensity * 100)}%` }}
                />
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );
}

function getNodePoint(node: WorkflowNodeMetric, nodeYs: number[]) {
  return {
    x: stageXs[node.stageOrder - 1],
    y: nodeYs[(node.nodeOrder - 1) % 5],
  };
}

function groupStages(metrics: WorkflowNodeMetric[]) {
  return Array.from(new Set(metrics.map((node) => node.stageId))).map((stageId) => {
    const nodes = metrics.filter((node) => node.stageId === stageId);
    const first = nodes[0];

    return {
      stageId,
      stageName: first.stageName,
      stageOrder: first.stageOrder,
      nodes,
      total: nodes.reduce((sum, node) => sum + node.count, 0),
    };
  });
}
