import axios from 'axios';
import type {
  Activist,
  ActivistInput,
  ActivistListParams,
  PaginatedResult,
  ApiResponse,
  StatisticsOverview,
  GroupStatItem,
  ValidationResult,
  PartyStage,
  PlatformOverview,
  SubmissionMode,
} from '@mh/shared';

const instance = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
});

instance.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const message = error.response?.data?.message || error.message || '请求失败';
    return Promise.reject(new Error(message));
  }
);

function withStage(stage: PartyStage, params?: Record<string, unknown>) {
  return { ...(params || {}), stage };
}

export const api = {
  getActivists: (params: ActivistListParams): Promise<ApiResponse<PaginatedResult<Activist>>> => {
    const stage = (params.stage || 'ACTIVIST') as PartyStage;
    return instance.get('/activists', { params: withStage(stage, params as unknown as Record<string, unknown>) });
  },

  getActivist: (id: number, stage: PartyStage): Promise<ApiResponse<Activist>> =>
    instance.get(`/activists/${id}`, { params: { stage } }),

  createActivist: (data: ActivistInput, stage: PartyStage, submissionMode: SubmissionMode): Promise<ApiResponse<Activist>> =>
    instance.post('/activists', { ...data, stage, submissionMode }),

  updateActivist: (id: number, data: ActivistInput, stage: PartyStage, submissionMode?: SubmissionMode): Promise<ApiResponse<Activist>> =>
    instance.put(`/activists/${id}`, { ...data, stage, submissionMode }),

  deleteActivist: (id: number, stage: PartyStage): Promise<ApiResponse<null>> =>
    instance.delete(`/activists/${id}`, { params: { stage } }),

  validateActivist: (data: ActivistInput): Promise<ApiResponse<ValidationResult>> =>
    instance.post('/activists/validate', data),

  exportActivists: async (stage: PartyStage, params?: { isTestData?: boolean }): Promise<void> => {
    const response = await axios.get('/api/v1/activists/export', {
      params: withStage(stage, params),
      responseType: 'blob',
    });
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    link.href = url;
    const stageMap: Record<PartyStage, string> = {
      ACTIVIST: '入党积极分子备案表',
      DEVELOPMENT_TARGET: '发展对象备案表',
      PROBATIONARY: '预备党员备案表',
    };
    const filename = `${stageMap[stage]}_${new Date().toISOString().slice(0, 10).replace(/-/g, '')}.xlsx`;
    link.setAttribute('download', filename);
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
  },

  getOverview: (stage: PartyStage): Promise<ApiResponse<StatisticsOverview>> =>
    instance.get('/statistics/overview', { params: { stage } }),

  getByEducation: (stage: PartyStage): Promise<ApiResponse<GroupStatItem[]>> =>
    instance.get('/statistics/by-education', { params: { stage } }),

  getByGrade: (stage: PartyStage): Promise<ApiResponse<GroupStatItem[]>> =>
    instance.get('/statistics/by-grade', { params: { stage } }),

  getByGender: (stage: PartyStage): Promise<ApiResponse<GroupStatItem[]>> =>
    instance.get('/statistics/by-gender', { params: { stage } }),

  getByEthnicity: (stage: PartyStage): Promise<ApiResponse<GroupStatItem[]>> =>
    instance.get('/statistics/by-ethnicity', { params: { stage } }),

  getMonthlyTrend: (stage: PartyStage): Promise<ApiResponse<GroupStatItem[]>> =>
    instance.get('/statistics/monthly-trend', { params: { stage } }),

  getPlatformOverview: (): Promise<ApiResponse<PlatformOverview>> =>
    instance.get('/statistics/platform-overview'),

  generateTestData: (count: number, stage: PartyStage): Promise<ApiResponse<{ count: number }>> =>
    instance.post('/generator/activists', { count, stage }),

  clearTestData: (stage: PartyStage): Promise<ApiResponse<{ count: number }>> =>
    instance.delete('/activists/test-data', { params: { stage } }),

  batchDelete: (ids: number[], stage: PartyStage): Promise<ApiResponse<{ count: number }>> =>
    instance.post('/activists/batch-delete', { ids, stage }),

  getApprovalList: (stage: PartyStage, params: { status?: string; page?: number; pageSize?: number }): Promise<ApiResponse<PaginatedResult<Activist>>> =>
    instance.get('/approval', { params: withStage(stage, params as Record<string, unknown>) }),

  getApprovalStats: (stage: PartyStage): Promise<ApiResponse<{ pending: number; approved: number; rejected: number; returned: number; total: number }>> =>
    instance.get('/approval/stats', { params: { stage } }),

  getApprovalRecords: (id: number, stage: PartyStage): Promise<ApiResponse<{ id: number; action: string; comment: string | null; approver: string; createdAt: string }[]>> =>
    instance.get(`/approval/${id}/records`, { params: { stage } }),

  submitForApproval: (id: number, stage: PartyStage): Promise<ApiResponse<Activist>> =>
    instance.post(`/approval/${id}/submit`, { stage }),

  approve: (id: number, data: { action: string; comment?: string; approver: string }, stage: PartyStage): Promise<ApiResponse<Activist>> =>
    instance.post(`/approval/${id}/approve`, { ...data, stage }),

  importFromExcel: async (file: File, stage: PartyStage): Promise<ApiResponse<{
    total: number;
    success: number;
    failed: number;
    errors: { row: number; message: string }[];
  }>> => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('stage', stage);
    return instance.post('/import/excel', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
};
