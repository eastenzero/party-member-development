export type UserRole = "school_admin" | "college_admin" | "branch_secretary" | "auditor";

export type DataScopeType = "all" | "college" | "branch" | "risk";

export interface DataScope {
  type: DataScopeType;
  label: string;
  college?: string;
  branch?: string;
}

export interface DemoAccount {
  id: string;
  username: string;
  password: string;
  name: string;
  role: UserRole;
  roleName: string;
  organization: string;
  title: string;
  dataScope: DataScope;
  permissions: {
    routeIds: string[];
    canExport: boolean;
    canConfigureRules: boolean;
    canViewRiskDetails: boolean;
  };
}
