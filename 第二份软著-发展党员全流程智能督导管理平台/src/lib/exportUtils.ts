import type { Member } from "@/types/member";

export const reportApiBaseUrl = "http://127.0.0.1:8000";

export async function exportLedgerReport(members: Member[]) {
    const response = await fetch(`${reportApiBaseUrl}/api/reports/ledger/export`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({
            rows: members.map((member) => ({
                name: member.name,
                college: member.college,
                branch: member.branch,
                major: member.major,
                current_stage: member.currentStage,
                current_node: member.currentNode,
                risk_status: member.riskStatus,
                material_completion_rate: member.materialCompletionRate,
                last_updated: member.lastUpdated,
            })),
        }),
    });

    if (!response.ok) {
        throw new Error(`导出失败：${response.status}`);
    }

    const blob = await response.blob();
    const disposition = response.headers.get("Content-Disposition") ?? "";
    const filename = getExportFilename(disposition);
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
}

function getExportFilename(disposition: string) {
    const utf8Match = disposition.match(/filename\*=UTF-8''([^;]+)/);
    const plainMatch = disposition.match(/filename="?([^";]+)"?/);
    const rawFilename = utf8Match?.[1] ?? plainMatch?.[1];

    if (!rawFilename) {
        return "人员流程台账.xlsx";
    }

    try {
        return decodeURIComponent(rawFilename);
    } catch {
        return rawFilename;
    }
}
