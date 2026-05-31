import type { SupervisionTask } from "@/types/supervision";
import { mockMembers } from "@/data/mockMembers";

export const mockSupervisionTasks: SupervisionTask[] = mockMembers
    .filter((member) => member.riskStatus !== "正常")
    .map((member, index) => ({
        id: `task-${String(index + 1).padStart(3, "0")}`,
        memberId: member.id,
        memberName: member.name,
        title: `${member.currentNode}${member.riskStatus === "逾期" ? "已逾期" : "需跟进"}`,
        college: member.college,
        branch: member.branch,
        currentStage: member.currentStage,
        currentNode: member.currentNode,
        level: member.riskStatus as SupervisionTask["level"],
        dueDate: member.nodeDueDate,
        overdueDays: member.overdueDays,
        materialCompletionRate: member.materialCompletionRate,
        status: member.riskStatus === "逾期" ? "待处理" : index % 3 === 0 ? "处理中" : "待处理",
    }));
