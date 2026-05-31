import type { ReactNode } from "react";
import { Activity, Bell, ChevronDown, LogOut, Search, ShieldCheck } from "lucide-react";
import { routes, type AppRoute } from "@/app/router";
import { demoAccounts } from "@/data/demoAccounts";
import { getScopeSummary } from "@/lib/auth";
import { cn } from "@/lib/utils";
import type { DemoAccount } from "@/types/auth";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/status/StatusBadge";

interface AppShellProps {
  account: DemoAccount;
  permittedRoutes: AppRoute[];
  activePath: string;
  onNavigate: (path: string) => void;
  onSwitchAccount: (account: DemoAccount) => void;
  onLogout: () => void;
  children: ReactNode;
}

export function AppShell({ account, permittedRoutes, activePath, onNavigate, onSwitchAccount, onLogout, children }: AppShellProps) {
  const permittedRouteIds = new Set(permittedRoutes.map((route) => route.id));
  const sections = Array.from(new Set(permittedRoutes.map((route) => route.section)));

  return (
    <div className="min-h-screen bg-slate-100">
      <aside className="fixed inset-y-0 left-0 hidden w-72 border-r border-slate-200 bg-slate-950 text-white lg:block">
        <div className="flex h-20 items-center gap-3 border-b border-white/10 px-6">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-blue-600 shadow-lg shadow-blue-950/30">
            <Activity className="h-6 w-6" />
          </div>
          <div>
            <p className="text-sm text-blue-100">高校组织部</p>
            <h1 className="text-base font-semibold">党员发展督办平台</h1>
          </div>
        </div>

        <div className="border-b border-white/10 px-5 py-5">
          <div className="rounded-2xl bg-white/10 p-4 ring-1 ring-white/10">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-full bg-blue-500 text-sm font-bold">{account.name.slice(0, 1)}</div>
              <div className="min-w-0">
                <p className="truncate text-sm font-semibold">{account.name}</p>
                <p className="truncate text-xs text-slate-300">{account.roleName}</p>
              </div>
            </div>
            <p className="mt-3 line-clamp-2 text-xs leading-5 text-slate-300">{account.dataScope.label}</p>
          </div>
        </div>

        <nav className="h-[calc(100vh-17.5rem)] overflow-y-auto px-4 py-5">
          {sections.map((section) => (
            <div key={section} className="mb-5">
              <p className="mb-2 px-3 text-xs font-semibold uppercase tracking-wider text-slate-500">{section}</p>
              <div className="space-y-1">
                {permittedRoutes
                  .filter((route) => route.section === section)
                  .map((route) => {
                    const Icon = route.icon;
                    const active = activePath === route.path;
                    return (
                      <button
                        key={route.id}
                        className={cn(
                          "flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-left text-sm transition",
                          active ? "bg-blue-600 text-white shadow-lg shadow-blue-950/30" : "text-slate-300 hover:bg-white/10 hover:text-white",
                        )}
                        onClick={() => onNavigate(route.path)}
                        type="button"
                      >
                        <Icon className="h-4 w-4" />
                        <span>{route.label}</span>
                      </button>
                    );
                  })}
              </div>
            </div>
          ))}
        </nav>

        <div className="absolute inset-x-0 bottom-0 border-t border-white/10 p-4">
          <div className="rounded-xl bg-slate-900 p-3 text-xs text-slate-300 ring-1 ring-white/10">
            <div className="flex items-center gap-2 text-blue-200">
              <ShieldCheck className="h-4 w-4" />
              <span className="font-semibold">权限模拟已启用</span>
            </div>
            <p className="mt-2 leading-5">已过滤 {routes.length - permittedRouteIds.size} 个无权限菜单。</p>
          </div>
        </div>
      </aside>

      <div className="lg:pl-72">
        <header className="sticky top-0 z-20 border-b border-slate-200 bg-white/90 px-5 py-3 backdrop-blur xl:px-8">
          <div className="flex flex-col gap-3 xl:flex-row xl:items-center xl:justify-between">
            <div className="min-w-0">
              <div className="flex flex-wrap items-center gap-2">
                <StatusBadge label={account.roleName} tone="primary" />
                <StatusBadge label={account.dataScope.label} tone="slate" />
              </div>
              <p className="mt-2 truncate text-sm text-slate-500">{getScopeSummary(account)}</p>
            </div>

            <div className="flex flex-wrap items-center gap-3">
              <div className="hidden h-10 items-center gap-2 rounded-xl border border-slate-200 bg-slate-50 px-3 text-sm text-slate-500 md:flex">
                <Search className="h-4 w-4" />
                <span>搜索人员、学院或流程节点</span>
              </div>
              <Button variant="outline" size="sm">
                <Bell className="mr-2 h-4 w-4" />
                待办 26
              </Button>
              <label className="relative">
                <select
                  className="h-9 appearance-none rounded-md border border-slate-200 bg-white pl-3 pr-8 text-sm font-medium text-slate-700 outline-none ring-blue-600 transition focus:ring-2"
                  onChange={(event) => {
                    const nextAccount = demoAccounts.find((item) => item.id === event.target.value);
                    if (nextAccount) {
                      onSwitchAccount(nextAccount);
                    }
                  }}
                  value={account.id}
                >
                  {demoAccounts.map((item) => (
                    <option key={item.id} value={item.id}>
                      {item.roleName}
                    </option>
                  ))}
                </select>
                <ChevronDown className="pointer-events-none absolute right-2 top-2.5 h-4 w-4 text-slate-500" />
              </label>
              <Button variant="ghost" size="sm" onClick={onLogout}>
                <LogOut className="mr-2 h-4 w-4" />
                退出
              </Button>
            </div>
          </div>
        </header>

        <main className="px-5 py-6 xl:px-8">{children}</main>
      </div>
    </div>
  );
}
