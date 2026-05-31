import { useState, useEffect } from 'react';
import { Form, Input, Select, DatePicker, InputNumber, Button, Card, message, Space, Alert } from 'antd';
import { useNavigate, useParams } from 'react-router-dom';
import dayjs from 'dayjs';
import type { ActivistInput } from '@mh/shared';
import { ETHNICITIES, EDUCATION_LEVELS, GENDERS, MAJORS, POSITIONS } from '@mh/shared';
import { api } from '../services/api';
import { getStageFromRoute, getStageRoutePath, STAGE_META } from '../constants/stage';

export default function FormPage() {
  const navigate = useNavigate();
  const { id, stageKey } = useParams();
  const stage = getStageFromRoute(stageKey);
  const stageMeta = STAGE_META[stage];
  const routePath = getStageRoutePath(stage);

  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [validationMessages, setValidationMessages] = useState<string[]>([]);

  useEffect(() => {
    if (id) {
      loadData(Number(id));
    }
  }, [id, stage]);

  const loadData = async (actId: number) => {
    try {
      const res = await api.getActivist(actId, stage);
      const data = res.data;
      form.setFieldsValue({
        ...data,
        birthDate: data.birthDate ? dayjs(data.birthDate) : null,
        applicationDate: data.applicationDate ? dayjs(data.applicationDate) : null,
        activistDate: data.activistDate ? dayjs(data.activistDate) : null,
      });
    } catch {
      message.error('加载数据失败');
    }
  };

  const handleValidate = async () => {
    try {
      const values = await form.validateFields();
      const data: ActivistInput = {
        ...values,
        birthDate: values.birthDate?.toDate(),
        applicationDate: values.applicationDate?.toDate(),
        activistDate: values.activistDate?.toDate(),
      };
      const res = await api.validateActivist(data);
      setValidationMessages(res.data.messages);
      if (res.data.status === 'PASSED') {
        message.success('校验通过');
      } else if (res.data.status === 'WARNING') {
        message.warning('校验有警告');
      } else {
        message.error('校验失败');
      }
    } catch {
      message.error('请先完整填写表单');
    }
  };

  const buildPayload = (values: Record<string, unknown>): ActivistInput => ({
    name: values.name as string,
    gender: values.gender as 'MALE' | 'FEMALE',
    birthDate: (values.birthDate as dayjs.Dayjs)?.toDate(),
    ethnicity: values.ethnicity as string,
    nativePlace: values.nativePlace as string,
    major: values.major as string,
    grade: values.grade as number,
    classNo: values.classNo as string,
    educationLevel: values.educationLevel as 'UNDERGRADUATE' | 'MASTER' | 'DOCTOR',
    position: values.position as string | undefined,
    applicationDate: (values.applicationDate as dayjs.Dayjs)?.toDate(),
    activistDate: (values.activistDate as dayjs.Dayjs)?.toDate(),
    trainingScore: values.trainingScore as number | undefined,
  });

  const handleSubmit = async (submissionMode: 'DRAFT' | 'SUBMIT') => {
    setLoading(true);
    try {
      const values = await form.validateFields();
      const data = buildPayload(values);

      if (id) {
        await api.updateActivist(Number(id), data, stage, submissionMode);
        message.success(submissionMode === 'SUBMIT' ? '更新并提交成功' : '草稿更新成功');
      } else {
        await api.createActivist(data, stage, submissionMode);
        message.success(submissionMode === 'SUBMIT' ? '提交成功' : '草稿保存成功');
      }
      navigate(`${routePath}/list`);
    } catch (err) {
      message.error(err instanceof Error ? err.message : '保存失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page-container">
      <div className="page-title">{id ? `编辑${stageMeta.shortName}` : `新增${stageMeta.shortName}`}</div>
      
      {validationMessages.length > 0 && (
        <Alert
          type="info"
          message="校验结果"
          description={
            <ul style={{ margin: 0, paddingLeft: 20 }}>
              {validationMessages.map((msg, i) => <li key={i}>{msg}</li>)}
            </ul>
          }
          style={{ marginBottom: 16 }}
          closable
          onClose={() => setValidationMessages([])}
        />
      )}

      <Card>
        <Form
          form={form}
          layout="vertical"
          style={{ maxWidth: 800 }}
        >
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0 24px' }}>
            <Form.Item name="name" label="姓名" rules={[{ required: true, message: '请输入姓名' }]}>
              <Input placeholder="请输入姓名" />
            </Form.Item>

            <Form.Item name="gender" label="性别" rules={[{ required: true, message: '请选择性别' }]}>
              <Select placeholder="请选择性别" options={GENDERS.map(g => ({ label: g.label, value: g.value }))} />
            </Form.Item>

            <Form.Item name="birthDate" label="出生年月日" rules={[{ required: true, message: '请选择出生日期' }]}>
              <DatePicker style={{ width: '100%' }} placeholder="请选择日期" />
            </Form.Item>

            <Form.Item name="ethnicity" label="民族" rules={[{ required: true, message: '请选择民族' }]}>
              <Select placeholder="请选择民族" showSearch options={ETHNICITIES.map(e => ({ label: e, value: e }))} />
            </Form.Item>

            <Form.Item name="nativePlace" label="籍贯" rules={[{ required: true, message: '请输入籍贯' }]}>
              <Input placeholder="如：山东济南" />
            </Form.Item>

            <Form.Item name="major" label="专业" rules={[{ required: true, message: '请选择或输入专业' }]}>
              <Select placeholder="请选择专业" showSearch allowClear options={MAJORS.map(m => ({ label: m, value: m }))} />
            </Form.Item>

            <Form.Item name="grade" label="年级" rules={[{ required: true, message: '请输入年级' }]}>
              <InputNumber style={{ width: '100%' }} placeholder="入学年份，如2022" min={2000} max={new Date().getFullYear()} />
            </Form.Item>

            <Form.Item name="classNo" label="班级" rules={[{ required: true, message: '请输入班级' }]}>
              <Input placeholder="如：1" />
            </Form.Item>

            <Form.Item name="educationLevel" label="学历层次" rules={[{ required: true, message: '请选择学历层次' }]}>
              <Select placeholder="请选择" options={EDUCATION_LEVELS.map(e => ({ label: e.label, value: e.value }))} />
            </Form.Item>

            <Form.Item name="position" label="职务">
              <Select placeholder="请选择（可选）" allowClear options={POSITIONS.map(p => ({ label: p, value: p }))} />
            </Form.Item>

            <Form.Item name="applicationDate" label="入党申请书时间" rules={[{ required: true, message: '请选择日期' }]}>
              <DatePicker style={{ width: '100%' }} placeholder="请选择日期" />
            </Form.Item>

            <Form.Item name="activistDate" label={`${stageMeta.stageLabel}时间`} rules={[{ required: true, message: '请选择日期' }]}>
              <DatePicker style={{ width: '100%' }} placeholder="请选择日期" />
            </Form.Item>

            <Form.Item name="trainingScore" label="党校培训成绩">
              <InputNumber style={{ width: '100%' }} placeholder="0-100（可选）" min={0} max={100} />
            </Form.Item>
          </div>

          <Form.Item style={{ marginTop: 24 }}>
            <Space>
              <Button loading={loading} onClick={() => handleSubmit('DRAFT')}>
                保存草稿
              </Button>
              <Button type="primary" loading={loading} onClick={() => handleSubmit('SUBMIT')}>
                提交
              </Button>
              <Button onClick={handleValidate}>仅校验</Button>
              <Button onClick={() => navigate(`${routePath}/list`)}>返回列表</Button>
            </Space>
          </Form.Item>
        </Form>
      </Card>
    </div>
  );
}
