import { z } from 'zod';
import { ETHNICITIES } from '../constants/options';

export const activistBaseSchema = z.object({
  name: z.string()
    .min(2, '姓名至少2个字符')
    .max(20, '姓名最多20个字符')
    .regex(/^[\u4e00-\u9fa5·]+$/, '姓名只能包含中文字符'),

  gender: z.enum(['MALE', 'FEMALE'], {
    errorMap: () => ({ message: '请选择性别' })
  }),

  birthDate: z.coerce.date()
    .min(new Date('1950-01-01'), '出生日期超出有效范围')
    .max(new Date(), '出生日期不能晚于今天'),

  ethnicity: z.string()
    .min(1, '请选择民族')
    .refine((val) => ETHNICITIES.includes(val as typeof ETHNICITIES[number]), '民族值无效'),

  nativePlace: z.string()
    .min(2, '籍贯至少2个字符')
    .max(20, '籍贯最多20个字符'),

  major: z.string()
    .min(2, '专业名称至少2个字符')
    .max(50, '专业名称最多50个字符'),

  grade: z.number()
    .int('年级必须为整数')
    .min(2000, '年级超出有效范围')
    .max(new Date().getFullYear(), '年级不能超过当前年份'),

  classNo: z.string().min(1, '班级不能为空'),

  educationLevel: z.enum(['UNDERGRADUATE', 'MASTER', 'DOCTOR'], {
    errorMap: () => ({ message: '请选择学历层次' })
  }),

  position: z.string().max(20, '职务最多20个字符').optional().nullable(),

  applicationDate: z.coerce.date()
    .min(new Date('1950-01-01'), '申请时间超出有效范围')
    .max(new Date(), '申请时间不能晚于今天'),

  activistDate: z.coerce.date()
    .min(new Date('1950-01-01'), '确定时间超出有效范围')
    .max(new Date(), '确定时间不能晚于今天'),

  trainingScore: z.number()
    .int('成绩必须为整数')
    .min(0, '成绩不能小于0')
    .max(100, '成绩不能大于100')
    .optional()
    .nullable(),
});

export const activistSchema = activistBaseSchema.refine(
  (data) => data.applicationDate > data.birthDate,
  { message: '申请时间必须晚于出生日期', path: ['applicationDate'] }
).refine(
  (data) => data.activistDate > data.applicationDate,
  { message: '确定时间必须晚于申请时间', path: ['activistDate'] }
).refine(
  (data) => {
    const age = Math.floor(
      (data.applicationDate.getTime() - data.birthDate.getTime()) /
      (365.25 * 24 * 60 * 60 * 1000)
    );
    return age >= 18;
  },
  { message: '入党申请时须年满18周岁', path: ['applicationDate'] }
);

export type ActivistSchemaInput = z.infer<typeof activistBaseSchema>;
export type ActivistSchemaValidated = z.infer<typeof activistSchema>;
