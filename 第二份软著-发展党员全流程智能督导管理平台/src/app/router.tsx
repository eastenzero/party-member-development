import {
  BarChart3,
  ClipboardCheck,
  FileSpreadsheet,
  LayoutDashboard,
  Route,
  Settings2,
  ShieldAlert,
  UsersRound,
  type LucideIcon,
} from "lucide-react";

export interface AppRoute {
  id: string;
  path: string;
  label: string;
  description: string;
  section: string;
  icon: LucideIcon;
}

export const routes: AppRoute[] = [
  {
    id: "dashboard",
    path: "/",
    label: "首页驾驶舱",
    description: "汇总全校党员发展进度、风险预警和近期督办事项。",
    section: "综合工作台",
    icon: LayoutDashboard,
  },
  {
    id: "members",
    path: "/members",
    label: "人员流程台账",
    description: "按照学院、党支部、阶段和风险状态查询人员台账。",
    section: "流程管理",
    icon: UsersRound,
  },
  {
    id: "workflow",
    path: "/workflow",
    label: "全流程追踪",
    description: "展示 5 大阶段、25 个节点的进度追踪和节点责任状态。",
    section: "流程管理",
    icon: Route,
  },
  {
    id: "supervision",
    path: "/supervision",
    label: "逾期督办中心",
    description: "集中处理即将到期、已逾期和需要复核的流程事项。",
    section: "督办预警",
    icon: ShieldAlert,
  },
  {
    id: "analytics",
    path: "/analytics",
    label: "学院对比分析",
    description: "横向比较学院发展质量、办理效率和材料完整率。",
    section: "统计分析",
    icon: BarChart3,
  },
  {
    id: "compliance",
    path: "/compliance",
    label: "合规风险自查",
    description: "依据流程规则识别时间间隔、材料缺项和节点异常。",
    section: "督办预警",
    icon: ClipboardCheck,
  },
  {
    id: "reports",
    path: "/reports",
    label: "统计报表导出",
    description: "导出人员台账、逾期清单、学院对比和风险自查报表。",
    section: "统计分析",
    icon: FileSpreadsheet,
  },
  {
    id: "settings",
    path: "/settings",
    label: "规则配置",
    description: "维护校内提醒阈值、流程节点口径和权限规则。",
    section: "系统设置",
    icon: Settings2,
  },
];
