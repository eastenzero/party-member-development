import { Layout, Menu } from 'antd';
import { useNavigate, useLocation } from 'react-router-dom';
import { HomeOutlined, FormOutlined, UnorderedListOutlined, DashboardOutlined, ExperimentOutlined, AuditOutlined, TeamOutlined } from '@ant-design/icons';
import { useState } from 'react';
import type { PartyStage } from '@mh/shared';
import { getStageRoutePath, STAGE_META } from '../constants/stage';
import TestDataModal from './TestDataModal';

const { Sider } = Layout;

function getSelectedKey(pathname: string) {
  if (pathname.startsWith('/module/')) {
    const parts = pathname.split('/').filter(Boolean);
    if (parts.length >= 4 && parts[3] === 'form') {
      return `/module/${parts[1]}/form`;
    }
  }
  return pathname;
}

export default function AppSider() {
  const navigate = useNavigate();
  const location = useLocation();
  const [testModalOpen, setTestModalOpen] = useState(false);
  const [testModalStage, setTestModalStage] = useState<PartyStage>('ACTIVIST');

  const stageMenu = (stage: PartyStage, key: string) => {
    const routePath = getStageRoutePath(stage);
    return {
      key,
      icon: <TeamOutlined />,
      label: STAGE_META[stage].moduleName,
      children: [
        { key: `${routePath}/dashboard`, icon: <DashboardOutlined />, label: '数据看板' },
        { key: `${routePath}/list`, icon: <UnorderedListOutlined />, label: '数据列表' },
        { key: `${routePath}/approval`, icon: <AuditOutlined />, label: '审批管理' },
        { key: `${routePath}/form`, icon: <FormOutlined />, label: '新增记录' },
        { key: `test-data:${stage}`, icon: <ExperimentOutlined />, label: '测试数据' },
      ],
    };
  };

  const menuItems = [
    { key: '/overview', icon: <HomeOutlined />, label: '综合首页' },
    stageMenu('ACTIVIST', 'module-activist'),
    stageMenu('DEVELOPMENT_TARGET', 'module-development'),
    stageMenu('PROBATIONARY', 'module-probationary'),
  ];

  const handleMenuClick = (key: string) => {
    if (key.startsWith('test-data:')) {
      const stage = key.split(':')[1] as PartyStage;
      setTestModalStage(stage);
      setTestModalOpen(true);
    } else {
      navigate(key);
    }
  };

  const selectedKey = getSelectedKey(location.pathname);

  return (
    <>
      <Sider width={240} theme="light" className="gov-sider">
        <Menu
          mode="inline"
          selectedKeys={[selectedKey]}
          defaultOpenKeys={['module-activist', 'module-development', 'module-probationary']}
          style={{ height: '100%', borderRight: 0 }}
          items={menuItems}
          onClick={({ key }) => handleMenuClick(key)}
        />
      </Sider>
      <TestDataModal
        open={testModalOpen}
        stage={testModalStage}
        onClose={() => setTestModalOpen(false)}
        onSuccess={() => window.location.reload()}
      />
    </>
  );
}
