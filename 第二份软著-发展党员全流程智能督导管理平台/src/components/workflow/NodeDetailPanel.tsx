import { AlertTriangle, CheckCircle2, Clock3, FileText, ShieldAlert, UsersRound } from "lucide-react";
import type { WorkflowNodeMetric } from "@/lib/calculations";
import { StatusBadge } from "@/components/status/StatusBadge";

interface NodeDetailPanelProps {
  node: WorkflowNodeMetric | null;
}

export function NodeDetailPanel({ node }: NodeDetailPanelProps) {
  if (!node) {
    return (
      <div className="rounded-xl border border-dashed border-red-200 bg-white p-5 text-sm text-slate-500">
        选择流程节点后，可查看责任主体、风险人员、材料完整率和督办建议。
      </div>
    );
  }

  const riskMembers = [...node.members]
    .sort((left, right) => {
      const weight = { 逾期: 4, 预警: 3, 提醒: 2, 正常: 1 };
      return weight[right.riskStatus] - weight[left.riskStatus] || right.overdueDays - left.overdueDays;
    })
    .slice(0, 5);

  return (
    <div className="space-y-4">
      <div className="rounded-xl border border-red-100 bg-red-50 p-4">
        <div className="flex items-start justify-between gap-3">
          <div>
            <p className="text-xs font-semibold text-red-700">#{String(node.nodeOrder).padStart(2, "0")} / {node.stageName}</p>
            <h3 className="mt-1 text-lg font-bold text-slate-950">{node.nodeName}</h3>
            <p className="mt-2 text-sm leading-6 text-slate-600">{node.responsibility} 负责，参考时限 {node.expectedDays ?? "-"} 天。</p>
          </div>
          <StatusBadge label={node.riskTotal > 0 ? `${node.riskTotal} 项风险` : "正常"} tone={node.riskTotal > 0 ? "red" : "green"} />
        </div>
      </div>

      <div className="grid grid-cols-2 gap-3">
        <DetailMetric icon={UsersRound} label="停留人数" value={`${node.count}`} />
        <DetailMetric icon={ShieldAlert} label="逾期人数" value={`${node.overdueCount}`} tone="red" />
        <DetailMetric icon={Clock3} label="平均超期" value={`${node.avgOverdueDays} 天`} tone="amber" />
        <DetailMetric icon={CheckCircle2} label="材料完整率" value={`${node.avgMaterialCompletion}%`} tone="green" />
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-4">
        <p className="text-sm font-semibold text-slate-950">风险分布</p>
        <div className="mt-3 grid grid-cols-4 gap-2 text-center text-xs">
          <RiskCount label="正常" value={node.normalCount} className="bg-emerald-50 text-emerald-700" />
          <RiskCount label="提醒" value={node.reminderCount} className="bg-red-50 text-red-700" />
          <RiskCount label="预警" value={node.warningCount} className="bg-amber-50 text-amber-700" />
          <RiskCount label="逾期" value={node.overdueCount} className="bg-rose-50 text-rose-700" />
        </div>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-4">
        <p className="flex items-center gap-2 text-sm font-semibold text-slate-950">
          <FileText className="h-4 w-4 text-red-700" />
          材料清单
        </p>
        <div className="mt-3 flex flex-wrap gap-2">
          {node.requiredMaterials.map((item) => (
            <span key={item} className="rounded-full border border-stone-200 bg-stone-50 px-2.5 py-1 text-xs text-stone-700">
              {item}
            </span>
          ))}
        </div>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-4">
        <p className="flex items-center gap-2 text-sm font-semibold text-slate-950">
          <AlertTriangle className="h-4 w-4 text-amber-600" />
          重点人员
        </p>
        <div className="mt-3 space-y-2">
          {riskMembers.length > 0 ? (
            riskMembers.map((member) => (
              <div key={member.id} className="flex items-center justify-between rounded-lg bg-stone-50 px-3 py-2 text-xs">
                <div>
                  <p className="font-semibold text-slate-900">{member.name}</p>
                  <p className="mt-1 text-slate-500">{member.college} / {member.branch}</p>
                </div>
                <StatusBadge label={member.riskStatus} tone={member.riskStatus === "正常" ? "green" : member.riskStatus === "预警" ? "amber" : "red"} />
              </div>
            ))
          ) : (
            <p className="text-sm text-slate-500">当前节点暂无人员停留。</p>
          )}
        </div>
      </div>
    </div>
  );
}

function DetailMetric({ icon: Icon, label, value, tone = "primary" }: { icon: typeof UsersRound; label: string; value: string; tone?: "primary" | "green" | "amber" | "red" }) {
  const toneClass = {
    primary: "bg-red-50 text-red-700",
    green: "bg-emerald-50 text-emerald-700",
    amber: "bg-amber-50 text-amber-700",
    red: "bg-rose-50 text-rose-700",
  }[tone];

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-3">
      <div className={`inline-flex rounded-lg p-2 ${toneClass}`}>
        <Icon className="h-4 w-4" />
      </div>
      <p className="mt-3 text-xs text-slate-500">{label}</p>
      <p className="mt-1 text-lg font-bold text-slate-950">{value}</p>
    </div>
  );
}

function RiskCount({ label, value, className }: { label: string; value: number; className: string }) {
  return (
    <div className={`rounded-lg px-2 py-2 ${className}`}>
      <p className="text-base font-bold">{value}</p>
      <p className="mt-1">{label}</p>
    </div>
  );
}
