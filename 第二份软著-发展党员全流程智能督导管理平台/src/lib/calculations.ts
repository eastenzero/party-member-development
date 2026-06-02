import { mockMembers } from "@/data/mockMembers";
import { mockSupervisionTasks } from "@/data/mockSupervision";
import { mockWorkflowStages } from "@/data/mockWorkflow";
import type { DemoAccount } from "@/types/auth";
import type { Member } from "@/types/member";
import type { SupervisionTask } from "@/types/supervision";
import type { WorkflowNode, WorkflowStage } from "@/types/workflow";

export type WorkflowNodeRiskLevel = "empty" | "normal" | "reminder" | "warning" | "overdue";

export interface WorkflowNodeMetric {
  id: string;
  nodeId: string;
  nodeName: string;
  nodeOrder: number;
  stageId: string;
  stageName: string;
  stageOrder: number;
  stageColor: string;
  responsibility: string;
  expectedDays?: number;
  requiredMaterials: string[];
  count: number;
  normalCount: number;
  reminderCount: number;
  warningCount: number;
  overdueCount: number;
  riskTotal: number;
  avgOverdueDays: number;
  avgMaterialCompletion: number;
  riskScore: number;
  riskIntensity: number;
  riskLevel: WorkflowNodeRiskLevel;
  members: Member[];
}

export interface StageRiskCell {
  stageId: string;
  stageName: string;
  stageOrder: number;
  total: number;
  riskTotal: number;
  reminder: number;
  warning: number;
  overdue: number;
  score: number;
  intensity: number;
}

export interface CollegeStageRiskRow {
  college: string;
  total: number;
  riskTotal: number;
  cells: StageRiskCell[];
}

export function calculateRate(completed: number, total: number) {
  if (total <= 0) {
    return 0;
  }

  return Number(((completed / total) * 100).toFixed(1));
}

export function getScopedMembers(account: DemoAccount, members: Member[] = mockMembers) {
  if (account.dataScope.type === "college") {
    return members.filter((member) => member.college === account.dataScope.college);
  }

  if (account.dataScope.type === "branch") {
    return members.filter((member) => member.college === account.dataScope.college && member.branch === account.dataScope.branch);
  }

  if (account.dataScope.type === "risk") {
    return members.filter((member) => member.riskStatus !== "正常");
  }

  return members;
}

export function getScopedSupervisionTasks(account: DemoAccount, tasks: SupervisionTask[] = mockSupervisionTasks) {
  if (account.dataScope.type === "college") {
    return tasks.filter((task) => task.college === account.dataScope.college);
  }

  if (account.dataScope.type === "branch") {
    return tasks.filter((task) => task.college === account.dataScope.college && task.branch === account.dataScope.branch);
  }

  return tasks;
}

export function getStageDistribution(members: Member[]) {
  return mockWorkflowStages.map((stage) => ({
    name: stage.name,
    count: members.filter((member) => member.currentStage === stage.name).length,
    color: stage.color,
  }));
}

export function getRiskCounts(members: Member[]) {
  return {
    normal: members.filter((member) => member.riskStatus === "正常").length,
    reminder: members.filter((member) => member.riskStatus === "提醒").length,
    warning: members.filter((member) => member.riskStatus === "预警").length,
    overdue: members.filter((member) => member.riskStatus === "逾期").length,
  };
}

export function getAverageMaterialCompletion(members: Member[]) {
  if (members.length === 0) {
    return 0;
  }

  const total = members.reduce((sum, member) => sum + member.materialCompletionRate, 0);
  return Number((total / members.length).toFixed(1));
}

export function getDashboardMetrics(account: DemoAccount) {
  const members = getScopedMembers(account);
  const allScopedMembers = account.dataScope.type === "risk" ? mockMembers : members;
  const risks = getRiskCounts(members);
  const total = members.length;
  const supervision = risks.reminder + risks.warning + risks.overdue;
  const normalRate = calculateRate(risks.normal, total);
  const branchCount = new Set(allScopedMembers.map((member) => `${member.college}/${member.branch}`)).size;
  const collegeCount = new Set(allScopedMembers.map((member) => member.college)).size;

  return {
    total,
    normal: risks.normal,
    supervision,
    normalRate,
    materialCompletionRate: getAverageMaterialCompletion(members),
    collegeCount,
    branchCount,
    risks,
  };
}

export function getCollegeAnalytics(members: Member[] = mockMembers) {
  const colleges = Array.from(new Set(members.map((member) => member.college)));

  return colleges
    .map((college) => {
      const scoped = members.filter((member) => member.college === college);
      const risks = getRiskCounts(scoped);
      const riskTotal = risks.reminder + risks.warning + risks.overdue;

      return {
        college,
        total: scoped.length,
        normal: risks.normal,
        riskTotal,
        overdue: risks.overdue,
        normalRate: calculateRate(risks.normal, scoped.length),
        completion: getAverageMaterialCompletion(scoped),
      };
    })
    .sort((left, right) => right.total - left.total);
}

export function getTopRiskMembers(members: Member[], limit = 8) {
  const riskWeight = { 逾期: 4, 预警: 3, 提醒: 2, 正常: 1 };

  return [...members]
    .sort((left, right) => {
      const weightDiff = riskWeight[right.riskStatus] - riskWeight[left.riskStatus];
      if (weightDiff !== 0) {
        return weightDiff;
      }

      return right.overdueDays - left.overdueDays;
    })
    .slice(0, limit);
}

export function getWorkflowNodeMetrics(members: Member[] = mockMembers, stages: WorkflowStage[] = mockWorkflowStages): WorkflowNodeMetric[] {
  return stages.flatMap((stage) =>
    stage.nodes.map((node) => {
      const scoped = members.filter((member) => member.currentStage === stage.name && member.currentNode === node.name);
      return buildNodeMetric(stage, node, scoped);
    }),
  );
}

export function getStageRiskMatrix(members: Member[] = mockMembers, stages: WorkflowStage[] = mockWorkflowStages): CollegeStageRiskRow[] {
  const colleges = Array.from(new Set(members.map((member) => member.college))).sort((left, right) => left.localeCompare(right, "zh-CN"));

  return colleges.map((college) => {
    const collegeMembers = members.filter((member) => member.college === college);
    const cells = stages.map((stage) => {
      const scoped = collegeMembers.filter((member) => member.currentStage === stage.name);
      const risks = getRiskCounts(scoped);
      const score = risks.reminder + risks.warning * 2 + risks.overdue * 3;

      return {
        stageId: stage.id,
        stageName: stage.name,
        stageOrder: stage.order,
        total: scoped.length,
        riskTotal: risks.reminder + risks.warning + risks.overdue,
        reminder: risks.reminder,
        warning: risks.warning,
        overdue: risks.overdue,
        score,
        intensity: scoped.length === 0 ? 0 : Math.min(1, score / Math.max(scoped.length * 3, 1)),
      };
    });

    return {
      college,
      total: collegeMembers.length,
      riskTotal: cells.reduce((sum, cell) => sum + cell.riskTotal, 0),
      cells,
    };
  });
}

export function getBottleneckNodes(members: Member[] = mockMembers, limit = 6) {
  return getWorkflowNodeMetrics(members)
    .filter((node) => node.count > 0)
    .sort((left, right) => {
      const scoreDiff = right.riskScore - left.riskScore;
      if (scoreDiff !== 0) {
        return scoreDiff;
      }

      const overdueDiff = right.avgOverdueDays - left.avgOverdueDays;
      if (overdueDiff !== 0) {
        return overdueDiff;
      }

      return right.count - left.count;
    })
    .slice(0, limit);
}

function buildNodeMetric(stage: WorkflowStage, node: WorkflowNode, members: Member[]): WorkflowNodeMetric {
  const counts = getRiskCounts(members);
  const overdueMembers = members.filter((member) => member.overdueDays > 0);
  const riskTotal = counts.reminder + counts.warning + counts.overdue;
  const avgOverdueDays =
    overdueMembers.length === 0 ? 0 : Number((overdueMembers.reduce((sum, member) => sum + member.overdueDays, 0) / overdueMembers.length).toFixed(1));
  const avgMaterialCompletion = getAverageMaterialCompletion(members);
  const riskScore = counts.reminder + counts.warning * 2 + counts.overdue * 3 + Math.max(0, 85 - avgMaterialCompletion) / 10;

  return {
    id: node.id,
    nodeId: node.id,
    nodeName: node.name,
    nodeOrder: node.order,
    stageId: stage.id,
    stageName: stage.name,
    stageOrder: stage.order,
    stageColor: stage.color,
    responsibility: node.responsibility,
    expectedDays: node.expectedDays,
    requiredMaterials: node.requiredMaterials,
    count: members.length,
    normalCount: counts.normal,
    reminderCount: counts.reminder,
    warningCount: counts.warning,
    overdueCount: counts.overdue,
    riskTotal,
    avgOverdueDays,
    avgMaterialCompletion,
    riskScore: Number(riskScore.toFixed(1)),
    riskIntensity: members.length === 0 ? 0 : Math.min(1, (counts.reminder + counts.warning * 2 + counts.overdue * 3) / Math.max(members.length * 3, 1)),
    riskLevel: getNodeRiskLevel(members.length, counts),
    members,
  };
}

function getNodeRiskLevel(count: number, counts: ReturnType<typeof getRiskCounts>): WorkflowNodeRiskLevel {
  if (count === 0) {
    return "empty";
  }

  if (counts.overdue > 0) {
    return "overdue";
  }

  if (counts.warning > 0) {
    return "warning";
  }

  if (counts.reminder > 0) {
    return "reminder";
  }

  return "normal";
}
