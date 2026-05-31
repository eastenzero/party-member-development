import { Modal, Upload, Button, message, Alert, List, Typography } from 'antd';
import { UploadOutlined, InboxOutlined } from '@ant-design/icons';
import { useState } from 'react';
import type { UploadFile } from 'antd/es/upload/interface';
import type { PartyStage } from '@mh/shared';
import { api } from '../services/api';

const { Dragger } = Upload;
const { Text } = Typography;

interface Props {
  open: boolean;
  stage: PartyStage;
  onClose: () => void;
  onSuccess: () => void;
}

interface ImportResult {
  total: number;
  success: number;
  failed: number;
  errors: { row: number; message: string }[];
}

export default function ImportModal({ open, stage, onClose, onSuccess }: Props) {
  const [fileList, setFileList] = useState<UploadFile[]>([]);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<ImportResult | null>(null);

  const handleUpload = async () => {
    if (fileList.length === 0) {
      message.warning('请先选择文件');
      return;
    }

    const file = fileList[0].originFileObj;
    if (!file) {
      message.error('文件无效');
      return;
    }

    setLoading(true);
    try {
      const res = await api.importFromExcel(file, stage);
      setResult(res.data);
      if (res.data.success > 0) {
        message.success(res.message);
        onSuccess();
      } else {
        message.warning('没有成功导入任何数据');
      }
    } catch (err) {
      message.error(err instanceof Error ? err.message : '导入失败');
    } finally {
      setLoading(false);
    }
  };

  const handleClose = () => {
    setFileList([]);
    setResult(null);
    onClose();
  };

  return (
    <Modal
      title="导入 Excel 数据"
      open={open}
      onCancel={handleClose}
      footer={null}
      width={600}
    >
      <div style={{ marginBottom: 16 }}>
        <Alert
          type="info"
          message="导入说明"
          description={
            <ul style={{ margin: '8px 0 0', paddingLeft: 20 }}>
              <li>支持 .xlsx 格式的 Excel 文件</li>
              <li>文件格式需与导出的备案表格式一致</li>
              <li>第一行为表头（姓名列），数据从第二行开始</li>
              <li>导入前请确保数据完整且格式正确</li>
            </ul>
          }
        />
      </div>

      {!result ? (
        <>
          <Dragger
            fileList={fileList}
            beforeUpload={(file) => {
              const isExcel = file.name.endsWith('.xlsx') || file.name.endsWith('.xls');
              if (!isExcel) {
                message.error('只支持 Excel 文件格式');
                return Upload.LIST_IGNORE;
              }
              setFileList([{ ...file, originFileObj: file } as UploadFile]);
              return false;
            }}
            onRemove={() => setFileList([])}
            maxCount={1}
          >
            <p className="ant-upload-drag-icon">
              <InboxOutlined />
            </p>
            <p className="ant-upload-text">点击或拖拽文件到此区域</p>
            <p className="ant-upload-hint">仅支持 .xlsx 格式</p>
          </Dragger>

          <div style={{ marginTop: 16, textAlign: 'right' }}>
            <Button onClick={handleClose} style={{ marginRight: 8 }}>
              取消
            </Button>
            <Button
              type="primary"
              icon={<UploadOutlined />}
              onClick={handleUpload}
              loading={loading}
              disabled={fileList.length === 0}
            >
              开始导入
            </Button>
          </div>
        </>
      ) : (
        <>
          <Alert
            type={result.failed > 0 ? 'warning' : 'success'}
            message="导入完成"
            description={`总计 ${result.total} 条，成功 ${result.success} 条，失败 ${result.failed} 条`}
            style={{ marginBottom: 16 }}
          />

          {result.errors.length > 0 && (
            <div style={{ maxHeight: 200, overflow: 'auto' }}>
              <Text type="secondary">错误详情（最多显示10条）：</Text>
              <List
                size="small"
                dataSource={result.errors}
                renderItem={(item) => (
                  <List.Item>
                    <Text type="danger">第 {item.row} 行：{item.message}</Text>
                  </List.Item>
                )}
              />
            </div>
          )}

          <div style={{ marginTop: 16, textAlign: 'right' }}>
            <Button type="primary" onClick={handleClose}>
              完成
            </Button>
          </div>
        </>
      )}
    </Modal>
  );
}
