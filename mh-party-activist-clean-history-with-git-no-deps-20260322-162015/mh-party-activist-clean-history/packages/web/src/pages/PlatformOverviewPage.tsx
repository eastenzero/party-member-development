import { useEffect, useState } from 'react';
import { Card, Col, Row, Statistic, Spin, message, Button, Space } from 'antd';
import { UsergroupAddOutlined, RiseOutlined, ClockCircleOutlined, CheckCircleOutlined, WarningOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import type { PlatformOverview } from '@mh/shared';
import { api } from '../services/api';
import { getStageRoutePath } from '../constants/stage';

export default function PlatformOverviewPage() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [overview, setOverview] = useState<PlatformOverview | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      try {
        const res = await api.getPlatformOverview();
        setOverview(res.data);
      } catch {
        message.error('加载综合首页数据失败');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  if (loading) {
    return (
      <div style={{ minHeight: '60vh', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <Spin size="large" />
      </div>
    );
  }

  return (
    <div className="page-container">
      <div className="page-title">综合首页</div>

      <Row gutter={[16, 16]}>
        <Col xs={24} sm={12} md={8} lg={6}>
          <Card className="gov-stat-card accent-1" bordered={false}>
            <Statistic title="平台总人数" value={overview?.total || 0} prefix={<UsergroupAddOutlined style={{ color: '#C8102E' }} />} />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={8} lg={6}>
          <Card className="gov-stat-card accent-2" bordered={false}>
            <Statistic title="本月新增" value={overview?.thisMonth || 0} prefix={<RiseOutlined style={{ color: '#D4AF37' }} />} />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={8} lg={6}>
          <Card className="gov-stat-card accent-3" bordered={false}>
            <Statistic title="审批中" value={overview?.pending || 0} prefix={<ClockCircleOutlined style={{ color: '#8A0B20' }} />} />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={8} lg={6}>
          <Card className="gov-stat-card accent-4" bordered={false}>
            <Statistic title="已通过" value={overview?.approved || 0} prefix={<CheckCircleOutlined style={{ color: '#E23D28' }} />} />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={8} lg={6}>
          <Card className="gov-stat-card accent-2" bordered={false}>
            <Statistic title="异常数据" value={overview?.abnormal || 0} prefix={<WarningOutlined style={{ color: '#D4AF37' }} />} />
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]} style={{ marginTop: 24 }}>
        {(overview?.stages || []).map((item) => (
          <Col xs={24} md={8} key={item.stage}>
            <Card title={item.label} className="chart-card-wrapper" bordered={false}>
              <Space direction="vertical" size={12} style={{ width: '100%' }}>
                <Statistic title="总人数" value={item.total} />
                <Statistic title="本月新增" value={item.thisMonth} />
                <Statistic title="待审批" value={item.pending} />
                <Statistic title="已通过" value={item.approved} />
                <Space>
                  <Button type="primary" onClick={() => navigate(`${getStageRoutePath(item.stage)}/dashboard`)}>
                    查看看板
                  </Button>
                  <Button onClick={() => navigate(`${getStageRoutePath(item.stage)}/list`)}>
                    进入列表
                  </Button>
                </Space>
              </Space>
            </Card>
          </Col>
        ))}
      </Row>
    </div>
  );
}
