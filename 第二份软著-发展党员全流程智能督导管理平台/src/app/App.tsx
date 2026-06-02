import { useMemo, useState } from "react";
import {
  AlertTriangle,
  BarChart3,
  CheckCircle2,
  ClipboardCheck,
  Download,
  Eye,
  FileSpreadsheet,
  Filter,
  LockKeyhole,
  Loader2,
  RefreshCcw,
  Route,
  Search,
  ShieldAlert,
  ShieldCheck,
  UsersRound,
} from "lucide-react";
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { routes, type AppRoute } from "./router";
import { KpiCard } from "@/components/data-display/KpiCard";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { StatusBadge, type StatusBadgeTone } from "@/components/status/StatusBadge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { BottleneckNodeList } from "@/components/workflow/BottleneckNodeList";
import { CollegeStageHeatmap } from "@/components/workflow/CollegeStageHeatmap";
import { NodeDetailPanel } from "@/components/workflow/NodeDetailPanel";
import { WorkflowProcessMap } from "@/components/workflow/WorkflowProcessMap";
import { mockColleges } from "@/data/mockColleges";
import { mockReports } from "@/data/mockReports";
import { mockWorkflowStages } from "@/data/mockWorkflow";
import { LoginPage } from "@/features/auth/LoginPage";
import { getPermittedRoutes, getRouteByPath } from "@/lib/auth";
import {
  getBottleneckNodes,
  getCollegeAnalytics,
  getDashboardMetrics,
  getScopedMembers,
  getScopedSupervisionTasks,
  getStageRiskMatrix,
  getTopRiskMembers,
  getWorkflowNodeMetrics,
} from "@/lib/calculations";
import { exportLedgerReport, reportApiBaseUrl } from "@/lib/exportUtils";
import type { DemoAccount } from "@/types/auth";
import type { Member } from "@/types/member";
import type { SupervisionTask } from "@/types/supervision";

export function App() {
  const [account, setAccount] = useState<DemoAccount | null>(null);
  const [activePath, setActivePath] = useState("/");
  const permittedRoutes = useMemo(() => (account ? getPermittedRoutes(account) : []), [account]);
  const activeRoute = useMemo(() => getRouteByPath(activePath, permittedRoutes.length > 0 ? permittedRoutes : routes), [activePath, permittedRoutes]);

  if (!account) {
    return (
      <LoginPage
        onLogin={(nextAccount) => {
          const nextRoutes = getPermittedRoutes(nextAccount);
          setAccount(nextAccount);
          setActivePath(nextRoutes[0]?.path ?? "/");
        }}
      />
    );
  }

  function handleSwitchAccount(nextAccount: DemoAccount) {
    const nextRoutes = getPermittedRoutes(nextAccount);
    const canKeepPath = nextRoutes.some((route) => route.path === activePath);

    setAccount(nextAccount);
    setActivePath(canKeepPath ? activePath : nextRoutes[0]?.path ?? "/");
  }

  return (
    <AppShell
      account={account}
      activePath={activeRoute.path}
      onLogout={() => setAccount(null)}
      onNavigate={setActivePath}
      onSwitchAccount={handleSwitchAccount}
      permittedRoutes={permittedRoutes}
    >
      <RouteContent account={account} onNavigate={setActivePath} route={activeRoute} />
    </AppShell>
  );
}

interface RouteContentProps {
  account: DemoAccount;
  route: AppRoute;
  onNavigate: (path: string) => void;
}

function RouteContent({ account, route, onNavigate }: RouteContentProps) {
  if (route.id === "dashboard") {
    return <DashboardPage account={account} onNavigate={onNavigate} />;
  }

  if (route.id === "members") {
    return <MembersPage account={account} onNavigate={onNavigate} />;
  }

  if (route.id === "workflow") {
    return <WorkflowPage account={account} />;
  }

  if (route.id === "supervision") {
    return <SupervisionPage account={account} onNavigate={onNavigate} />;
  }

  if (route.id === "analytics") {
    return <AnalyticsPage account={account} />;
  }

  if (route.id === "compliance") {
    return <CompliancePage account={account} />;
  }

  if (route.id === "reports") {
    return <ReportsPage account={account} />;
  }

  if (route.id === "settings") {
    return <SettingsPage account={account} />;
  }

  return <ModulePlaceholder account={account} route={route} />;
}

interface DashboardPageProps {
  account: DemoAccount;
  onNavigate: (path: string) => void;
}

function DashboardPage({ account, onNavigate }: DashboardPageProps) {
  const scopedMembers = getScopedMembers(account);
  const metrics = getDashboardMetrics(account);
  const nodeMetrics = getWorkflowNodeMetrics(scopedMembers);
  const defaultNode = getBottleneckNodes(scopedMembers, 1)[0] ?? nodeMetrics[0] ?? null;
  const [selectedNodeId, setSelectedNodeId] = useState(defaultNode?.nodeId ?? "");
  const selectedNode = nodeMetrics.find((node) => node.nodeId === selectedNodeId) ?? defaultNode;
  const heatmapRows = getStageRiskMatrix(scopedMembers);
  const bottleneckNodes = getBottleneckNodes(scopedMembers, 5);
  const riskNodeCount = nodeMetrics.filter((node) => node.riskTotal > 0).length;

  return (
    <section className="space-y-6">
      <PageHeader
        actions={
          <>
            <Button variant="outline" onClick={() => onNavigate("/supervision")}>
              <BarChart3 className="mr-2 h-4 w-4" />
              查看督办事项
            </Button>
            <Button disabled={!account.permissions.canExport} onClick={() => onNavigate("/reports")}>
              <Download className="mr-2 h-4 w-4" />
              导出报表
            </Button>
          </>
        }
        description="围绕 5 大阶段、25 个流程节点构建进度图谱，按当前账号权限聚合节点停留、风险强度、材料完整率和督办优先级。"
        eyebrow="P4 流程图谱 / 进度督办看板"
        title="高校发展党员工作进度追踪与督办平台"
      />

      <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-4">
        <KpiCard label="全流程在库人数" value={`${metrics.total}`} change={`覆盖 ${metrics.collegeCount} 个学院 / ${metrics.branchCount} 个党支部`} icon={UsersRound} tone="primary" />
        <KpiCard label="风险节点数" value={`${riskNodeCount}`} change={`25 个节点中存在提醒、预警或逾期`} icon={Route} tone="amber" />
        <KpiCard label="逾期督办" value={`${metrics.risks.overdue}`} change={`预警 ${metrics.risks.warning} 项 / 提醒 ${metrics.risks.reminder} 项`} icon={AlertTriangle} tone="red" />
        <KpiCard label="材料完整率" value={`${metrics.materialCompletionRate}%`} change="按当前数据范围实时计算" icon={ShieldCheck} tone="green" />
      </div>

      <Card>
        <CardHeader>
          <CardTitle>五阶段二十五节点流程图谱</CardTitle>
          <CardDescription>节点大小代表停留人数，颜色代表风险等级，连线粗细代表流程承载量。</CardDescription>
        </CardHeader>
        <CardContent>
          <WorkflowProcessMap metrics={nodeMetrics} onSelectNode={setSelectedNodeId} selectedNodeId={selectedNode?.nodeId} />
        </CardContent>
      </Card>

      <div className="grid gap-6 xl:grid-cols-[minmax(320px,0.75fr)_minmax(0,1.2fr)_minmax(320px,0.75fr)]">
        <Card>
          <CardHeader>
            <CardTitle>节点督办详情</CardTitle>
            <CardDescription>点击流程节点后查看责任主体、风险分布和重点人员。</CardDescription>
          </CardHeader>
          <CardContent>
            <NodeDetailPanel node={selectedNode} />
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>学院 × 阶段风险热力矩阵</CardTitle>
            <CardDescription>按学院和流程阶段交叉定位风险集中区，颜色越深表示督办压力越高。</CardDescription>
          </CardHeader>
          <CardContent>
            <CollegeStageHeatmap rows={heatmapRows} />
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>瓶颈节点排行</CardTitle>
            <CardDescription>按逾期、预警、材料缺项和停留人数综合排序。</CardDescription>
          </CardHeader>
          <CardContent>
            <BottleneckNodeList nodes={bottleneckNodes} onSelectNode={setSelectedNodeId} selectedNodeId={selectedNode?.nodeId} />
          </CardContent>
        </Card>
      </div>
    </section>
  );
}

interface MembersPageProps {
  account: DemoAccount;
  onNavigate: (path: string) => void;
}

type ExportStatus = "idle" | "exporting" | "success" | "error";

function MembersPage({ account, onNavigate }: MembersPageProps) {
  const [query, setQuery] = useState("");
  const [collegeFilter, setCollegeFilter] = useState("全部");
  const [branchFilter, setBranchFilter] = useState("全部");
  const [stageFilter, setStageFilter] = useState("全部");
  const [riskFilter, setRiskFilter] = useState("全部");
  const [selectedMemberId, setSelectedMemberId] = useState<string | null>(null);
  const [exportStatus, setExportStatus] = useState<ExportStatus>("idle");
  const members = getScopedMembers(account);
  const metrics = getDashboardMetrics(account);
  const collegeOptions = useMemo(() => getUniqueMemberValues(members, (member) => member.college), [members]);
  const branchOptions = useMemo(
    () => getUniqueMemberValues(members.filter((member) => collegeFilter === "全部" || member.college === collegeFilter), (member) => member.branch),
    [collegeFilter, members],
  );
  const stageOptions = useMemo(() => getUniqueMemberValues(members, (member) => member.currentStage), [members]);
  const filteredMembers = useMemo(() => {
    const normalizedQuery = query.trim().toLowerCase();

    return sortMembersForLedger(
      members.filter((member) => {
        const matchesQuery =
          normalizedQuery.length === 0 ||
          [member.name, member.college, member.branch, member.major, member.currentStage, member.currentNode, member.mentor]
            .join(" ")
            .toLowerCase()
            .includes(normalizedQuery);
        const matchesCollege = collegeFilter === "全部" || member.college === collegeFilter;
        const matchesBranch = branchFilter === "全部" || member.branch === branchFilter;
        const matchesStage = stageFilter === "全部" || member.currentStage === stageFilter;
        const matchesRisk = riskFilter === "全部" || member.riskStatus === riskFilter;

        return matchesQuery && matchesCollege && matchesBranch && matchesStage && matchesRisk;
      }),
    );
  }, [branchFilter, collegeFilter, members, query, riskFilter, stageFilter]);
  const selectedMember = useMemo(
    () => filteredMembers.find((member) => member.id === selectedMemberId) ?? filteredMembers[0] ?? null,
    [filteredMembers, selectedMemberId],
  );
  const rows = filteredMembers.slice(0, 20);

  async function handleExportCurrentLedger() {
    if (!account.permissions.canExport || filteredMembers.length === 0 || exportStatus === "exporting") {
      return;
    }

    setExportStatus("exporting");

    try {
      await exportLedgerReport(filteredMembers);
      setExportStatus("success");
    } catch {
      setExportStatus("error");
    }
  }

  function handleResetFilters() {
    setQuery("");
    setCollegeFilter("全部");
    setBranchFilter("全部");
    setStageFilter("全部");
    setRiskFilter("全部");
    setSelectedMemberId(null);
    setExportStatus("idle");
  }

  return (
    <section className="space-y-6">
      <PageHeader
        actions={
          <>
            <Button variant="outline" onClick={() => onNavigate("/workflow")}>
              <Route className="mr-2 h-4 w-4" />
              查看流程节点
            </Button>
            <Button disabled={!account.permissions.canExport || filteredMembers.length === 0 || exportStatus === "exporting"} onClick={handleExportCurrentLedger}>
              {exportStatus === "exporting" ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : <Download className="mr-2 h-4 w-4" />}
              {exportStatus === "exporting" ? "正在导出" : "导出筛选台账"}
            </Button>
          </>
        }
        description="按照学院、党支部、阶段、节点和风险状态筛选发展党员人员台账，支持查看单人流程详情并导出当前筛选结果。"
        eyebrow="P3 筛选交互 / 人员流程台账"
        title="人员流程台账"
      />

      <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-4">
        <KpiCard label="筛选命中人员" value={`${filteredMembers.length}`} change={`当前权限范围 ${members.length} 人`} icon={UsersRound} tone="primary" />
        <KpiCard label="正常推进" value={`${metrics.normal}`} change={`正常率 ${metrics.normalRate}%`} icon={CheckCircle2} tone="green" />
        <KpiCard label="提醒/预警/逾期" value={`${metrics.supervision}`} change={`其中逾期 ${metrics.risks.overdue} 项`} icon={ShieldAlert} tone="amber" />
        <KpiCard label="平均材料完整率" value={`${metrics.materialCompletionRate}%`} change="由已提交/应提交材料计算" icon={ClipboardCheck} tone="primary" />
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Filter className="h-5 w-5 text-red-700" />
            台账筛选
          </CardTitle>
          <CardDescription>
            已应用 {getActiveFilterCount(query, collegeFilter, branchFilter, stageFilter, riskFilter)} 个筛选条件，当前命中 {filteredMembers.length} 条记录。
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid gap-3 xl:grid-cols-[1.5fr_1fr_1fr_1fr_1fr_auto]">
            <label className="space-y-1.5">
              <span className="text-xs font-semibold text-slate-500">关键词</span>
              <div className="relative">
                <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
                <input
                  className="h-10 w-full rounded-md border border-slate-200 bg-white pl-9 pr-3 text-sm text-slate-800 outline-none transition focus:border-red-500 focus:ring-4 focus:ring-red-100"
                  onChange={(event) => setQuery(event.target.value)}
                  placeholder="姓名、支部、专业、节点"
                  value={query}
                />
              </div>
            </label>
            <FilterSelect
              label="学院"
              onChange={(value) => {
                setCollegeFilter(value);
                setBranchFilter("全部");
              }}
              options={collegeOptions}
              value={collegeFilter}
            />
            <FilterSelect label="党支部" onChange={setBranchFilter} options={branchOptions} value={branchFilter} />
            <FilterSelect label="当前阶段" onChange={setStageFilter} options={stageOptions} value={stageFilter} />
            <FilterSelect label="风险状态" onChange={setRiskFilter} options={["正常", "提醒", "预警", "逾期"]} value={riskFilter} />
            <div className="flex items-end">
              <Button className="w-full" onClick={handleResetFilters} variant="outline">
                <RefreshCcw className="mr-2 h-4 w-4" />
                重置
              </Button>
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-2 text-sm text-slate-500">
            <StatusBadge label={account.dataScope.label} tone="primary" />
            <span>{getExportStatusText(exportStatus)}</span>
          </div>
        </CardContent>
      </Card>

      <div className="grid gap-6 xl:grid-cols-[minmax(0,1.35fr)_minmax(320px,0.65fr)]">
        <Card>
          <CardHeader>
            <CardTitle>台账明细</CardTitle>
            <CardDescription>展示当前筛选结果前 {rows.length} 条记录，可点击查看人员流程详情。</CardDescription>
          </CardHeader>
          <CardContent>
            <MemberTable members={rows} onSelectMember={setSelectedMemberId} selectedMemberId={selectedMember?.id} />
          </CardContent>
        </Card>

        <MemberDetailPanel member={selectedMember} />
      </div>

      <Card>
        <CardHeader>
          <CardTitle>报表导出衔接</CardTitle>
          <CardDescription>人员流程台账已接入 FastAPI + openpyxl 导出接口，报表中心可继续查看导出预览。</CardDescription>
        </CardHeader>
        <CardContent className="flex flex-wrap items-center justify-between gap-3 text-sm text-slate-600">
          <span>当前筛选结果将作为 Excel 导出数据源，包含姓名、学院、支部、阶段、节点、风险状态、材料完整率和更新时间。</span>
          <Button onClick={() => onNavigate("/reports")} variant="secondary">
            <FileSpreadsheet className="mr-2 h-4 w-4" />
            进入报表中心
          </Button>
        </CardContent>
      </Card>
    </section>
  );
}

function WorkflowPage({ account }: { account: DemoAccount }) {
  const members = getScopedMembers(account);
  const nodeMetrics = getWorkflowNodeMetrics(members);
  const defaultNode = getBottleneckNodes(members, 1)[0] ?? nodeMetrics[0] ?? null;
  const [selectedNodeId, setSelectedNodeId] = useState(defaultNode?.nodeId ?? "");
  const selectedNode = nodeMetrics.find((node) => node.nodeId === selectedNodeId) ?? defaultNode;
  const bottleneckNodes = getBottleneckNodes(members, 6);

  return (
    <section className="space-y-6">
      <PageHeader
        description="以固定节点图谱呈现 5 大阶段、25 个流程节点、责任主体、参考时限和当前风险分布。"
        eyebrow="P4 流程图谱 / 5 大阶段 25 节点"
        title="全流程追踪"
      />

      <Card>
        <CardHeader>
          <CardTitle>发展党员全流程节点作战图</CardTitle>
          <CardDescription>从递交申请书到党员档案归档，逐节点展示当前停留人数、风险强度和材料完整率。</CardDescription>
        </CardHeader>
        <CardContent>
          <WorkflowProcessMap metrics={nodeMetrics} onSelectNode={setSelectedNodeId} selectedNodeId={selectedNode?.nodeId} variant="full" />
        </CardContent>
      </Card>

      <div className="grid gap-6 xl:grid-cols-[minmax(360px,0.7fr)_minmax(0,1.3fr)]">
        <Card>
          <CardHeader>
            <CardTitle>选中节点说明</CardTitle>
            <CardDescription>节点责任、材料清单和当前风险人员。</CardDescription>
          </CardHeader>
          <CardContent>
            <NodeDetailPanel node={selectedNode} />
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>流程瓶颈优先处理清单</CardTitle>
            <CardDescription>辅助校级组织部和学院党委确定督办顺序。</CardDescription>
          </CardHeader>
          <CardContent>
            <BottleneckNodeList nodes={bottleneckNodes} onSelectNode={setSelectedNodeId} selectedNodeId={selectedNode?.nodeId} />
          </CardContent>
        </Card>
      </div>
    </section>
  );
}

interface SupervisionPageProps {
  account: DemoAccount;
  onNavigate: (path: string) => void;
}

function SupervisionPage({ account, onNavigate }: SupervisionPageProps) {
  const tasks = getScopedSupervisionTasks(account);
  const overdue = tasks.filter((task) => task.level === "逾期").length;
  const warning = tasks.filter((task) => task.level === "预警").length;
  const reminder = tasks.filter((task) => task.level === "提醒").length;
  const rows = [...tasks].sort((left, right) => right.overdueDays - left.overdueDays).slice(0, 12);

  return (
    <section className="space-y-6">
      <PageHeader
        actions={
          <Button variant="outline" onClick={() => onNavigate("/compliance")}>
            <ClipboardCheck className="mr-2 h-4 w-4" />
            合规风险自查
          </Button>
        }
        description="集中处理提醒、预警和逾期事项，按照节点到期时间、材料完整率和责任范围辅助督办闭环。"
        eyebrow="P2 逾期规则 / 督办中心"
        title="逾期督办中心"
      />

      <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-4">
        <KpiCard label="督办事项总数" value={`${tasks.length}`} change={account.dataScope.label} icon={ShieldAlert} tone="amber" />
        <KpiCard label="已逾期" value={`${overdue}`} change="超过校内配置阈值" icon={AlertTriangle} tone="red" />
        <KpiCard label="预警事项" value={`${warning}`} change="距离节点时限较近" icon={BarChart3} tone="amber" />
        <KpiCard label="提醒事项" value={`${reminder}`} change="需支部及时补齐材料" icon={CheckCircle2} tone="primary" />
      </div>

      <Card>
        <CardHeader>
          <CardTitle>督办任务清单</CardTitle>
          <CardDescription>按逾期天数倒序排列，便于优先处理高风险节点。</CardDescription>
        </CardHeader>
        <CardContent className="space-y-3">
          {rows.map((task) => (
            <SupervisionTaskCard key={task.id} task={task} />
          ))}
        </CardContent>
      </Card>
    </section>
  );
}

function AnalyticsPage({ account }: { account: DemoAccount }) {
  const members = getScopedMembers(account);
  const analytics = getCollegeAnalytics(members);

  return (
    <section className="space-y-6">
      <PageHeader
        description="横向比较学院发展党员流程推进质量，重点观察风险事项、正常推进率和材料完整率差异。"
        eyebrow="P2 统计聚合 / 学院对比"
        title="学院对比分析"
      />

      <Card>
        <CardHeader>
          <CardTitle>学院人员与风险对比</CardTitle>
          <CardDescription>柱状图同时展示人员规模与风险事项数量。</CardDescription>
        </CardHeader>
        <CardContent className="h-96">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={analytics} margin={{ top: 8, right: 24, left: 0, bottom: 72 }}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="college" interval={0} angle={-28} textAnchor="end" tickLine={false} axisLine={false} height={90} />
              <YAxis tickLine={false} axisLine={false} />
              <Tooltip cursor={{ fill: "rgba(153, 27, 27, 0.08)" }} />
              <Legend />
              <Bar dataKey="total" name="人员总数" fill="#991b1b" radius={[8, 8, 0, 0]} />
              <Bar dataKey="riskTotal" name="风险事项" fill="#d97706" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>学院统计表</CardTitle>
          <CardDescription>为后续学院月报和专项督办报告提供数据基础。</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="overflow-hidden rounded-xl border border-slate-200">
            <table className="w-full min-w-[760px] text-left text-sm">
              <thead className="bg-slate-50 text-xs font-semibold uppercase tracking-wide text-slate-500">
                <tr>
                  <th className="px-4 py-3">学院</th>
                  <th className="px-4 py-3">人员总数</th>
                  <th className="px-4 py-3">正常推进</th>
                  <th className="px-4 py-3">风险事项</th>
                  <th className="px-4 py-3">逾期事项</th>
                  <th className="px-4 py-3">正常率</th>
                  <th className="px-4 py-3">材料完整率</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 bg-white">
                {analytics.map((item) => (
                  <tr key={item.college} className="text-slate-700">
                    <td className="px-4 py-3 font-semibold text-slate-950">{item.college}</td>
                    <td className="px-4 py-3">{item.total}</td>
                    <td className="px-4 py-3">{item.normal}</td>
                    <td className="px-4 py-3">{item.riskTotal}</td>
                    <td className="px-4 py-3">{item.overdue}</td>
                    <td className="px-4 py-3">{item.normalRate}%</td>
                    <td className="px-4 py-3">{item.completion}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>
    </section>
  );
}

function CompliancePage({ account }: { account: DemoAccount }) {
  const members = getScopedMembers(account);
  const riskMembers = getTopRiskMembers(members, 10);
  const materialRisks = members.filter((member) => member.materialCompletionRate < 85).length;
  const overdueRisks = members.filter((member) => member.riskStatus === "逾期").length;

  return (
    <section className="space-y-6">
      <PageHeader
        description="只做流程时限、材料完整度和节点滞留的程序性辅助检查，不替代党组织政治审查和组织判断。"
        eyebrow="P2 规则口径 / 合规自查"
        title="合规风险自查"
      />

      <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-4">
        <KpiCard label="流程节点口径" value="25" change="覆盖 5 大阶段" icon={Route} tone="primary" />
        <KpiCard label="材料缺项风险" value={`${materialRisks}`} change="材料完整率低于 85%" icon={ClipboardCheck} tone="amber" />
        <KpiCard label="节点逾期风险" value={`${overdueRisks}`} change="按校内阈值识别" icon={AlertTriangle} tone="red" />
        <KpiCard label="当前检查范围" value={`${members.length}`} change={account.dataScope.label} icon={ShieldCheck} tone="green" />
      </div>

      <div className="grid gap-6 xl:grid-cols-[0.8fr_1.2fr]">
        <Card>
          <CardHeader>
            <CardTitle>规则检查项</CardTitle>
            <CardDescription>采用真实流程节点结合校内可配置阈值。</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            <RuleRow title="节点办理时限" value="提醒 1-6 天 / 预警 7-14 天 / 逾期 15 天以上" />
            <RuleRow title="材料完整度" value="按应提交材料与已提交材料计算百分比" />
            <RuleRow title="数据范围" value="按校级、学院、支部和风险查看员分别过滤" />
            <RuleRow title="报表衔接" value="风险清单可进入后端 Excel 导出流程" />
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>重点风险人员</CardTitle>
            <CardDescription>按风险等级和逾期天数排序。</CardDescription>
          </CardHeader>
          <CardContent>
            <MemberTable members={riskMembers} compact />
          </CardContent>
        </Card>
      </div>
    </section>
  );
}

function ReportsPage({ account }: { account: DemoAccount }) {
  const [exportStatus, setExportStatus] = useState<ExportStatus>("idle");
  const members = getScopedMembers(account);
  const tasks = getScopedSupervisionTasks(account);

  async function handleExportLedger() {
    if (!account.permissions.canExport || exportStatus === "exporting") {
      return;
    }

    setExportStatus("exporting");

    try {
      await exportLedgerReport(members);
      setExportStatus("success");
    } catch {
      setExportStatus("error");
    }
  }

  return (
    <section className="space-y-6">
      <PageHeader
        description="前端基于当前权限范围准备报表数据，后端 FastAPI + openpyxl 提供人员流程台账 Excel 导出接口。"
        eyebrow="P3 报表口径 / Excel 导出"
        title="统计报表导出"
      />

      <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-4">
        {mockReports.map((report) => (
          <Card key={report.id} className="flex flex-col">
            <CardHeader>
              <div className="flex items-start justify-between gap-3">
                <div>
                  <CardTitle>{report.name}</CardTitle>
                  <CardDescription className="mt-2">{report.description}</CardDescription>
                </div>
                <StatusBadge label={report.updateFrequency} tone="primary" />
              </div>
            </CardHeader>
            <CardContent className="mt-auto space-y-4">
              <div className="space-y-2 text-sm text-slate-600">
                <p>责任部门：{report.owner}</p>
                <p>推荐范围：{report.recommendedScope}</p>
              </div>
              <Button className="w-full" disabled={!account.permissions.canExport || report.type !== "ledger" || exportStatus === "exporting"} onClick={handleExportLedger}>
                {report.type === "ledger" && exportStatus === "exporting" ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : <Download className="mr-2 h-4 w-4" />}
                {!account.permissions.canExport ? "无导出权限" : report.type === "ledger" ? (exportStatus === "exporting" ? "正在导出" : "导出 Excel") : "待后端接入"}
              </Button>
            </CardContent>
          </Card>
        ))}
      </div>

      <Card>
        <CardHeader>
          <CardTitle>导出数据预览</CardTitle>
          <CardDescription>
            当前范围含 {members.length} 条人员台账、{tasks.length} 条督办事项；后端接口：{reportApiBaseUrl}/api/reports/ledger/export；{getExportStatusText(exportStatus)}
          </CardDescription>
        </CardHeader>
        <CardContent>
          <MemberTable members={members.slice(0, 8)} compact />
        </CardContent>
      </Card>
    </section>
  );
}

function SettingsPage({ account }: { account: DemoAccount }) {
  return (
    <section className="space-y-6">
      <PageHeader
        description="维护校内提醒阈值、流程节点口径、材料清单和账号权限模拟规则，为 P2 风险计算提供配置说明。"
        eyebrow="P2 规则配置 / 校内口径"
        title="规则配置"
      />

      <div className="grid gap-6 xl:grid-cols-[0.9fr_1.1fr]">
        <Card>
          <CardHeader>
            <CardTitle>当前账号能力</CardTitle>
            <CardDescription>校级管理员可维护规则，其他角色仅查看已发布口径。</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            <CapabilityRow enabled={account.permissions.canConfigureRules} label="流程节点规则配置" />
            <CapabilityRow enabled={account.permissions.canConfigureRules} label="材料完整率口径维护" />
            <CapabilityRow enabled={account.permissions.canConfigureRules} label="逾期阈值配置" />
            <CapabilityRow enabled={account.permissions.canViewRiskDetails} label="风险明细查看" />
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>规则参数</CardTitle>
            <CardDescription>当前 P2 使用前端配置模拟，后续可迁移到后端配置表。</CardDescription>
          </CardHeader>
          <CardContent className="grid gap-3 md:grid-cols-2">
            <RuleRow title="提醒阈值" value="节点超期 1-6 天" />
            <RuleRow title="预警阈值" value="节点超期 7-14 天" />
            <RuleRow title="逾期阈值" value="节点超期 15 天及以上" />
            <RuleRow title="材料风险" value="材料完整率低于 85%" />
            <RuleRow title="组织范围" value={`${mockColleges.length} 个学院 / ${mockColleges.reduce((sum, college) => sum + college.branches.length, 0)} 个党支部`} />
            <RuleRow title="流程模型" value={`${mockWorkflowStages.length} 大阶段 / ${mockWorkflowStages.reduce((sum, stage) => sum + stage.nodes.length, 0)} 个节点`} />
          </CardContent>
        </Card>
      </div>
    </section>
  );
}

interface ModulePlaceholderProps {
  account: DemoAccount;
  route: AppRoute;
}

function ModulePlaceholder({ account, route }: ModulePlaceholderProps) {
  const RouteIcon = route.icon;

  return (
    <section className="space-y-6">
      <PageHeader description={route.description} eyebrow={`P2 数据接入 / ${route.section}`} title={route.label} />

      <div className="grid gap-5 xl:grid-cols-[1fr_0.8fr]">
        <Card>
          <CardHeader>
            <div className="flex items-center gap-3">
              <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-red-50 text-red-700 ring-1 ring-red-100">
                <RouteIcon className="h-6 w-6" />
              </div>
              <div>
                <CardTitle>{route.label}模块</CardTitle>
                <CardDescription>当前模块已纳入 P2 数据模型，后续继续补充深度交互。</CardDescription>
              </div>
            </div>
          </CardHeader>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>当前账号能力</CardTitle>
            <CardDescription>用于说明不同角色的菜单和操作权限差异。</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            <CapabilityRow enabled={account.permissions.canExport} label="统计报表导出" />
            <CapabilityRow enabled={account.permissions.canConfigureRules} label="规则配置维护" />
            <CapabilityRow enabled={account.permissions.canViewRiskDetails} label="风险明细查看" />
            <CapabilityRow enabled={account.permissions.routeIds.includes(route.id)} label={`${route.label}访问权限`} />
          </CardContent>
        </Card>
      </div>
    </section>
  );
}

interface MemberTableProps {
  members: Member[];
  compact?: boolean;
  selectedMemberId?: string;
  onSelectMember?: (memberId: string) => void;
}

interface FilterSelectProps {
  label: string;
  options: string[];
  value: string;
  onChange: (value: string) => void;
}

function FilterSelect({ label, options, value, onChange }: FilterSelectProps) {
  return (
    <label className="space-y-1.5">
      <span className="text-xs font-semibold text-slate-500">{label}</span>
      <select
        className="h-10 w-full rounded-md border border-slate-200 bg-white px-3 text-sm text-slate-800 outline-none transition focus:border-red-500 focus:ring-4 focus:ring-red-100"
        onChange={(event) => onChange(event.target.value)}
        value={value}
      >
        <option value="全部">全部</option>
        {options.map((option) => (
          <option key={option} value={option}>
            {option}
          </option>
        ))}
      </select>
    </label>
  );
}

function MemberDetailPanel({ member }: { member: Member | null }) {
  if (!member) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>人员详情</CardTitle>
          <CardDescription>当前筛选条件下暂无可查看人员。</CardDescription>
        </CardHeader>
      </Card>
    );
  }

  const stageProgress = Math.round((member.currentStageOrder / mockWorkflowStages.length) * 100);

  return (
    <Card className="overflow-hidden">
      <div className="h-1.5 bg-red-700" />
      <CardHeader>
        <div className="flex items-start justify-between gap-3">
          <div>
            <CardTitle>{member.name}</CardTitle>
            <CardDescription className="mt-2">
              {member.college} / {member.branch}
            </CardDescription>
          </div>
          <StatusBadge label={member.riskStatus} tone={getRiskTone(member.riskStatus)} />
        </div>
      </CardHeader>
      <CardContent className="space-y-5">
        <div className="rounded-xl border border-red-100 bg-red-50 p-4">
          <div className="flex items-center justify-between text-sm">
            <span className="font-semibold text-red-950">{member.currentStage}</span>
            <span className="text-red-700">第 {member.currentStageOrder} / {mockWorkflowStages.length} 阶段</span>
          </div>
          <div className="mt-3 h-2 overflow-hidden rounded-full bg-white">
            <div className="h-full rounded-full bg-red-700" style={{ width: `${stageProgress}%` }} />
          </div>
          <p className="mt-3 text-sm text-red-700">当前节点：{member.currentNode}</p>
        </div>

        <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-1 2xl:grid-cols-2">
          <DetailField label="年级专业" value={member.major} />
          <DetailField label="培养联系人" value={member.mentor} />
          <DetailField label="责任主体" value={member.responsibleRole} />
          <DetailField label="入库日期" value={member.joinedAt} />
          <DetailField label="节点期限" value={member.nodeDueDate} />
          <DetailField label="最近更新" value={member.lastUpdated} />
        </div>

        <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
          <div className="flex items-center justify-between gap-3 text-sm">
            <span className="font-semibold text-slate-950">材料完整率</span>
            <span className="text-slate-600">
              {member.materialsSubmitted}/{member.materialsRequired} 项
            </span>
          </div>
          <div className="mt-3 h-2 overflow-hidden rounded-full bg-slate-200">
            <div className="h-full rounded-full bg-emerald-500" style={{ width: `${member.materialCompletionRate}%` }} />
          </div>
          <p className="mt-3 text-sm text-slate-600">完整率 {member.materialCompletionRate}%</p>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-4">
          <p className="text-sm font-semibold text-slate-950">督办提示</p>
          <p className="mt-2 text-sm leading-6 text-slate-500">{getMemberRiskDescription(member)}</p>
        </div>
      </CardContent>
    </Card>
  );
}

function DetailField({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-3">
      <p className="text-xs font-semibold text-slate-500">{label}</p>
      <p className="mt-1 text-sm font-medium text-slate-900">{value}</p>
    </div>
  );
}

function MemberTable({ members, compact = false, selectedMemberId, onSelectMember }: MemberTableProps) {
  return (
    <div className="overflow-hidden rounded-xl border border-slate-200">
      <table className="w-full min-w-[920px] text-left text-sm">
        <thead className="bg-slate-50 text-xs font-semibold uppercase tracking-wide text-slate-500">
          <tr>
            <th className="px-4 py-3">姓名</th>
            <th className="px-4 py-3">学院/支部</th>
            <th className="px-4 py-3">年级专业</th>
            <th className="px-4 py-3">当前阶段</th>
            <th className="px-4 py-3">当前节点</th>
            <th className="px-4 py-3">风险状态</th>
            <th className="px-4 py-3">材料完整率</th>
            {!compact ? <th className="px-4 py-3">节点期限</th> : null}
            {onSelectMember ? <th className="px-4 py-3">操作</th> : null}
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-200 bg-white">
          {members.map((member) => {
            const isSelected = selectedMemberId === member.id;

            return (
              <tr key={member.id} className={isSelected ? "bg-red-50 text-slate-800" : "text-slate-700"}>
                <td className="px-4 py-3 font-semibold text-slate-950">{member.name}</td>
                <td className="px-4 py-3">
                  <p className="font-medium text-slate-800">{member.college}</p>
                  <p className="mt-1 text-xs text-slate-500">{member.branch}</p>
                </td>
                <td className="px-4 py-3">{member.major}</td>
                <td className="px-4 py-3">{member.currentStage}</td>
                <td className="px-4 py-3">{member.currentNode}</td>
                <td className="px-4 py-3">
                  <StatusBadge label={member.riskStatus} tone={getRiskTone(member.riskStatus)} />
                </td>
                <td className="px-4 py-3">
                  <div className="flex items-center gap-3">
                    <div className="h-2 w-20 overflow-hidden rounded-full bg-slate-200">
                      <div className="h-full rounded-full bg-emerald-500" style={{ width: `${member.materialCompletionRate}%` }} />
                    </div>
                    <span>{member.materialCompletionRate}%</span>
                  </div>
                </td>
                {!compact ? <td className="px-4 py-3">{member.riskStatus === "正常" ? member.nodeDueDate : `超期 ${member.overdueDays} 天`}</td> : null}
                {onSelectMember ? (
                  <td className="px-4 py-3">
                    <Button onClick={() => onSelectMember(member.id)} size="sm" variant={isSelected ? "secondary" : "outline"}>
                      <Eye className="mr-2 h-4 w-4" />
                      详情
                    </Button>
                  </td>
                ) : null}
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

function SupervisionTaskCard({ task }: { task: SupervisionTask }) {
  return (
    <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h3 className="text-sm font-semibold text-slate-950">{task.title}</h3>
          <p className="mt-2 text-sm text-slate-500">
            {task.memberName} / {task.college} / {task.branch}
          </p>
        </div>
        <StatusBadge label={task.level} tone={getRiskTone(task.level)} />
      </div>
      <div className="mt-3 grid gap-2 text-xs text-slate-500 md:grid-cols-3">
        <span>{task.currentStage} / {task.currentNode}</span>
        <span>到期日：{task.dueDate}</span>
        <span>材料完整率：{task.materialCompletionRate}%</span>
      </div>
    </div>
  );
}

interface CapabilityRowProps {
  enabled: boolean;
  label: string;
}

function CapabilityRow({ enabled, label }: CapabilityRowProps) {
  return (
    <div className="flex items-center justify-between rounded-xl border border-slate-200 bg-slate-50 px-4 py-3">
      <div className="flex items-center gap-2 text-sm font-medium text-slate-700">
        <LockKeyhole className="h-4 w-4 text-slate-400" />
        {label}
      </div>
      <StatusBadge label={enabled ? "已授权" : "未授权"} tone={enabled ? "green" : "slate"} />
    </div>
  );
}

function RuleRow({ title, value }: { title: string; value: string }) {
  return (
    <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
      <p className="text-sm font-semibold text-slate-950">{title}</p>
      <p className="mt-2 text-sm leading-6 text-slate-500">{value}</p>
    </div>
  );
}

function getRiskTone(status: Member["riskStatus"] | SupervisionTask["level"]): StatusBadgeTone {
  if (status === "逾期") {
    return "red";
  }

  if (status === "预警") {
    return "amber";
  }

  if (status === "提醒") {
    return "primary";
  }

  return "green";
}

function getUniqueMemberValues(members: Member[], selector: (member: Member) => string) {
  return Array.from(new Set(members.map(selector))).sort((left, right) => left.localeCompare(right, "zh-CN"));
}

function sortMembersForLedger(members: Member[]) {
  const riskWeight: Record<Member["riskStatus"], number> = { 逾期: 4, 预警: 3, 提醒: 2, 正常: 1 };

  return [...members].sort((left, right) => {
    const riskDiff = riskWeight[right.riskStatus] - riskWeight[left.riskStatus];
    if (riskDiff !== 0) {
      return riskDiff;
    }

    const overdueDiff = right.overdueDays - left.overdueDays;
    if (overdueDiff !== 0) {
      return overdueDiff;
    }

    return left.currentStageOrder - right.currentStageOrder;
  });
}

function getActiveFilterCount(...values: string[]) {
  return values.filter((value) => value.trim() !== "" && value !== "全部").length;
}

function getExportStatusText(status: ExportStatus) {
  if (status === "exporting") {
    return "正在请求后端生成 Excel 文件，请勿重复点击。";
  }

  if (status === "success") {
    return "导出成功，浏览器已开始下载人员流程台账。";
  }

  if (status === "error") {
    return "导出失败，请确认后端服务已在 8000 端口启动。";
  }

  return "可按当前筛选结果导出 Excel 台账。";
}

function getMemberRiskDescription(member: Member) {
  if (member.riskStatus === "逾期") {
    return `当前节点已超期 ${member.overdueDays} 天，建议优先联系 ${member.responsibleRole} 核查原因并补齐流程材料。`;
  }

  if (member.riskStatus === "预警") {
    return `当前节点接近校内预警阈值，已超期 ${member.overdueDays} 天，建议在节点期限前完成复核。`;
  }

  if (member.riskStatus === "提醒") {
    return `当前节点需持续跟进，已超期 ${member.overdueDays} 天，可由培养联系人提醒补充材料。`;
  }

  return "当前流程推进正常，材料完整率和节点期限均处于可控范围。";
}
