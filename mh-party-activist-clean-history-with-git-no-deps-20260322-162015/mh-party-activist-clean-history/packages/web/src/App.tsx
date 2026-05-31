import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { Layout } from 'antd';
import AppHeader from './components/AppHeader';
import AppSider from './components/AppSider';
import FormPage from './pages/FormPage';
import ListPage from './pages/ListPage';
import DashboardPage from './pages/DashboardPage';
import ApprovalPage from './pages/ApprovalPage';
import PlatformOverviewPage from './pages/PlatformOverviewPage';

const { Content } = Layout;

function App() {
  return (
    <BrowserRouter>
      <Layout style={{ minHeight: '100vh' }}>
        <AppHeader />
        <Layout>
          <AppSider />
          <Content style={{ padding: 24, background: '#f5f5f5' }}>
            <Routes>
              <Route path="/" element={<Navigate to="/overview" replace />} />
              <Route path="/overview" element={<PlatformOverviewPage />} />

              <Route path="/module/:stageKey/dashboard" element={<DashboardPage />} />
              <Route path="/module/:stageKey/list" element={<ListPage />} />
              <Route path="/module/:stageKey/approval" element={<ApprovalPage />} />
              <Route path="/module/:stageKey/form" element={<FormPage />} />
              <Route path="/module/:stageKey/form/:id" element={<FormPage />} />

              <Route path="*" element={<Navigate to="/overview" replace />} />
            </Routes>
          </Content>
        </Layout>
      </Layout>
    </BrowserRouter>
  );
}

export default App;
