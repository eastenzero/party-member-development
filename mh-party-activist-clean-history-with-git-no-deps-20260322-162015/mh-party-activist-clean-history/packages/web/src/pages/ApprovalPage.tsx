import { useState, useEffect } from 'react';
import { Table, Button, Space, Tag, Modal, Input, Radio, message, Card, Statistic, Row, Col } from 'antd';
import { CheckOutlined, CloseOutlined, RollbackOutlined, EyeOutlined } from '@ant-design/icons';
import type { Activist } from '@mh/shared';
import { useParams } from 'react-router-dom';
import { api } from '../services/api';
import type { ColumnsType } from 'antd/es/table';
import { getStageFromRoute, STAGE_META } from '../constants/stage';

const { TextArea } = Input;

interface ApprovalStats {
  pending: number;
  approved: number;
  rejected: number;
  returned: number;
  total: number;
}

interface ApprovalRecord {
  id: number;
  action: string;
  comment: string | null;
  approver: string;
  createdAt: string;
}

export default function ApprovalPage() {
  const { stageKey } = useParams();
  const stage = getStageFromRoute(stageKey);
  const stageMeta = STAGE_META[stage];

  const [data, setData] = useState<Activist[]>([]);
  const [loading, setLoading] = useState(false);
  const [stats, setStats] = useState<ApprovalStats | null>(null);
  const [pagination, setPagination] = useState({ page: 1, pageSize: 20, total: 0 });
  const [statusFilter, setStatusFilter] = useState<string>('PENDING');
  const [approvalModal, setApprovalModal] = useState<{ open: boolean; activist: Activist | null }>({ open: false, activist: null });
  const [recordsModal, setRecordsModal] = useState<{ open: boolean; records: ApprovalRecord[] }>({ open: false, records: [] });
  const [approvalForm, setApprovalForm] = useState({ action: 'APPROVE', comment: '', approver: '' });

  const fetchData = async () => {
    setLoading(true);
    try {
      const [listRes, statsRes] = await Promise.all([
        api.getApprovalList(stage, { status: statusFilter, page: pagination.page, pageSize: pagination.pageSize }),
        api.getApprovalStats(stage),
      ]);
      setData(listRes.data.list);
      setPagination(prev => ({ ...prev, total: listRes.data.total }));
      setStats(statsRes.data);
    } catch {
      message.error('获取数据失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [pagination.page, pagination.pageSize, statusFilter, stage]);

  const handleApprove = async () => {
    if (!approvalModal.activist || !approvalForm.approver) {
      message.warning('请填写审批人');
      return;
    }
    try {
      await api.approve(approvalModal.activist.id, approvalForm, stage);
      message.success(approvalForm.action === 'APPROVE' ? '审批通过' : approvalForm.action === 'REJECT' ? '已驳回' : '已退回');
      setApprovalModal({ open: false, activist: null });
      setApprovalForm({ action: 'APPROVE', comment: '', approver: '' });
      fetchData();
    } catch {
      message.error('操作失败');
    }
  };

  const handleViewRecords = async (id: number) => {
    try {
      const res = await api.getApprovalRecords(id, stage);
      setRecordsModal({ open: true, records: res.data });
    } catch {
      message.error('获取记录失败');
    }
  };

  const statusConfig: Record<string, { color: string; text: string }> = {
    DRAFT: { color: 'default', text: '草稿' },
    PENDING: { color: 'processing', text: '待审批' },
    APPROVED: { color: 'success', text: '已通过' },
    REJECTED: { color: 'error', text: '已驳回' },
    RETURNED: { color: 'warning', text: '已退回' },
  };

  const actionConfig: Record<string, string> = {
    SUBMIT: '提交',
    APPROVE: '通过',
    REJECT: '驳回',
    RETURN: '退回',
  };

  const columns: ColumnsType<Activist> = [
    { title: '姓名', dataIndex: 'name', width: 80 },
    { title: '性别', dataIndex: 'gender', width: 60, render: (v: string) => v === 'MALE' ? '男' : '女' },
    { title: '专业', dataIndex: 'major', width: 120 },
    { title: '年级', dataIndex: 'grade', width: 60 },
    { title: '班级', dataIndex: 'classNo', width: 60 },
    {
      title: '审批状态',
      dataIndex: 'approvalStatus',
      width: 100,
      render: (v: string) => {
        const cfg = statusConfig[v] || { color: 'default', text: v };
        return <Tag color={cfg.color}>{cfg.text}</Tag>;
      },
    },
    { title: '提交时间', dataIndex: 'createdAt', width: 160, render: (v: string) => new Date(v).toLocaleString('zh-CN') },
    {
      title: '操作',
      width: 180,
      render: (_: unknown, record: Activist) => (
        <Space size="small">
          <Button size="small" icon={<EyeOutlined />} onClick={() => handleViewRecords(record.id)}>记录</Button>
          {record.approvalStatus === 'PENDING' && (
            <Button type="primary" size="small" onClick={() => setApprovalModal({ open: true, activist: record })}>
              审批
            </Button>
          )}
        </Space>
      ),
    },
  ];

  return (
    <div className="page-container">
      <div className="page-title">{stageMeta.shortName}审批管理</div>

      {stats && (
        <Row gutter={16} style={{ marginBottom: 24 }}>
          <Col span={6}>
            <Card size="small" onClick={() => setStatusFilter('PENDING')} style={{ cursor: 'pointer' }}>
              <Statistic title="待审批" value={stats.pending} valueStyle={{ color: '#1890ff' }} />
            </Card>
          </Col>
          <Col span={6}>
            <Card size="small" onClick={() => setStatusFilter('APPROVED')} style={{ cursor: 'pointer' }}>
              <Statistic title="已通过" value={stats.approved} valueStyle={{ color: '#52c41a' }} />
            </Card>
          </Col>
          <Col span={6}>
            <Card size="small" onClick={() => setStatusFilter('REJECTED')} style={{ cursor: 'pointer' }}>
              <Statistic title="已驳回" value={stats.rejected} valueStyle={{ color: '#ff4d4f' }} />
            </Card>
          </Col>
          <Col span={6}>
            <Card size="small" onClick={() => setStatusFilter('RETURNED')} style={{ cursor: 'pointer' }}>
              <Statistic title="已退回" value={stats.returned} valueStyle={{ color: '#faad14' }} />
            </Card>
          </Col>
        </Row>
      )}

      <Table
        rowKey="id"
        columns={columns}
        dataSource={data}
        loading={loading}
        pagination={{
          current: pagination.page,
          pageSize: pagination.pageSize,
          total: pagination.total,
          showTotal: (total) => `共 ${total} 条`,
          onChange: (page, pageSize) => setPagination(prev => ({ ...prev, page, pageSize })),
        }}
      />

      <Modal
        title="审批操作"
        open={approvalModal.open}
        onCancel={() => setApprovalModal({ open: false, activist: null })}
        onOk={handleApprove}
        okText="确认"
        cancelText="取消"
      >
        {approvalModal.activist && (
          <div style={{ marginBottom: 16 }}>
            <p><strong>姓名：</strong>{approvalModal.activist.name}</p>
            <p><strong>专业：</strong>{approvalModal.activist.major}</p>
          </div>
        )}
        <div style={{ marginBottom: 16 }}>
          <div style={{ marginBottom: 8 }}>审批动作：</div>
          <Radio.Group value={approvalForm.action} onChange={(e) => setApprovalForm(prev => ({ ...prev, action: e.target.value }))}>
            <Radio.Button value="APPROVE"><CheckOutlined /> 通过</Radio.Button>
            <Radio.Button value="REJECT"><CloseOutlined /> 驳回</Radio.Button>
            <Radio.Button value="RETURN"><RollbackOutlined /> 退回</Radio.Button>
          </Radio.Group>
        </div>
        <div style={{ marginBottom: 16 }}>
          <div style={{ marginBottom: 8 }}>审批人：</div>
          <Input
            placeholder="请输入审批人姓名"
            value={approvalForm.approver}
            onChange={(e) => setApprovalForm(prev => ({ ...prev, approver: e.target.value }))}
          />
        </div>
        <div>
          <div style={{ marginBottom: 8 }}>审批意见：</div>
          <TextArea
            rows={3}
            placeholder="请输入审批意见（可选）"
            value={approvalForm.comment}
            onChange={(e) => setApprovalForm(prev => ({ ...prev, comment: e.target.value }))}
          />
        </div>
      </Modal>

      <Modal
        title="审批记录"
        open={recordsModal.open}
        onCancel={() => setRecordsModal({ open: false, records: [] })}
        footer={null}
        width={600}
      >
        {recordsModal.records.length === 0 ? (
          <p>暂无审批记录</p>
        ) : (
          <div>
            {recordsModal.records.map((r) => (
              <Card key={r.id} size="small" style={{ marginBottom: 8 }}>
                <p><strong>操作：</strong><Tag>{actionConfig[r.action] || r.action}</Tag></p>
                <p><strong>审批人：</strong>{r.approver}</p>
                {r.comment && <p><strong>意见：</strong>{r.comment}</p>}
                <p><strong>时间：</strong>{new Date(r.createdAt).toLocaleString('zh-CN')}</p>
              </Card>
            ))}
          </div>
        )}
      </Modal>
    </div>
  );
}
