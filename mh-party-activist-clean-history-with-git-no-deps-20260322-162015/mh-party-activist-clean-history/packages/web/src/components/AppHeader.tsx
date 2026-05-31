import { Layout, Typography, Space } from 'antd';
import { BankOutlined } from '@ant-design/icons';

const { Header } = Layout;
const { Title } = Typography;

export default function AppHeader() {
  return (
    <Header className="gov-header">
      <Space size="middle">
        <BankOutlined style={{ fontSize: '32px', color: '#D4AF37' }} />
        <Title level={3} style={{ color: '#ffffff', margin: 0, letterSpacing: '2px', fontWeight: 700 }}>
          学生党员发展全流程管理平台
        </Title>
      </Space>
    </Header>
  );
}
