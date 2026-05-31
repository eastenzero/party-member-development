import { routes, type AppRoute } from "@/app/router";
import { demoAccounts } from "@/data/demoAccounts";
import type { DemoAccount } from "@/types/auth";

export function authenticateDemoAccount(username: string, password: string): DemoAccount | undefined {
  const normalizedUsername = username.trim().toLowerCase();
  return demoAccounts.find((account) => account.username === normalizedUsername && account.password === password);
}

export function getPermittedRoutes(account: DemoAccount): AppRoute[] {
  const permittedRouteIds = new Set(account.permissions.routeIds);
  return routes.filter((route) => permittedRouteIds.has(route.id));
}

export function getRouteByPath(path: string, permittedRoutes: AppRoute[]): AppRoute {
  return permittedRoutes.find((route) => route.path === path) ?? permittedRoutes[0] ?? routes[0];
}

export function getScopeSummary(account: DemoAccount): string {
  if (account.dataScope.type === "all") {
    return "可查看全校发展党员流程台账、学院对比和全部风险事项";
  }

  if (account.dataScope.type === "college") {
    return `仅查看${account.dataScope.college ?? "本学院"}范围内人员和督办数据`;
  }

  if (account.dataScope.type === "branch") {
    return `仅查看${account.dataScope.branch ?? "本支部"}人员流程与待办事项`;
  }

  return "重点查看全校风险、逾期和合规自查结果";
}
