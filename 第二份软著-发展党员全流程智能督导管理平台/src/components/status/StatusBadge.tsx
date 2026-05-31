import { cn } from "@/lib/utils";

const toneClasses = {
  primary: "border-red-200 bg-red-50 text-red-700",
  green: "border-emerald-200 bg-emerald-50 text-emerald-700",
  amber: "border-amber-200 bg-amber-50 text-amber-700",
  red: "border-rose-200 bg-rose-50 text-rose-700",
  slate: "border-stone-200 bg-stone-100 text-stone-700",
};

export type StatusBadgeTone = keyof typeof toneClasses;

interface StatusBadgeProps {
  label: string;
  tone?: StatusBadgeTone;
  className?: string;
}

export function StatusBadge({ label, tone = "slate", className }: StatusBadgeProps) {
  return (
    <span className={cn("inline-flex items-center rounded-full border px-2.5 py-1 text-xs font-semibold", toneClasses[tone], className)}>
      {label}
    </span>
  );
}
