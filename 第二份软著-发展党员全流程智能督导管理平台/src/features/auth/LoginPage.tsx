import { useMemo, useState, type FormEvent } from "react";
import { Activity, ArrowRight, Building2, KeyRound, LockKeyhole, ShieldCheck, UserRound } from "lucide-react";
import { demoAccounts } from "@/data/demoAccounts";
import { authenticateDemoAccount } from "@/lib/auth";
import type { DemoAccount } from "@/types/auth";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { StatusBadge } from "@/components/status/StatusBadge";

interface LoginPageProps {
  onLogin: (account: DemoAccount) => void;
}

export function LoginPage({ onLogin }: LoginPageProps) {
  const [selectedAccountId, setSelectedAccountId] = useState(demoAccounts[0].id);
  const [username, setUsername] = useState(demoAccounts[0].username);
  const [password, setPassword] = useState(demoAccounts[0].password);
  const [error, setError] = useState("");

  const selectedAccount = useMemo(
    () => demoAccounts.find((account) => account.id === selectedAccountId) ?? demoAccounts[0],
    [selectedAccountId],
  );

  function handleSelectAccount(account: DemoAccount) {
    setSelectedAccountId(account.id);
    setUsername(account.username);
    setPassword(account.password);
    setError("");
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const account = authenticateDemoAccount(username, password);

    if (!account) {
      setError("账号或密码不匹配，请使用下方演示账号快速填充。 ");
      return;
    }

    onLogin(account);
  }

  return (
    <div className="min-h-screen overflow-hidden bg-stone-950 text-white">
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_top_left,_rgba(185,28,28,0.45),_transparent_34%),radial-gradient(circle_at_bottom_right,_rgba(245,158,11,0.24),_transparent_36%)]" />
      <div className="relative grid min-h-screen lg:grid-cols-[1.05fr_0.95fr]">
        <section className="flex flex-col justify-between px-8 py-8 lg:px-14">
          <div className="flex items-center gap-3">
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-red-700 to-amber-500 shadow-lg shadow-red-950/40">
              <Activity className="h-7 w-7" />
            </div>
            <div>
              <p className="text-sm text-amber-100">高校组织部数字化工作台</p>
              <h1 className="text-lg font-semibold">高校发展党员工作进度追踪与督办平台</h1>
            </div>
          </div>

          <div className="my-14 max-w-3xl">
            <StatusBadge label="P1 应用骨架" tone="primary" className="border-amber-300/40 bg-amber-300/10 text-amber-100" />
            <h2 className="mt-6 text-4xl font-bold tracking-tight lg:text-6xl">让发展党员流程进度、逾期风险与责任督办一屏可见</h2>
            <p className="mt-6 max-w-2xl text-base leading-8 text-slate-300">
              平台面向校级组织部、学院党委、基层党支部和督办查看员提供差异化权限入口，首期通过前端模拟完成角色登录、菜单过滤和数据范围提示。
            </p>
            <div className="mt-8 grid gap-4 sm:grid-cols-3">
              {[
                { label: "覆盖学院", value: "8" },
                { label: "党支部", value: "24" },
                { label: "演示人员", value: "180" },
              ].map((item) => (
                <div key={item.label} className="rounded-2xl border border-white/10 bg-white/10 p-4 backdrop-blur">
                  <p className="text-3xl font-bold">{item.value}</p>
                  <p className="mt-1 text-sm text-slate-300">{item.label}</p>
                </div>
              ))}
            </div>
          </div>

          <div className="grid gap-3 text-sm text-slate-300 sm:grid-cols-3">
            <div className="flex items-center gap-2">
              <ShieldCheck className="h-4 w-4 text-blue-300" />
              前端权限模拟
            </div>
            <div className="flex items-center gap-2">
              <Building2 className="h-4 w-4 text-blue-300" />
              数据范围过滤
            </div>
            <div className="flex items-center gap-2">
              <LockKeyhole className="h-4 w-4 text-blue-300" />
              菜单权限控制
            </div>
          </div>
        </section>

        <section className="flex items-center justify-center px-5 py-10 lg:px-12">
          <Card className="w-full max-w-xl border-white/10 bg-white text-slate-950 shadow-2xl">
            <CardHeader className="pb-4">
              <CardTitle className="text-2xl">演示账号登录</CardTitle>
              <CardDescription>选择任一角色快速填充账号密码，进入后可在顶部继续切换角色验证菜单权限差异。</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid gap-3 sm:grid-cols-2">
                {demoAccounts.map((account) => {
                  const selected = account.id === selectedAccountId;
                  return (
                    <button
                      key={account.id}
                      className={`rounded-2xl border p-4 text-left transition ${selected ? "border-blue-500 bg-blue-50 ring-2 ring-blue-100" : "border-slate-200 bg-white hover:border-blue-200 hover:bg-slate-50"}`}
                      onClick={() => handleSelectAccount(account)}
                      type="button"
                    >
                      <p className="font-semibold text-slate-950">{account.roleName}</p>
                      <p className="mt-1 text-sm text-slate-500">{account.organization}</p>
                      <p className="mt-3 text-xs text-slate-400">{account.username}</p>
                    </button>
                  );
                })}
              </div>

              <form className="mt-6 space-y-4" onSubmit={handleSubmit}>
                <label className="block">
                  <span className="text-sm font-medium text-slate-700">账号</span>
                  <div className="mt-2 flex h-11 items-center gap-2 rounded-xl border border-slate-200 bg-slate-50 px-3 focus-within:border-blue-500 focus-within:ring-2 focus-within:ring-blue-100">
                    <UserRound className="h-4 w-4 text-slate-400" />
                    <input
                      className="w-full bg-transparent text-sm outline-none"
                      onChange={(event) => setUsername(event.target.value)}
                      value={username}
                    />
                  </div>
                </label>
                <label className="block">
                  <span className="text-sm font-medium text-slate-700">密码</span>
                  <div className="mt-2 flex h-11 items-center gap-2 rounded-xl border border-slate-200 bg-slate-50 px-3 focus-within:border-blue-500 focus-within:ring-2 focus-within:ring-blue-100">
                    <KeyRound className="h-4 w-4 text-slate-400" />
                    <input
                      className="w-full bg-transparent text-sm outline-none"
                      onChange={(event) => setPassword(event.target.value)}
                      type="password"
                      value={password}
                    />
                  </div>
                </label>

                {error ? <p className="rounded-xl border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p> : null}

                <Button className="h-11 w-full" type="submit">
                  进入平台
                  <ArrowRight className="ml-2 h-4 w-4" />
                </Button>
              </form>

              <div className="mt-5 rounded-xl bg-slate-50 p-4 text-sm text-slate-500">
                当前选择：<span className="font-semibold text-slate-700">{selectedAccount.name}</span>，数据范围为 {selectedAccount.dataScope.label}。
              </div>
            </CardContent>
          </Card>
        </section>
      </div>
    </div>
  );
}
