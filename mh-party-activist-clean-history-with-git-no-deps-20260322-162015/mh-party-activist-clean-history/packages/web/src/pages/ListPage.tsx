import { useState, useEffect } from 'react';
import { Table, Button, Space, Input, Select, Popconfirm, message, Tag } from 'antd';
import { PlusOutlined, EditOutlined, DeleteOutlined, DownloadOutlined, UploadOutlined, SearchOutlined, SendOutlined } from '@ant-design/icons';
import { useNavigate, useParams } from 'react-router-dom';
import type { Activist } from '@mh/shared';
import { EDUCATION_LEVELS, GENDERS } from '@mh/shared';
import { api } from '../services/api';
import type { ColumnsType } from 'antd/es/table';
import ImportModal from '../components/ImportModal';
import { getStageFromRoute, getStageRoutePath, STAGE_META } from '../constants/stage';

export default function ListPage() {
  const { stageKey } = useParams();
  const stage = getStageFromRoute(stageKey);
  const stageMeta = STAGE_META[stage];
  const routePath = getStageRoutePath(stage);

  const navigate = useNavigate();
  const [data, setData] = useState<Activist[]>([]);
  const [loading, setLoading] = useState(false);
  const [pagination, setPagination] = useState({ page: 1, pageSize: 20, total: 0 });
  const [filters, setFilters] = useState<Record<string, string | undefined>>({});
  const [importModalOpen, setImportModalOpen] = useState(false);
  const [selectedRowKeys, setSelectedRowKeys] = useState<number[]>([]);

  const fetchData = async () => {
    setLoading(true);
    try {
      const res = await api.getActivists({ stage, ...filters, page: pagination.page, pageSize: pagination.pageSize });
      setData(res.data.list);
      setPagination(prev => ({ ...prev, total: res.data.total }));
    } catch {
      message.error('获取数据失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [pagination.page, pagination.pageSize, filters, stage]);

  const handleDelete = async (id: number) => {
    try {
      await api.deleteActivist(id, stage);
      message.success('删除成功');
      fetchData();
    } catch {
      message.error('删除失败');
    }
  };

  const handleBatchDelete = async () => {
    if (selectedRowKeys.length === 0) {
      message.warning('请先选择要删除的记录');
      return;
    }
    try {
      const res = await api.batchDelete(selectedRowKeys, stage);
      message.success(res.message);
      setSelectedRowKeys([]);
      fetchData();
    } catch {
      message.error('批量删除失败');
    }
  };

  const handleExport = async () => {
    try {
      await api.exportActivists(stage);
      message.success('导出成功');
    } catch {
      message.error('导出失败');
    }
  };

  const handleSubmitApproval = async (id: number) => {
    try {
      await api.submitForApproval(id, stage);
      message.success('已提交审批');
      fetchData();
    } catch {
      message.error('提交审批失败');
    }
  };

  const statusConfig: Record<string, { color: string; text: string }> = {
    DRAFT: { color: 'default', text: '草稿' },
    PENDING: { color: 'processing', text: '待审批' },
    APPROVED: { color: 'success', text: '已通过' },
    REJECTED: { color: 'error', text: '已驳回' },
    RETURNED: { color: 'warning', text: '已退回' },
  };

  const columns: ColumnsType<Activist> = [
    { title: '序号', dataIndex: 'id', width: 60 },
    { title: '姓名', dataIndex: 'name', width: 80 },
    { 
      title: '性别', 
      dataIndex: 'gender', 
      width: 60,
      render: (v: string) => v === 'MALE' ? '男' : '女'
    },
    { 
      title: '出生日期', 
      dataIndex: 'birthDate', 
      width: 100,
      render: (v: string) => v ? new Date(v).toLocaleDateString('zh-CN') : ''
    },
    { title: '民族', dataIndex: 'ethnicity', width: 60 },
    { title: '籍贯', dataIndex: 'nativePlace', width: 100 },
    { title: '专业', dataIndex: 'major', width: 120 },
    { title: '年级', dataIndex: 'grade', width: 60 },
    { title: '班级', dataIndex: 'classNo', width: 60 },
    { 
      title: '学历', 
      dataIndex: 'educationLevel', 
      width: 100,
      render: (v: string) => {
        const map: Record<string, string> = { UNDERGRADUATE: '本科', MASTER: '硕士', DOCTOR: '博士' };
        return map[v] || v;
      }
    },
    { title: '职务', dataIndex: 'position', width: 80 },
    { 
      title: '申请时间', 
      dataIndex: 'applicationDate', 
      width: 100,
      render: (v: string) => v ? new Date(v).toLocaleDateString('zh-CN') : ''
    },
    { 
      title: '确定时间', 
      dataIndex: 'activistDate', 
      width: 100,
      render: (v: string) => v ? new Date(v).toLocaleDateString('zh-CN') : ''
    },
    { title: '成绩', dataIndex: 'trainingScore', width: 60 },
    {
      title: '校验',
      dataIndex: 'validationStatus',
      width: 70,
      render: (v: string) => {
        const colorMap: Record<string, string> = { PASSED: 'green', WARNING: 'orange', FAILED: 'red' };
        const textMap: Record<string, string> = { PASSED: '通过', WARNING: '警告', FAILED: '失败' };
        return <Tag color={colorMap[v]}>{textMap[v]}</Tag>;
      }
    },
    {
      title: '流程状态',
      dataIndex: 'approvalStatus',
      width: 90,
      render: (v: string) => {
        const cfg = statusConfig[v] || { color: 'default', text: v };
        return <Tag color={cfg.color}>{cfg.text}</Tag>;
      },
    },
    {
      title: '测试',
      dataIndex: 'isTestData',
      width: 60,
      render: (v: boolean) => v ? <Tag color="purple">测试</Tag> : null
    },
    {
      title: '操作',
      width: 100,
      fixed: 'right',
      render: (_: unknown, record: Activist) => (
        <Space size="small">
          <Button type="link" size="small" icon={<EditOutlined />} onClick={() => navigate(`${routePath}/form/${record.id}`)} />
          {['DRAFT', 'RETURNED', 'REJECTED'].includes(record.approvalStatus) && (
            <Button type="link" size="small" icon={<SendOutlined />} onClick={() => handleSubmitApproval(record.id)} />
          )}
          <Popconfirm title="确认删除？" onConfirm={() => handleDelete(record.id)}>
            <Button type="link" size="small" danger icon={<DeleteOutlined />} />
          </Popconfirm>
        </Space>
      ),
    },
  ];

  return (
    <div className="page-container">
      <div className="page-title">{stageMeta.shortName}数据列表</div>
      
      <Space style={{ marginBottom: 16 }} wrap>
        <Input
          placeholder="搜索姓名"
          prefix={<SearchOutlined />}
          allowClear
          onChange={(e) => setFilters(prev => ({ ...prev, name: e.target.value || undefined }))}
          style={{ width: 150 }}
        />
        <Select
          placeholder="性别"
          allowClear
          style={{ width: 100 }}
          onChange={(v) => setFilters(prev => ({ ...prev, gender: v }))}
          options={GENDERS.map(g => ({ label: g.label, value: g.value }))}
        />
        <Select
          placeholder="流程状态"
          allowClear
          style={{ width: 120 }}
          value={filters.approvalStatus}
          onChange={(v) => setFilters(prev => ({ ...prev, approvalStatus: v }))}
          options={Object.entries(statusConfig).map(([value, cfg]) => ({ label: cfg.text, value }))}
        />
        <Select
          placeholder="学历"
          allowClear
          style={{ width: 120 }}
          onChange={(v) => setFilters(prev => ({ ...prev, educationLevel: v }))}
          options={EDUCATION_LEVELS.map(e => ({ label: e.label, value: e.value }))}
        />
        <Button type="primary" icon={<PlusOutlined />} onClick={() => navigate(`${routePath}/form`)}>
          新增记录
        </Button>
        <Button icon={<DownloadOutlined />} onClick={handleExport}>
          导出 Excel
        </Button>
        <Button icon={<UploadOutlined />} onClick={() => setImportModalOpen(true)}>
          导入 Excel
        </Button>
        {selectedRowKeys.length > 0 && (
          <Popconfirm
            title="确认批量删除"
            description={`将删除 ${selectedRowKeys.length} 条记录，是否继续？`}
            onConfirm={handleBatchDelete}
            okText="确认"
            cancelText="取消"
          >
            <Button danger icon={<DeleteOutlined />}>
              批量删除 ({selectedRowKeys.length})
            </Button>
          </Popconfirm>
        )}
      </Space>

      <ImportModal
        open={importModalOpen}
        stage={stage}
        onClose={() => setImportModalOpen(false)}
        onSuccess={() => {
          setImportModalOpen(false);
          fetchData();
        }}
      />

      <Table
        rowKey="id"
        columns={columns}
        dataSource={data}
        loading={loading}
        scroll={{ x: 1600 }}
        rowSelection={{
          selectedRowKeys,
          onChange: (keys) => setSelectedRowKeys(keys as number[]),
        }}
        pagination={{
          current: pagination.page,
          pageSize: pagination.pageSize,
          total: pagination.total,
          showSizeChanger: true,
          showQuickJumper: true,
          showTotal: (total) => `共 ${total} 条`,
          onChange: (page, pageSize) => setPagination(prev => ({ ...prev, page, pageSize })),
        }}
      />
    </div>
  );
}
