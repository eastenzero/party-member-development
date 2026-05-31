import type { WorkflowStage } from "@/types/workflow";

export const mockWorkflowStages: WorkflowStage[] = [
    {
        id: "application",
        name: "申请入党",
        order: 1,
        color: "#b91c1c",
        nodes: [
            { id: "application-submit", name: "递交入党申请书", order: 1, expectedDays: 7, responsibility: "党支部", requiredMaterials: ["入党申请书"] },
            { id: "application-talk", name: "党组织派人谈话", order: 2, expectedDays: 30, responsibility: "党支部", requiredMaterials: ["谈话记录"] },
            { id: "application-register", name: "申请人信息登记", order: 3, expectedDays: 5, responsibility: "学院党委", requiredMaterials: ["申请人登记表"] },
            { id: "application-education", name: "启蒙教育记录", order: 4, expectedDays: 30, responsibility: "党支部", requiredMaterials: ["启蒙教育记录"] },
            { id: "application-archive", name: "申请材料归档", order: 5, expectedDays: 5, responsibility: "党支部", requiredMaterials: ["申请阶段材料清单"] },
        ],
    },
    {
        id: "activist",
        name: "积极分子",
        order: 2,
        color: "#dc2626",
        nodes: [
            { id: "activist-recommend", name: "群团组织推优", order: 6, expectedDays: 15, responsibility: "团组织/党支部", requiredMaterials: ["推优表"] },
            { id: "activist-branch-meeting", name: "支委会研究确定", order: 7, expectedDays: 10, responsibility: "党支部", requiredMaterials: ["支委会会议记录"] },
            { id: "activist-publicity", name: "积极分子公示", order: 8, expectedDays: 7, responsibility: "学院党委", requiredMaterials: ["公示情况记录"] },
            { id: "activist-mentor", name: "培养联系人确定", order: 9, expectedDays: 5, responsibility: "党支部", requiredMaterials: ["培养联系人记录"] },
            { id: "activist-training", name: "培养教育考察", order: 10, expectedDays: 365, responsibility: "党支部", requiredMaterials: ["思想汇报", "培养考察登记表"] },
        ],
    },
    {
        id: "candidate",
        name: "发展对象",
        order: 3,
        color: "#d97706",
        nodes: [
            { id: "candidate-opinion", name: "听取党内外意见", order: 11, expectedDays: 15, responsibility: "党支部", requiredMaterials: ["征求意见记录"] },
            { id: "candidate-branch-review", name: "支部委员会讨论", order: 12, expectedDays: 10, responsibility: "党支部", requiredMaterials: ["支委会讨论记录"] },
            { id: "candidate-political-review", name: "政治审查", order: 13, expectedDays: 30, responsibility: "学院党委", requiredMaterials: ["政审材料", "函调材料"] },
            { id: "candidate-training", name: "集中培训", order: 14, expectedDays: 7, responsibility: "党校", requiredMaterials: ["培训结业证明"] },
            { id: "candidate-precheck", name: "发展对象预审", order: 15, expectedDays: 10, responsibility: "党委组织部", requiredMaterials: ["发展对象预审表"] },
        ],
    },
    {
        id: "probationary",
        name: "预备党员",
        order: 4,
        color: "#b45309",
        nodes: [
            { id: "probationary-application", name: "填写入党志愿书", order: 16, expectedDays: 7, responsibility: "党支部", requiredMaterials: ["入党志愿书"] },
            { id: "probationary-meeting", name: "支部大会接收", order: 17, expectedDays: 15, responsibility: "党支部", requiredMaterials: ["支部大会决议"] },
            { id: "probationary-talk", name: "上级党委谈话", order: 18, expectedDays: 30, responsibility: "学院党委", requiredMaterials: ["党委谈话记录"] },
            { id: "probationary-approval", name: "党委审批备案", order: 19, expectedDays: 90, responsibility: "学院党委", requiredMaterials: ["党委审批意见"] },
            { id: "probationary-education", name: "预备期教育考察", order: 20, expectedDays: 365, responsibility: "党支部", requiredMaterials: ["季度考察记录", "思想汇报"] },
        ],
    },
    {
        id: "regularization",
        name: "转正归档",
        order: 5,
        color: "#7f1d1d",
        nodes: [
            { id: "regularization-apply", name: "提交转正申请", order: 21, expectedDays: 7, responsibility: "预备党员", requiredMaterials: ["转正申请书"] },
            { id: "regularization-opinion", name: "征求党员群众意见", order: 22, expectedDays: 10, responsibility: "党支部", requiredMaterials: ["征求意见记录"] },
            { id: "regularization-meeting", name: "支部大会讨论转正", order: 23, expectedDays: 15, responsibility: "党支部", requiredMaterials: ["转正大会决议"] },
            { id: "regularization-approval", name: "党委审批转正", order: 24, expectedDays: 90, responsibility: "学院党委", requiredMaterials: ["党委审批意见"] },
            { id: "regularization-archive", name: "党员档案归档", order: 25, expectedDays: 15, responsibility: "党委组织部", requiredMaterials: ["党员档案移交清单"] },
        ],
    },
];

export const workflowNodes = mockWorkflowStages.flatMap((stage) => stage.nodes.map((node) => ({ ...node, stageId: stage.id, stageName: stage.name, stageOrder: stage.order, stageColor: stage.color })));
