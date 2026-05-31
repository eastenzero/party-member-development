import type { ReportDefinition } from "@/types/report";

export const mockReports: ReportDefinition[] = [
    {
        id: "report-ledger",
        name: "人员流程台账",
        type: "ledger",
        description: "导出当前权限范围内人员基础信息、当前阶段、节点状态、风险状态和材料完整率。",
        owner: "党委组织部",
        updateFrequency: "每日",
        recommendedScope: "校级、学院、支部",
    },
    {
        id: "report-supervision",
        name: "逾期督办清单",
        type: "supervision",
        description: "汇总提醒、预警、逾期事项，便于按学院和党支部形成闭环督办。",
        owner: "专项督办组",
        updateFrequency: "每周",
        recommendedScope: "校级、学院",
    },
    {
        id: "report-college",
        name: "学院对比分析表",
        type: "college",
        description: "横向比较各学院人员规模、正常推进比例、风险事项数量和平均材料完整率。",
        owner: "党委组织部",
        updateFrequency: "每月",
        recommendedScope: "校级",
    },
    {
        id: "report-risk",
        name: "合规风险自查表",
        type: "risk",
        description: "输出流程时限、材料缺项、节点滞留等程序性风险，辅助基层党组织整改。",
        owner: "学院党委",
        updateFrequency: "按需",
        recommendedScope: "校级、学院、支部",
    },
];
