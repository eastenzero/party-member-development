import type { Request, Response } from 'express';
import { prisma } from '../lib/prisma.js';
import { activistSchema } from '@mh/shared';
import { validateBusinessRules } from '@mh/shared';
import { exportToExcel } from '../services/export.service.js';
import { resolveStage, STAGE_EXPORT_FILENAME_MAP } from '../constants/stage.js';

function parseSubmissionMode(value: unknown): 'DRAFT' | 'SUBMIT' | undefined {
  const mode = String(value || '').toUpperCase();
  if (mode === 'DRAFT' || mode === 'SUBMIT') {
    return mode;
  }
  return undefined;
}

async function getRecordByStage(id: number, stage: string) {
  const record = await prisma.partyActivist.findUnique({ where: { id } });
  if (!record || record.stage !== stage) {
    return null;
  }
  return record;
}

export async function getActivists(req: Request, res: Response) {
  try {
    const { page = 1, pageSize = 20, name, gender, grade, major, educationLevel, validationStatus, isTestData, approvalStatus } = req.query;
    const stage = resolveStage(req.query.stage);
    
    const where: Record<string, unknown> = { stage };
    if (name) where.name = { contains: name as string };
    if (gender) where.gender = gender;
    if (grade) where.grade = Number(grade);
    if (major) where.major = { contains: major as string };
    if (educationLevel) where.educationLevel = educationLevel;
    if (validationStatus) where.validationStatus = validationStatus;
    if (approvalStatus) where.approvalStatus = approvalStatus;
    if (isTestData !== undefined) where.isTestData = isTestData === 'true';

    const [list, total] = await Promise.all([
      prisma.partyActivist.findMany({
        where,
        skip: (Number(page) - 1) * Number(pageSize),
        take: Number(pageSize),
        orderBy: { createdAt: 'desc' },
      }),
      prisma.partyActivist.count({ where }),
    ]);

    res.json({
      code: 0,
      data: { list, total, page: Number(page), pageSize: Number(pageSize) },
      message: 'success',
    });
  } catch (error) {
    res.status(500).json({ code: 500, message: String(error) });
  }
}

export async function getActivistById(req: Request, res: Response) {
  try {
    const { id } = req.params;
    const stage = resolveStage(req.query.stage);
    const activist = await getRecordByStage(Number(id), stage);
    if (!activist) {
      return res.status(404).json({ code: 404, message: '记录不存在' });
    }
    res.json({ code: 0, data: activist, message: 'success' });
  } catch (error) {
    res.status(500).json({ code: 500, message: String(error) });
  }
}

export async function createActivist(req: Request, res: Response) {
  try {
    const stage = resolveStage(req.body.stage || req.query.stage);
    const submissionMode = parseSubmissionMode(req.body.submissionMode) || 'DRAFT';
    const parsed = activistSchema.safeParse(req.body);
    if (!parsed.success) {
      return res.status(422).json({
        code: 422,
        message: '校验失败',
        errors: parsed.error.errors.map(e => ({ field: e.path.join('.'), message: e.message })),
      });
    }

    const data = parsed.data;
    const validation = validateBusinessRules({
      birthDate: new Date(data.birthDate),
      applicationDate: new Date(data.applicationDate),
      activistDate: new Date(data.activistDate),
      grade: data.grade,
    });

    const activist = await prisma.partyActivist.create({
      data: {
        ...data,
        stage,
        approvalStatus: submissionMode === 'SUBMIT' ? 'PENDING' : 'DRAFT',
        birthDate: new Date(data.birthDate),
        applicationDate: new Date(data.applicationDate),
        activistDate: new Date(data.activistDate),
        ageAtApplication: validation.ageAtApplication,
        monthsToActivist: validation.monthsToActivist,
        validationStatus: validation.status,
        validationMessages: JSON.stringify(validation.messages),
      },
    });

    res.status(201).json({ code: 0, data: activist, message: '创建成功' });
  } catch (error) {
    res.status(500).json({ code: 500, message: String(error) });
  }
}

export async function updateActivist(req: Request, res: Response) {
  try {
    const { id } = req.params;
    const stage = resolveStage(req.body.stage || req.query.stage);
    const record = await getRecordByStage(Number(id), stage);
    if (!record) {
      return res.status(404).json({ code: 404, message: '记录不存在' });
    }

    const submissionMode = parseSubmissionMode(req.body.submissionMode);
    const parsed = activistSchema.safeParse(req.body);
    if (!parsed.success) {
      return res.status(422).json({
        code: 422,
        message: '校验失败',
        errors: parsed.error.errors.map(e => ({ field: e.path.join('.'), message: e.message })),
      });
    }

    const data = parsed.data;
    const validation = validateBusinessRules({
      birthDate: new Date(data.birthDate),
      applicationDate: new Date(data.applicationDate),
      activistDate: new Date(data.activistDate),
      grade: data.grade,
    });

    const activist = await prisma.partyActivist.update({
      where: { id: Number(id) },
      data: {
        ...data,
        stage,
        approvalStatus: submissionMode ? (submissionMode === 'SUBMIT' ? 'PENDING' : 'DRAFT') : record.approvalStatus,
        birthDate: new Date(data.birthDate),
        applicationDate: new Date(data.applicationDate),
        activistDate: new Date(data.activistDate),
        ageAtApplication: validation.ageAtApplication,
        monthsToActivist: validation.monthsToActivist,
        validationStatus: validation.status,
        validationMessages: JSON.stringify(validation.messages),
      },
    });

    res.json({ code: 0, data: activist, message: '更新成功' });
  } catch (error) {
    res.status(500).json({ code: 500, message: String(error) });
  }
}

export async function deleteActivist(req: Request, res: Response) {
  try {
    const { id } = req.params;
    const stage = resolveStage(req.query.stage);
    const record = await getRecordByStage(Number(id), stage);
    if (!record) {
      return res.status(404).json({ code: 404, message: '记录不存在' });
    }
    await prisma.partyActivist.delete({ where: { id: Number(id) } });
    res.json({ code: 0, data: null, message: '删除成功' });
  } catch (error) {
    res.status(500).json({ code: 500, message: String(error) });
  }
}

export async function batchDeleteActivists(req: Request, res: Response) {
  try {
    const { ids } = req.body;
    const stage = resolveStage(req.body.stage || req.query.stage);
    if (!Array.isArray(ids) || ids.length === 0) {
      return res.status(400).json({ code: 400, message: '请提供要删除的ID列表' });
    }
    const result = await prisma.partyActivist.deleteMany({
      where: { id: { in: ids.map(Number) }, stage },
    });
    res.json({ code: 0, data: { count: result.count }, message: `成功删除 ${result.count} 条记录` });
  } catch (error) {
    res.status(500).json({ code: 500, message: String(error) });
  }
}

export async function validateActivist(req: Request, res: Response) {
  try {
    const parsed = activistSchema.safeParse(req.body);
    if (!parsed.success) {
      return res.status(422).json({
        code: 422,
        message: '校验失败',
        errors: parsed.error.errors.map(e => ({ field: e.path.join('.'), message: e.message })),
      });
    }

    const data = parsed.data;
    const validation = validateBusinessRules({
      birthDate: new Date(data.birthDate),
      applicationDate: new Date(data.applicationDate),
      activistDate: new Date(data.activistDate),
      grade: data.grade,
    });

    res.json({ code: 0, data: validation, message: 'success' });
  } catch (error) {
    res.status(500).json({ code: 500, message: String(error) });
  }
}

export async function exportActivists(req: Request, res: Response) {
  try {
    const { isTestData } = req.query;
    const stage = resolveStage(req.query.stage);
    const where: Record<string, unknown> = { stage };
    if (isTestData !== undefined) where.isTestData = isTestData === 'true';

    const activists = await prisma.partyActivist.findMany({ where, orderBy: { id: 'asc' } });
    const buffer = await exportToExcel(activists, stage);

    const filename = `${STAGE_EXPORT_FILENAME_MAP[stage]}_${new Date().toISOString().slice(0, 10).replace(/-/g, '')}.xlsx`;
    res.setHeader('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet');
    res.setHeader('Content-Disposition', `attachment; filename*=UTF-8''${encodeURIComponent(filename)}`);
    res.send(buffer);
  } catch (error) {
    res.status(500).json({ code: 500, message: String(error) });
  }
}

export async function deleteTestData(_req: Request, res: Response) {
  try {
    const stage = resolveStage(_req.query.stage);
    const result = await prisma.partyActivist.deleteMany({ where: { isTestData: true, stage } });
    res.json({ code: 0, data: { count: result.count }, message: `已删除 ${result.count} 条测试数据` });
  } catch (error) {
    res.status(500).json({ code: 500, message: String(error) });
  }
}
