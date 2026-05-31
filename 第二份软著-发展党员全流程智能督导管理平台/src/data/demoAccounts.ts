import type { DemoAccount } from "@/types/auth";

export const demoAccounts: DemoAccount[] = [
  {
    id: "account-school-admin",
    username: "school_admin",
    password: "123456",
    name: "周明远",
    role: "school_admin",
    roleName: "校级组织部管理员",
    organization: "党委组织部",
    title: "发展党员工作专员",
    dataScope: {
      type: "all",
      label: "全校 8 个学院、24 个党支部",
    },
    permissions: {
      routeIds: ["dashboard", "members", "workflow", "supervision", "analytics", "compliance", "reports", "settings"],
      canExport: true,
      canConfigureRules: true,
      canViewRiskDetails: true,
    },
  },
  {
    id: "account-college-admin",
    username: "college_admin",
    password: "123456",
    name: "李思源",
    role: "college_admin",
    roleName: "学院党委管理员",
    organization: "信息工程学院党委",
    title: "组织员",
    dataScope: {
      type: "college",
      label: "信息工程学院 3 个党支部",
      college: "信息工程学院",
    },
    permissions: {
      routeIds: ["dashboard", "members", "workflow", "supervision", "compliance", "reports"],
      canExport: true,
      canConfigureRules: false,
      canViewRiskDetails: true,
    },
  },
  {
    id: "account-branch-secretary",
    username: "branch_secretary",
    password: "123456",
    name: "王嘉宁",
    role: "branch_secretary",
    roleName: "党支部书记",
    organization: "本科生第一党支部",
    title: "支部书记",
    dataScope: {
      type: "branch",
      label: "本科生第一党支部",
      college: "信息工程学院",
      branch: "本科生第一党支部",
    },
    permissions: {
      routeIds: ["dashboard", "members", "workflow", "supervision"],
      canExport: false,
      canConfigureRules: false,
      canViewRiskDetails: false,
    },
  },
  {
    id: "account-auditor",
    username: "auditor",
    password: "123456",
    name: "陈若楠",
    role: "auditor",
    roleName: "专项督办查看员",
    organization: "党委组织部督办组",
    title: "督办员",
    dataScope: {
      type: "risk",
      label: "全校风险与逾期事项",
    },
    permissions: {
      routeIds: ["dashboard", "supervision", "analytics", "compliance", "reports"],
      canExport: true,
      canConfigureRules: false,
      canViewRiskDetails: true,
    },
  },
];

export const defaultDemoAccount = demoAccounts[0];
