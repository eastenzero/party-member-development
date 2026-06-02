import { ArrowRight, TimerReset } from "lucide-react";
import type { WorkflowNodeMetric } from "@/lib/calculations";
import { cn } from "@/lib/utils";

interface BottleneckNodeListProps {
  nodes: WorkflowNodeMetric[];
  selectedNodeId?: string;
  onSelectNode: (nodeId: string) => void;
}

export function BottleneckNodeList({ nodes, selectedNodeId, onSelectNode }: BottleneckNodeListProps) {
  return (
    <div className="space-y-3">
      {nodes.map((node, index) => (
        <button
          key={node.nodeId}
          className={cn(
            "flex w-full items-center justify-between gap-3 rounded-xl border bg-white px-4 py-3 text-left transition hover:border-red-200 hover:bg-red-50",
            selectedNodeId === node.nodeId ? "border-red-300 bg-red-50" : "border-slate-200",
          )}
          onClick={() => onSelectNode(node.nodeId)}
          type="button"
        >
          <div className="flex min-w-0 items-center gap-3">
            <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-red-100 text-sm font-bold text-red-700">{index + 1}</div>
            <div className="min-w-0">
              <p className="truncate text-sm font-semibold text-slate-950">{node.nodeName}</p>
              <p className="mt-1 text-xs text-slate-500">{node.stageName} / {node.responsibility}</p>
            </div>
          </div>
          <div className="flex shrink-0 items-center gap-3 text-xs text-slate-500">
            <span className="flex items-center gap-1">
              <TimerReset className="h-3.5 w-3.5 text-amber-600" />
              {node.avgOverdueDays} 天
            </span>
            <span className="font-semibold text-red-700">{node.riskTotal} 风险</span>
            <ArrowRight className="h-4 w-4" />
          </div>
        </button>
      ))}
    </div>
  );
}
