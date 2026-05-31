import ExcelJS from 'exceljs';
import type { PartyActivist } from '@prisma/client';
import type { PartyStage } from '@mh/shared';
import { STAGE_EXPORT_TITLE_MAP } from '../constants/stage.js';

const EDUCATION_LABELS: Record<string, string> = {
  UNDERGRADUATE: '本科',
  MASTER: '硕士研究生',
  DOCTOR: '博士研究生',
};

const GENDER_LABELS: Record<string, string> = {
  MALE: '男',
  FEMALE: '女',
};

const STAGE_DATE_HEADER_MAP: Record<PartyStage, string> = {
  ACTIVIST: '确定为入党积极分子时间(年月日)',
  DEVELOPMENT_TARGET: '确定为发展对象时间(年月日)',
  PROBATIONARY: '接收为预备党员时间(年月日)',
};

export async function exportToExcel(activists: PartyActivist[], stage: PartyStage): Promise<Buffer> {
  const workbook = new ExcelJS.Workbook();
  const sheet = workbook.addWorksheet('Sheet2 (2)');

  sheet.columns = [
    { width: 6 },   // A 序号
    { width: 10 },  // B 姓名
    { width: 6 },   // C 性别
    { width: 14 },  // D 出生年月日
    { width: 6 },   // E 民族
    { width: 12 },  // F 籍贯
    { width: 14 },  // G 专业
    { width: 8 },   // H 年级
    { width: 6 },   // I 班级
    { width: 22 },  // J 本科/硕士研究生/博士研究生
    { width: 10 },  // K 职务
    { width: 18 },  // L 入党申请书时间
    { width: 22 },  // M 确定为入党积极分子时间
    { width: 12 },  // N 党校培训成绩
    { width: 8 },   // O 校验（年龄）
    { width: 14 },  // P 校验（是否满足两个月）
  ];

  sheet.mergeCells('A1:P1');
  const titleCell = sheet.getCell('A1');
  titleCell.value = STAGE_EXPORT_TITLE_MAP[stage];
  titleCell.alignment = { horizontal: 'center', vertical: 'middle' };
  titleCell.font = { bold: true, size: 20 };
  sheet.getRow(1).height = 40;

  sheet.mergeCells('A2:P2');
  const signCell = sheet.getCell('A2');
  signCell.value = '  党委盖章                 党委书记签字：              填表时间：     年   月   日';
  signCell.alignment = { horizontal: 'center', vertical: 'middle' };
  signCell.font = { bold: true, size: 14 };
  sheet.getRow(2).height = 30;

  const headers = [
    '序号', '姓名', '性别', '出生年月日', '民族', '籍贯',
    '专业', '年级', '班级', '本科/硕士研究生/博士研究生',
    '职务', '入党申请书时间(年月日)', STAGE_DATE_HEADER_MAP[stage], '党校培训成绩',
    '校验', ''
  ];
  const headerRow = sheet.getRow(3);
  headers.forEach((header, idx) => {
    headerRow.getCell(idx + 1).value = header;
  });
  sheet.mergeCells('O3:P3');
  headerRow.eachCell((cell, colNumber) => {
    cell.font = { bold: true, size: 10 };
    cell.alignment = { horizontal: 'center', vertical: 'middle', wrapText: true };
    cell.border = {
      top: { style: 'thin' },
      left: { style: 'thin' },
      bottom: { style: 'thin' },
      right: { style: 'thin' },
    };
    if (colNumber === 15) {
      cell.border.right = { style: 'thin' };
    }
  });
  headerRow.height = 40;

  activists.forEach((item, index) => {
    const row = sheet.addRow([
      index + 1,
      item.name,
      GENDER_LABELS[item.gender] || item.gender,
      item.birthDate,
      item.ethnicity,
      item.nativePlace,
      item.major,
      item.grade,
      item.classNo,
      EDUCATION_LABELS[item.educationLevel] || item.educationLevel,
      item.position || '',
      item.applicationDate,
      item.activistDate,
      item.trainingScore ?? '',
      item.ageAtApplication ?? '',
      item.monthsToActivist ?? '',
    ]);
    row.eachCell((cell, colNumber) => {
      cell.font = { size: 11 };
      cell.alignment = { horizontal: 'center', vertical: 'middle' };
      cell.border = {
        top: { style: 'thin' },
        left: { style: 'thin' },
        bottom: { style: 'thin' },
        right: { style: 'thin' },
      };
      if (colNumber === 4 || colNumber === 12 || colNumber === 13) {
        cell.numFmt = 'YYYY-MM-DD';
      }
    });
  });

  const buffer = await workbook.xlsx.writeBuffer();
  return buffer as unknown as Buffer;
}
