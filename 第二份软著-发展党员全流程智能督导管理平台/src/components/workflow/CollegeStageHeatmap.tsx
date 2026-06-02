import type { CollegeStageRiskRow } from "@/lib/calculations";

interface CollegeStageHeatmapProps {
  rows: CollegeStageRiskRow[];
}

export function CollegeStageHeatmap({ rows }: CollegeStageHeatmapProps) {
  const stages = rows[0]?.cells ?? [];

  return (
    <div className="overflow-x-auto">
      <div className="min-w-[760px]">
        <div className="grid grid-cols-[150px_repeat(5,1fr)_90px] gap-2 text-xs font-semibold text-slate-500">
          <span>学院</span>
          {stages.map((stage) => (
            <span key={stage.stageId} className="text-center">{stage.stageName}</span>
          ))}
          <span className="text-center">风险合计</span>
        </div>
        <div className="mt-3 space-y-2">
          {rows.map((row) => (
            <div key={row.college} className="grid grid-cols-[150px_repeat(5,1fr)_90px] items-center gap-2">
              <div className="truncate rounded-lg bg-stone-50 px-3 py-2 text-sm font-semibold text-slate-800">{row.college}</div>
              {row.cells.map((cell) => {
                const alpha = 0.08 + cell.intensity * 0.55;
                return (
                  <div
                    key={cell.stageId}
                    className="rounded-lg border border-red-100 px-2 py-2 text-center text-xs"
                    style={{ backgroundColor: `rgba(153, 27, 27, ${alpha})` }}
                    title={`${row.college} / ${cell.stageName}: ${cell.riskTotal} 项风险`}
                  >
                    <p className={cell.intensity > 0.55 ? "font-bold text-white" : "font-bold text-red-900"}>{cell.riskTotal}</p>
                    <p className={cell.intensity > 0.55 ? "mt-1 text-white/80" : "mt-1 text-slate-500"}>{cell.total} 人</p>
                  </div>
                );
              })}
              <div className="rounded-lg bg-red-50 px-2 py-2 text-center text-sm font-bold text-red-700">{row.riskTotal}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
