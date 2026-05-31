import { Modal, InputNumber, Button, Space, message, Popconfirm } from 'antd';
import { useState } from 'react';
import type { PartyStage } from '@mh/shared';
import { STAGE_META } from '../constants/stage';
import { api } from '../services/api';

interface Props {
  open: boolean;
  stage: PartyStage;
  onClose: () => void;
  onSuccess?: () => void;
}

export default function TestDataModal({ open, stage, onClose, onSuccess }: Props) {
  const [count, setCount] = useState(10);
  const [loading, setLoading] = useState(false);

  const handleGenerate = async () => {
    setLoading(true);
    try {
      const res = await api.generateTestData(count, stage);
      message.success(res.message);
      onSuccess?.();
      onClose();
    } catch {
      message.error('生成失败');
    } finally {
      setLoading(false);
    }
  };

  const handleClear = async () => {
    setLoading(true);
    try {
      const res = await api.clearTestData(stage);
      message.success(res.message);
      onSuccess?.();
      onClose();
    } catch {
      message.error('清除失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Modal
      title={`${STAGE_META[stage].shortName}测试数据管理`}
      open={open}
      onCancel={onClose}
      footer={null}
      width={400}
    >
      <div style={{ marginBottom: 24 }}>
        <p style={{ marginBottom: 12 }}>生成指定数量的模拟测试数据：</p>
        <Space>
          <InputNumber
            min={1}
            max={1000}
            value={count}
            onChange={(v) => setCount(v || 10)}
            style={{ width: 120 }}
          />
          <Button type="primary" onClick={handleGenerate} loading={loading}>
            生成测试数据
          </Button>
        </Space>
      </div>
      <div>
        <p style={{ marginBottom: 12, color: '#ff4d4f' }}>清除所有测试数据（不可恢复）：</p>
        <Popconfirm
          title="确认清除"
          description="此操作将删除所有测试数据，是否继续？"
          onConfirm={handleClear}
          okText="确认"
          cancelText="取消"
        >
          <Button danger loading={loading}>
            清除测试数据
          </Button>
        </Popconfirm>
      </div>
    </Modal>
  );
}
