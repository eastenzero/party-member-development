import ExcelJS from 'exceljs';
import { activistBaseSchema } from '@mh/shared';
import { validateBusinessRules } from '@mh/shared';
import type { ActivistInput } from '@mh/shared';

interface ImportResult {
  success: number;
  failed: number;
  errors: { row: number; message: string }[];
  data: ParsedActivist[];
}

interface ParsedActivist {
  stage: string;
  name: string;
  gender: string;
  birthDate: Date;
  ethnicity: string;
  nativePlace: string;
  major: string;
  grade: number;
  classNo: string;
  educationLevel: string;
  position: string | null;
  applicationDate: Date;
  activistDate: Date;
  trainingScore: number | null;
  ageAtApplication: number;
  monthsToActivist: number;
  validationStatus: string;
  validationMessages: string;
}

const GENDER_MAP: Record<string, string> = { '男': 'MALE', '女': 'FEMALE' };
const EDUCATION_MAP: Record<string, string> = {
  '本科': 'UNDERGRADUATE',
  '硕士研究生': 'MASTER',
  '硕士': 'MASTER',
  '博士研究生': 'DOCTOR',
  '博士': 'DOCTOR',
};

function parseDate(value: unknown): Date | null {
  if (!value) return null;
  if (value instanceof Date) return value;
  if (typeof value === 'number') {
    const date = new Date((value - 25569) * 86400 * 1000);
    return isNaN(date.getTime()) ? null : date;
  }
  if (typeof value === 'string') {
    const date = new Date(value);
    return isNaN(date.getTime()) ? null : date;
  }
  return null;
}

function parseNumber(value: unknown): number | null {
  if (value === null || value === undefined || value === '') return null;
  const num = Number(value);
  return isNaN(num) ? null : num;
}

export async function parseExcelFile(buffer: Buffer, stage: string): Promise<ImportResult> {
  const workbook = new ExcelJS.Workbook();
  const loadInput = buffer as unknown as Parameters<typeof workbook.xlsx.load>[0];
  await workbook.xlsx.load(loadInput);
  
  const sheet = workbook.worksheets[0];
  if (!sheet) {
    return { success: 0, failed: 0, errors: [{ row: 0, message: '未找到工作表' }], data: [] };
  }

  const result: ImportResult = { success: 0, failed: 0, errors: [], data: [] };
  let headerRow = 0;

  for (let i = 1; i <= Math.min(5, sheet.rowCount); i++) {
    const cell = sheet.getCell(i, 2);
    if (cell.value === '姓名') {
      headerRow = i;
      break;
    }
  }

  if (headerRow === 0) {
    return { success: 0, failed: 0, errors: [{ row: 0, message: '未找到表头行（姓名列）' }], data: [] };
  }

  for (let rowNum = headerRow + 1; rowNum <= sheet.rowCount; rowNum++) {
    const row = sheet.getRow(rowNum);
    const name = row.getCell(2).value;
    
    if (!name || String(name).trim() === '' || String(name) === '示例') {
      continue;
    }

    try {
      const genderRaw = String(row.getCell(3).value || '').trim();
      const gender = GENDER_MAP[genderRaw] || genderRaw;
      
      const birthDate = parseDate(row.getCell(4).value);
      const applicationDate = parseDate(row.getCell(12).value);
      const activistDate = parseDate(row.getCell(13).value);
      
      const eduRaw = String(row.getCell(10).value || '').trim();
      const educationLevel = EDUCATION_MAP[eduRaw] || 'UNDERGRADUATE';
      
      const inputData: ActivistInput = {
        name: String(name).trim(),
        gender: gender as 'MALE' | 'FEMALE',
        birthDate: birthDate!,
        ethnicity: String(row.getCell(5).value || '').trim(),
        nativePlace: String(row.getCell(6).value || '').trim(),
        major: String(row.getCell(7).value || '').trim(),
        grade: parseNumber(row.getCell(8).value) || new Date().getFullYear(),
        classNo: String(row.getCell(9).value || '').trim(),
        educationLevel: educationLevel as 'UNDERGRADUATE' | 'MASTER' | 'DOCTOR',
        position: row.getCell(11).value ? String(row.getCell(11).value).trim() : null,
        applicationDate: applicationDate!,
        activistDate: activistDate!,
        trainingScore: parseNumber(row.getCell(14).value),
      };

      const parsed = activistBaseSchema.safeParse(inputData);
      if (!parsed.success) {
        result.failed++;
        result.errors.push({
          row: rowNum,
          message: parsed.error.errors.map(e => `${e.path.join('.')}: ${e.message}`).join('; '),
        });
        continue;
      }

      const validation = validateBusinessRules({
        birthDate: new Date(inputData.birthDate),
        applicationDate: new Date(inputData.applicationDate),
        activistDate: new Date(inputData.activistDate),
        grade: inputData.grade,
      });

      result.data.push({
        stage,
        ...inputData,
        position: inputData.position ?? null,
        trainingScore: inputData.trainingScore ?? null,
        birthDate: new Date(inputData.birthDate),
        applicationDate: new Date(inputData.applicationDate),
        activistDate: new Date(inputData.activistDate),
        ageAtApplication: validation.ageAtApplication,
        monthsToActivist: validation.monthsToActivist,
        validationStatus: validation.status,
        validationMessages: JSON.stringify(validation.messages),
      });
      result.success++;
    } catch (err) {
      result.failed++;
      result.errors.push({
        row: rowNum,
        message: err instanceof Error ? err.message : '解析错误',
      });
    }
  }

  return result;
}
