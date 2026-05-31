export type Gender = 'MALE' | 'FEMALE';

export type EducationLevel = 'UNDERGRADUATE' | 'MASTER' | 'DOCTOR';

export type ValidationStatus = 'PASSED' | 'WARNING' | 'FAILED';

export type ApprovalStatus = 'DRAFT' | 'PENDING' | 'APPROVED' | 'REJECTED' | 'RETURNED';

export type PartyStage = 'ACTIVIST' | 'DEVELOPMENT_TARGET' | 'PROBATIONARY';

export type SubmissionMode = 'DRAFT' | 'SUBMIT';

export interface Activist {
  id: number;
  serialNo: number | null;
  stage: PartyStage;
  name: string;
  gender: Gender;
  birthDate: Date;
  ethnicity: string;
  nativePlace: string;
  major: string;
  grade: number;
  classNo: string;
  educationLevel: EducationLevel;
  position: string | null;
  applicationDate: Date;
  activistDate: Date;
  trainingScore: number | null;
  ageAtApplication: number | null;
  monthsToActivist: number | null;
  validationStatus: ValidationStatus | null;
  validationMessages: string[] | null;
  createdAt: Date;
  updatedAt: Date;
  isTestData: boolean;
  approvalStatus: ApprovalStatus;
}

export interface ActivistInput {
  stage?: PartyStage;
  name: string;
  gender: Gender;
  birthDate: Date | string;
  ethnicity: string;
  nativePlace: string;
  major: string;
  grade: number;
  classNo: string;
  educationLevel: EducationLevel;
  position?: string | null;
  applicationDate: Date | string;
  activistDate: Date | string;
  trainingScore?: number | null;
}

export interface ActivistListParams {
  stage?: PartyStage;
  page?: number;
  pageSize?: number;
  name?: string;
  gender?: Gender;
  grade?: number;
  major?: string;
  educationLevel?: EducationLevel;
  validationStatus?: ValidationStatus;
  isTestData?: boolean;
}

export interface PaginatedResult<T> {
  list: T[];
  total: number;
  page: number;
  pageSize: number;
}

export interface ApiResponse<T> {
  code: number;
  data: T;
  message: string;
}

export interface ValidationResult {
  valid: boolean;
  status: ValidationStatus;
  ageAtApplication: number;
  monthsToActivist: number;
  messages: string[];
}

export interface StatisticsOverview {
  total: number;
  thisMonth: number;
  passRate: number;
  avgScore: number;
  submitted: number;
  approved: number;
  pending: number;
  abnormal: number;
}

export interface GroupStatItem {
  name: string;
  value: number;
}

export interface StageOverviewItem {
  stage: PartyStage;
  label: string;
  total: number;
  thisMonth: number;
  pending: number;
  approved: number;
}

export interface PlatformOverview {
  total: number;
  thisMonth: number;
  pending: number;
  approved: number;
  abnormal: number;
  stages: StageOverviewItem[];
}
