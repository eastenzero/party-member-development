import type { RiskStatus } from "@/lib/statusRules";

export interface Member {
  id: string;
  name: string;
  college: string;
  branch: string;
  major: string;
  grade: string;
  currentStage: string;
  currentNode: string;
  currentStageOrder: number;
  currentNodeOrder: number;
  riskStatus: RiskStatus;
  overdueDays: number;
  materialsRequired: number;
  materialsSubmitted: number;
  materialCompletionRate: number;
  responsibleRole: string;
  mentor: string;
  joinedAt: string;
  nodeDueDate: string;
  lastUpdated: string;
}
