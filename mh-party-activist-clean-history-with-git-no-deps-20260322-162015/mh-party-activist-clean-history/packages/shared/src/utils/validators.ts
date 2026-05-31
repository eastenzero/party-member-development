import type { ValidationResult, ValidationStatus } from '../types/activist.types';

export function calculateAge(birthDate: Date, targetDate: Date): number {
  const birth = new Date(birthDate);
  const target = new Date(targetDate);
  let age = target.getFullYear() - birth.getFullYear();
  const monthDiff = target.getMonth() - birth.getMonth();
  if (monthDiff < 0 || (monthDiff === 0 && target.getDate() < birth.getDate())) {
    age--;
  }
  return age;
}

export function calculateMonthsDiff(startDate: Date, endDate: Date): number {
  const start = new Date(startDate);
  const end = new Date(endDate);
  const months = (end.getFullYear() - start.getFullYear()) * 12 +
    (end.getMonth() - start.getMonth());
  return months;
}

export interface BusinessValidationInput {
  birthDate: Date;
  applicationDate: Date;
  activistDate: Date;
  grade: number;
}

export function validateBusinessRules(input: BusinessValidationInput): ValidationResult {
  const messages: string[] = [];
  let status: ValidationStatus = 'PASSED';

  const ageAtApplication = calculateAge(input.birthDate, input.applicationDate);
  const monthsToActivist = calculateMonthsDiff(input.applicationDate, input.activistDate);

  if (ageAtApplication < 18) {
    messages.push(`入党申请时须年满18周岁，当前年龄为${ageAtApplication}岁`);
    status = 'FAILED';
  }

  if (input.applicationDate <= input.birthDate) {
    messages.push('申请时间必须晚于出生日期');
    status = 'FAILED';
  }

  if (input.activistDate <= input.applicationDate) {
    messages.push('确定时间必须晚于申请时间');
    status = 'FAILED';
  }

  if (monthsToActivist < 2 && status !== 'FAILED') {
    messages.push(`申请到确定间隔为${monthsToActivist}个月，建议满2个月`);
    if (status === 'PASSED') status = 'WARNING';
  }

  const enrollYear = input.grade;
  const applicationYear = input.applicationDate.getFullYear();
  if (applicationYear < enrollYear && status !== 'FAILED') {
    messages.push('申请时间早于入学时间，请确认');
    if (status === 'PASSED') status = 'WARNING';
  }

  if (messages.length === 0) {
    messages.push('校验通过');
  }

  return {
    valid: status !== 'FAILED',
    status,
    ageAtApplication,
    monthsToActivist,
    messages,
  };
}

export function formatDate(date: Date | string): string {
  const d = new Date(date);
  const year = d.getFullYear();
  const month = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
}

export function parseDate(dateStr: string): Date {
  return new Date(dateStr);
}
