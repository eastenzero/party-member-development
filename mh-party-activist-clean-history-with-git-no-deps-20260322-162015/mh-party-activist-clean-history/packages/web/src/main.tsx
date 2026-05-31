import React from 'react';
import ReactDOM from 'react-dom/client';
import { ConfigProvider } from 'antd';
import zhCN from 'antd/locale/zh_CN';
import App from './App';
import './styles/global.css';

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <ConfigProvider 
      locale={zhCN}
      theme={{
        token: {
          colorPrimary: '#C8102E', // Deep Government Red
          borderRadius: 4, // More square, formal look
          colorLink: '#C8102E',
          colorLinkHover: '#8A0B20',
          fontFamily: `-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, 'Microsoft YaHei', sans-serif`,
          boxShadow: '0 2px 4px rgba(0,0,0,0.05)',
        },
        components: {
          Menu: {
            itemSelectedBg: 'rgba(200, 16, 46, 0.08)',
            itemSelectedColor: '#C8102E',
            itemHoverBg: 'rgba(0, 0, 0, 0.02)',
          },
          Card: {
            headerFontSize: 16,
            fontWeightStrong: 600,
          }
        },
      }}
    >
      <App />
    </ConfigProvider>
  </React.StrictMode>
);