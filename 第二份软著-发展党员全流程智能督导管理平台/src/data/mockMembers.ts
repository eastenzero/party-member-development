import type { Member } from "@/types/member";
import { mockColleges } from "@/data/mockColleges";
import { workflowNodes } from "@/data/mockWorkflow";
import { getRiskStatus, type RiskStatus } from "@/lib/statusRules";

type StatusQuota = Record<RiskStatus, number>;

const familyNames = ["张", "李", "王", "赵", "刘", "陈", "杨", "黄", "周", "吴", "徐", "孙", "胡", "朱", "高", "林", "何", "郭", "马", "罗"];
const givenNames = ["明轩", "思源", "嘉宁", "若楠", "子涵", "雨晴", "博文", "雅婷", "浩然", "佳怡", "俊杰", "欣然", "奕辰", "诗涵", "泽宇", "梓萱", "承志", "沐阳", "安琪", "启航"];
const mentors = ["刘老师", "陈老师", "王老师", "赵老师", "孙老师", "周老师", "杨老师", "高老师"];

const collegeMajors: Record<string, string[]> = {
    信息工程学院: ["计算机科学与技术", "软件工程", "人工智能", "数据科学与大数据技术"],
    马克思主义学院: ["思想政治教育", "马克思主义理论", "中国近现代史基本问题研究"],
    经济管理学院: ["工商管理", "会计学", "金融学", "国际经济与贸易"],
    机械与车辆工程学院: ["机械设计制造及其自动化", "车辆工程", "智能制造工程"],
    材料科学与工程学院: ["材料科学与工程", "高分子材料与工程", "新能源材料与器件"],
    外国语学院: ["英语", "日语", "商务英语"],
    艺术设计学院: ["视觉传达设计", "环境设计", "产品设计"],
    法学院: ["法学", "知识产权", "社会工作"],
};

const infoBranchProfiles: Record<string, { stageCounts: number[]; statusQuota: StatusQuota }> = {
    "信息工程学院/本科生第一党支部": {
        stageCounts: [4, 5, 3, 2, 1],
        statusQuota: { 正常: 12, 提醒: 1, 预警: 1, 逾期: 1 },
    },
    "信息工程学院/本科生第二党支部": {
        stageCounts: [5, 6, 4, 3, 2],
        statusQuota: { 正常: 16, 提醒: 1, 预警: 2, 逾期: 1 },
    },
    "信息工程学院/研究生党支部": {
        stageCounts: [4, 5, 4, 4, 2],
        statusQuota: { 正常: 15, 提醒: 1, 预警: 1, 逾期: 2 },
    },
};

function buildStageList(stageCounts: number[], offset: number) {
    const remaining = [...stageCounts];
    const result: number[] = [];
    const total = stageCounts.reduce((sum, count) => sum + count, 0);
    let cursor = offset % stageCounts.length;

    while (result.length < total) {
        const index = Array.from({ length: stageCounts.length }, (_, next) => (cursor + next) % stageCounts.length).find((candidate) => remaining[candidate] > 0);
        if (index === undefined) {
            break;
        }

        result.push(index);
        remaining[index] -= 1;
        cursor = (index + 1) % stageCounts.length;
    }

    return result;
}

function buildStatusList(statusQuota: StatusQuota) {
    const remaining: StatusQuota = { ...statusQuota };
    const result: RiskStatus[] = [];
    const total = Object.values(statusQuota).reduce((sum, count) => sum + count, 0);
    const riskOrder: RiskStatus[] = ["提醒", "预警", "逾期"];
    let riskCursor = 0;

    function takeRisk() {
        const status = Array.from({ length: riskOrder.length }, (_, next) => riskOrder[(riskCursor + next) % riskOrder.length]).find((candidate) => remaining[candidate] > 0);
        if (!status) {
            return "正常" as RiskStatus;
        }

        remaining[status] -= 1;
        riskCursor = (riskOrder.indexOf(status) + 1) % riskOrder.length;
        return status;
    }

    for (let index = 0; index < total; index += 1) {
        const riskRemaining = remaining["提醒"] + remaining["预警"] + remaining["逾期"];
        const shouldTakeRisk = index % 5 === 4 || total - index <= riskRemaining;

        if (shouldTakeRisk && riskRemaining > 0) {
            result.push(takeRisk());
        } else if (remaining["正常"] > 0) {
            remaining["正常"] -= 1;
            result.push("正常");
        } else {
            result.push(takeRisk());
        }
    }

    return result;
}

function formatDate(daysFromBase: number) {
    const date = new Date(Date.UTC(2026, 4, 27));
    date.setUTCDate(date.getUTCDate() + daysFromBase);
    return date.toISOString().slice(0, 10);
}

function getOverdueDays(status: RiskStatus, index: number) {
    if (status === "逾期") {
        return 15 + (index % 18);
    }

    if (status === "预警") {
        return 7 + (index % 8);
    }

    if (status === "提醒") {
        return 1 + (index % 6);
    }

    return 0;
}

function getMaterialRate(status: RiskStatus, index: number) {
    if (status === "逾期") {
        return 64 + (index % 12);
    }

    if (status === "预警") {
        return 78 + (index % 8);
    }

    if (status === "提醒") {
        return 88 + (index % 5);
    }

    return 94 + (index % 7);
}

function createMembers() {
    const result: Member[] = [];
    const remainingNonInfoStages = [29, 35, 25, 24, 13];
    const remainingNonInfoRiskQuota: StatusQuota = { 正常: 99, 提醒: 9, 预警: 10, 逾期: 8 };
    const riskOrder: RiskStatus[] = ["提醒", "预警", "逾期"];
    let branchOrdinal = 0;
    let riskCursor = 0;

    function takeNonInfoStage(preferredStageIndex: number) {
        const stageIndex = Array.from({ length: remainingNonInfoStages.length }, (_, next) => (preferredStageIndex + next) % remainingNonInfoStages.length).find((candidate) => remainingNonInfoStages[candidate] > 0);
        const resolvedStageIndex = stageIndex ?? 0;
        remainingNonInfoStages[resolvedStageIndex] -= 1;
        return resolvedStageIndex;
    }

    function takeNonInfoRisk() {
        const status = Array.from({ length: riskOrder.length }, (_, next) => riskOrder[(riskCursor + next) % riskOrder.length]).find((candidate) => remainingNonInfoRiskQuota[candidate] > 0);
        if (!status) {
            return "正常" as RiskStatus;
        }

        remainingNonInfoRiskQuota[status] -= 1;
        riskCursor = (riskOrder.indexOf(status) + 1) % riskOrder.length;
        return status;
    }

    for (const college of mockColleges) {
        for (const branch of college.branches) {
            const profile = infoBranchProfiles[`${college.name}/${branch.name}`];
            const memberCount = profile ? profile.stageCounts.reduce((sum, count) => sum + count, 0) : 6;
            const stageList = profile ? buildStageList(profile.stageCounts, branchOrdinal) : Array.from({ length: memberCount }, (_, index) => takeNonInfoStage(index + branchOrdinal));
            const statusList = profile
                ? buildStatusList(profile.statusQuota)
                : Array.from({ length: memberCount }, (_, index) => {
                    const riskSlots = branchOrdinal % 4 === 0 ? 2 : 1;
                    if (index < memberCount - riskSlots && remainingNonInfoRiskQuota["正常"] > 0) {
                        remainingNonInfoRiskQuota["正常"] -= 1;
                        return "正常" as RiskStatus;
                    }

                    return takeNonInfoRisk();
                });

            for (let localIndex = 0; localIndex < memberCount; localIndex += 1) {
                const globalIndex = result.length;
                const stageIndex = stageList[localIndex];
                const stageNodes = workflowNodes.filter((node) => node.stageOrder === stageIndex + 1);
                const node = stageNodes[(localIndex + branchOrdinal) % stageNodes.length];
                const desiredStatus = statusList[localIndex];
                const overdueDays = getOverdueDays(desiredStatus, globalIndex);
                const riskStatus = getRiskStatus(overdueDays);
                const required = node.requiredMaterials.length + 4 + stageIndex;
                const materialRate = getMaterialRate(riskStatus, globalIndex);
                const submitted = Math.max(1, Math.min(required, Math.round((required * materialRate) / 100)));
                const majorOptions = collegeMajors[college.name] ?? ["公共管理"];
                const major = majorOptions[(globalIndex + localIndex) % majorOptions.length];
                const grade = `${2021 + (globalIndex % 4)}级`;

                result.push({
                    id: `member-${String(globalIndex + 1).padStart(3, "0")}`,
                    name: `${familyNames[globalIndex % familyNames.length]}${givenNames[(globalIndex * 3 + localIndex) % givenNames.length]}`,
                    college: college.name,
                    branch: branch.name,
                    major: `${major} ${grade}`,
                    grade,
                    currentStage: node.stageName,
                    currentNode: node.name,
                    currentStageOrder: node.stageOrder,
                    currentNodeOrder: node.order,
                    riskStatus,
                    overdueDays,
                    materialsRequired: required,
                    materialsSubmitted: submitted,
                    materialCompletionRate: Number(((submitted / required) * 100).toFixed(1)),
                    responsibleRole: node.responsibility,
                    mentor: mentors[(globalIndex + branchOrdinal) % mentors.length],
                    joinedAt: formatDate(-520 + globalIndex * 2),
                    nodeDueDate: formatDate(riskStatus === "正常" ? 6 + (globalIndex % 20) : -overdueDays),
                    lastUpdated: formatDate(-(globalIndex % 10)),
                });
            }

            branchOrdinal += 1;
        }
    }

    return result;
}

export const mockMembers: Member[] = createMembers();
