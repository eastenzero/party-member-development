export interface WorkflowNode {
  id: string;
  name: string;
  order: number;
  expectedDays?: number;
  responsibility: string;
  requiredMaterials: string[];
}

export interface WorkflowStage {
  id: string;
  name: string;
  order: number;
  color: string;
  nodes: WorkflowNode[];
}
