import { useState, useEffect } from 'react';
import { message, Spin, Card, Row, Col, Statistic } from 'antd';
import { UserOutlined, RiseOutlined, CheckCircleOutlined, ClockCircleOutlined, SendOutlined, WarningOutlined } from '@ant-design/icons';
import ReactECharts from 'echarts-for-react';
import type { StatisticsOverview, GroupStatItem } from '@mh/shared';
import { useParams } from 'react-router-dom';
import { api } from '../services/api';
import { getStageFromRoute, STAGE_META } from '../constants/stage';

export default function DashboardPage() {
  const { stageKey } = useParams();
  const stage = getStageFromRoute(stageKey);
  const stageMeta = STAGE_META[stage];

  const [loading, setLoading] = useState(true);
  const [overview, setOverview] = useState<StatisticsOverview | null>(null);
  const [educationData, setEducationData] = useState<GroupStatItem[]>([]);
  const [gradeData, setGradeData] = useState<GroupStatItem[]>([]);
  const [genderData, setGenderData] = useState<GroupStatItem[]>([]);
  const [monthlyData, setMonthlyData] = useState<GroupStatItem[]>([]);

  useEffect(() => {
    fetchData();
  }, [stage]);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [overviewRes, eduRes, gradeRes, genderRes, monthlyRes] = await Promise.all([
        api.getOverview(stage),
        api.getByEducation(stage),
        api.getByGrade(stage),
        api.getByGender(stage),
        api.getMonthlyTrend(stage),
      ]);
      setOverview(overviewRes.data);
      setEducationData(eduRes.data);
      setGradeData(gradeRes.data);
      setGenderData(genderRes.data);
      setMonthlyData(monthlyRes.data);
    } catch {
      message.error('加载统计数据失败');
    } finally {
      setLoading(false);
    }
  };

  // Deep government theme colors for Echarts
  const chartColors = ['#C8102E', '#8A0B20', '#D4AF37', '#0A3D73', '#E23D28', '#A31122', '#F1B434', '#333333'];

  const pieOption = (data: GroupStatItem[], title: string) => ({
    title: { text: title, left: 'center', textStyle: { color: '#333333', fontSize: 16, fontWeight: 'bold' }, padding: [0, 0, 20, 0] },
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)', backgroundColor: 'rgba(255,255,255,0.95)', borderColor: '#E2E8F0', textStyle: { color: '#333' } },
    legend: { orient: 'horizontal', bottom: 0, itemWidth: 12, itemHeight: 12 },
    color: chartColors,
    series: [{
      type: 'pie',
      radius: ['45%', '65%'],
      center: ['50%', '48%'],
      itemStyle: {
        borderRadius: 4,
        borderColor: '#fff',
        borderWidth: 2
      },
      data: data.map(d => ({ name: d.name, value: d.value })),
      emphasis: { itemStyle: { shadowBlur: 10, shadowOffsetX: 0, shadowColor: 'rgba(0, 0, 0, 0.15)' } },
      label: { formatter: '{b}\n{c}人', color: '#666' },
    }],
  });

  const barOption = (data: GroupStatItem[], title: string) => ({
    title: { text: title, left: 'center', textStyle: { color: '#333333', fontSize: 16, fontWeight: 'bold' } },
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, backgroundColor: 'rgba(255,255,255,0.95)', borderColor: '#E2E8F0' },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', data: data.map(d => d.name), axisLine: { lineStyle: { color: '#E2E8F0' } }, axisLabel: { color: '#666' } },
    yAxis: { type: 'value', axisLine: { show: false }, splitLine: { lineStyle: { type: 'dashed', color: '#E2E8F0' } }, axisLabel: { color: '#666' } },
    series: [{
      type: 'bar',
      barWidth: '35%',
      data: data.map(d => d.value),
      itemStyle: {
        color: '#C8102E',
        borderRadius: [2, 2, 0, 0]
      },
      emphasis: {
        itemStyle: {
          color: '#8A0B20'
        }
      }
    }],
  });

  const lineOption = (data: GroupStatItem[], title: string) => ({
    title: { text: title, left: 'center', textStyle: { color: '#333333', fontSize: 16, fontWeight: 'bold' } },
    tooltip: { trigger: 'axis', backgroundColor: 'rgba(255,255,255,0.95)', borderColor: '#E2E8F0' },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', boundaryGap: false, data: data.map(d => d.name), axisLine: { lineStyle: { color: '#E2E8F0' } }, axisLabel: { color: '#666' } },
    yAxis: { type: 'value', axisLine: { show: false }, splitLine: { lineStyle: { type: 'dashed', color: '#E2E8F0' } }, axisLabel: { color: '#666' } },
    series: [{
      type: 'line',
      data: data.map(d => d.value),
      smooth: true,
      symbolSize: 8,
      areaStyle: {
        color: {
          type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [{ offset: 0, color: 'rgba(200, 16, 46, 0.3)' }, { offset: 1, color: 'rgba(200, 16, 46, 0.02)' }]
        }
      },
      itemStyle: { color: '#C8102E' },
      lineStyle: { width: 3 }
    }],
  });

  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '60vh' }}>
        <Spin size="large" />
      </div>
    );
  }

  return (
    <div className="dashboard-container">
      <div className="dashboard-header">
        <h2 className="dashboard-title">{stageMeta.moduleName}数据综合研判中心</h2>
        <div className="dashboard-subtitle">多维数据实时分析，辅助{stageMeta.shortName}管理决策</div>
      </div>
      
      <Row gutter={[24, 24]} className="stat-cards-container">
        <Col xs={24} sm={12} md={6}>
          <Card bordered={false} className="gov-stat-card accent-1">
            <Statistic title="总备案人数" value={overview?.total || 0} prefix={<UserOutlined style={{ color: '#C8102E' }} />} />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card bordered={false} className="gov-stat-card accent-2">
            <Statistic title="本月新增" value={overview?.thisMonth || 0} prefix={<RiseOutlined style={{ color: '#D4AF37' }} />} />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card bordered={false} className="gov-stat-card accent-3">
            <Statistic title="已提交" value={overview?.submitted || 0} prefix={<SendOutlined style={{ color: '#8A0B20' }} />} />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card bordered={false} className="gov-stat-card accent-4">
            <Statistic title="已通过" value={overview?.approved || 0} prefix={<CheckCircleOutlined style={{ color: '#E23D28' }} />} />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card bordered={false} className="gov-stat-card accent-2">
            <Statistic title="审批中" value={overview?.pending || 0} prefix={<ClockCircleOutlined style={{ color: '#D4AF37' }} />} />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card bordered={false} className="gov-stat-card accent-3">
            <Statistic title="异常数据" value={overview?.abnormal || 0} prefix={<WarningOutlined style={{ color: '#8A0B20' }} />} />
          </Card>
        </Col>
      </Row>

      <Row gutter={[24, 24]} style={{ marginTop: '24px' }}>
        <Col xs={24} lg={12}>
          <Card bordered={false} className="chart-card-wrapper" hoverable>
            <ReactECharts option={pieOption(educationData, '学历结构分析')} style={{ height: 350 }} />
          </Card>
        </Col>
        <Col xs={24} lg={12}>
          <Card bordered={false} className="chart-card-wrapper" hoverable>
            <ReactECharts option={barOption(gradeData, '年级分布情况')} style={{ height: 350 }} />
          </Card>
        </Col>
      </Row>

      <Row gutter={[24, 24]} style={{ marginTop: '24px' }}>
        <Col xs={24} lg={12}>
          <Card bordered={false} className="chart-card-wrapper" hoverable>
            <ReactECharts option={pieOption(genderData, '性别比例分布')} style={{ height: 350 }} />
          </Card>
        </Col>
        <Col xs={24} lg={12}>
          <Card bordered={false} className="chart-card-wrapper" hoverable>
            <ReactECharts option={lineOption(monthlyData, '月度发展趋势')} style={{ height: 350 }} />
          </Card>
        </Col>
      </Row>
    </div>
  );
}
