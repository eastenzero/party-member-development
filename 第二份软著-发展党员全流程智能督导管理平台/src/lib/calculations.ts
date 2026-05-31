import { mockMembers } from "@/data/mockMembers";
import { mockSupervisionTasks } from "@/data/mockSupervision";
import { mockWorkflowStages } from "@/data/mockWorkflow";
import type { DemoAccount } from "@/types/auth";
import type { Member } from "@/types/member";
import type { SupervisionTask } from "@/types/supervision";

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
