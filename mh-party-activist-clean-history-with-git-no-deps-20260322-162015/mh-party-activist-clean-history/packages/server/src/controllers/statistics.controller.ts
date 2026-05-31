import type { Request, Response } from 'express';
import { prisma } from '../lib/prisma.js';
import { resolveStage, STAGE_LABEL_MAP } from '../constants/stage.js';

export async function getOverview(req: Request, res: Response) {
  try {
    const stage = resolveStage(req.query.stage);
    const where = { stage };
    const now = new Date();
    const startOfMonth = new Date(now.getFullYear(), now.getMonth(), 1);

    const [total, thisMonth, passedCount, scores, submitted, approved, pending, abnormal] = await Promise.all([
      prisma.partyActivist.count({ where }),
      prisma.partyActivist.count({ where: { ...where, createdAt: { gte: startOfMonth } } }),
      prisma.partyActivist.count({ where: { ...where, validationStatus: 'PASSED' } }),
      prisma.partyActivist.aggregate({ where, _avg: { trainingScore: true } }),
      prisma.partyActivist.count({ where: { ...where, approvalStatus: { not: 'DRAFT' } } }),
      prisma.partyActivist.count({ where: { ...where, approvalStatus: 'APPROVED' } }),
      prisma.partyActivist.count({ where: { ...where, approvalStatus: 'PENDING' } }),
      prisma.partyActivist.count({ where: { ...where, validationStatus: { in: ['WARNING', 'FAILED'] } } }),
    ]);

    const passRate = total > 0 ? Math.round((passedCount / total) * 100) : 0;
    const avgScore = Math.round(scores._avg?.trainingScore || 0);

    res.json({
      code: 0,
      data: { total, thisMonth, passRate, avgScore, submitted, approved, pending, abnormal },
      message: 'success',
    });
  } catch (error) {
    res.status(500).json({ code: 500, message: String(error) });
  }
}

export async function getByEducationLevel(req: Request, res: Response) {
  try {
    const stage = resolveStage(req.query.stage);
    const data = await prisma.partyActivist.groupBy({
      where: { stage },
      by: ['educationLevel'],
      _count: { id: true },
    });

    const labelMap: Record<string, string> = {
      UNDERGRADUATE: '本科',
      MASTER: '硕士研究生',
      DOCTOR: '博士研究生',
    };

    res.json({
      code: 0,
      data: data.map(item => ({
        name: labelMap[item.educationLevel] || item.educationLevel,
        value: item._count?.id || 0,
      })),
      message: 'success',
    });
  } catch (error) {
    res.status(500).json({ code: 500, message: String(error) });
  }
}

export async function getByGrade(req: Request, res: Response) {
  try {
    const stage = resolveStage(req.query.stage);
    const data = await prisma.partyActivist.groupBy({
      where: { stage },
      by: ['grade'],
      _count: { id: true },
      orderBy: { grade: 'asc' },
    });

    res.json({
      code: 0,
      data: data.map(item => ({
        name: String(item.grade),
        value: item._count?.id || 0,
      })),
      message: 'success',
    });
  } catch (error) {
    res.status(500).json({ code: 500, message: String(error) });
  }
}

export async function getByGender(req: Request, res: Response) {
  try {
    const stage = resolveStage(req.query.stage);
    const data = await prisma.partyActivist.groupBy({
      where: { stage },
      by: ['gender'],
      _count: { id: true },
    });

    const labelMap: Record<string, string> = { MALE: '男', FEMALE: '女' };

    res.json({
      code: 0,
      data: data.map(item => ({
        name: labelMap[item.gender] || item.gender,
        value: item._count?.id || 0,
      })),
      message: 'success',
    });
  } catch (error) {
    res.status(500).json({ code: 500, message: String(error) });
  }
}

export async function getByEthnicity(req: Request, res: Response) {
  try {
    const stage = resolveStage(req.query.stage);
    const data = await prisma.partyActivist.groupBy({
      where: { stage },
      by: ['ethnicity'],
      _count: { id: true },
      orderBy: { _count: { id: 'desc' } },
      take: 10,
    });

    res.json({
      code: 0,
      data: data.map(item => ({
        name: item.ethnicity,
        value: item._count?.id || 0,
      })),
      message: 'success',
    });
  } catch (error) {
    res.status(500).json({ code: 500, message: String(error) });
  }
}

export async function getMonthlyTrend(req: Request, res: Response) {
  try {
    const stage = resolveStage(req.query.stage);
    const now = new Date();
    const months: { name: string; value: number }[] = [];

    for (let i = 5; i >= 0; i--) {
      const start = new Date(now.getFullYear(), now.getMonth() - i, 1);
      const end = new Date(now.getFullYear(), now.getMonth() - i + 1, 1);
      
      const count = await prisma.partyActivist.count({
        where: { stage, createdAt: { gte: start, lt: end } },
      });

      months.push({
        name: `${start.getMonth() + 1}月`,
        value: count,
      });
    }

    res.json({ code: 0, data: months, message: 'success' });
  } catch (error) {
    res.status(500).json({ code: 500, message: String(error) });
  }
}

export async function getPlatformOverview(_req: Request, res: Response) {
  try {
    const now = new Date();
    const startOfMonth = new Date(now.getFullYear(), now.getMonth(), 1);
    const stages = ['ACTIVIST', 'DEVELOPMENT_TARGET', 'PROBATIONARY'] as const;

    const [total, thisMonth, pending, approved, abnormal, stageItems] = await Promise.all([
      prisma.partyActivist.count(),
      prisma.partyActivist.count({ where: { createdAt: { gte: startOfMonth } } }),
      prisma.partyActivist.count({ where: { approvalStatus: 'PENDING' } }),
      prisma.partyActivist.count({ where: { approvalStatus: 'APPROVED' } }),
      prisma.partyActivist.count({ where: { validationStatus: { in: ['WARNING', 'FAILED'] } } }),
      Promise.all(stages.map(async (stage) => {
        const [stageTotal, stageThisMonth, stagePending, stageApproved] = await Promise.all([
          prisma.partyActivist.count({ where: { stage } }),
          prisma.partyActivist.count({ where: { stage, createdAt: { gte: startOfMonth } } }),
          prisma.partyActivist.count({ where: { stage, approvalStatus: 'PENDING' } }),
          prisma.partyActivist.count({ where: { stage, approvalStatus: 'APPROVED' } }),
        ]);

        return {
          stage,
          label: STAGE_LABEL_MAP[stage],
          total: stageTotal,
          thisMonth: stageThisMonth,
          pending: stagePending,
          approved: stageApproved,
        };
      })),
    ]);

    res.json({
      code: 0,
      data: {
        total,
        thisMonth,
        pending,
        approved,
        abnormal,
        stages: stageItems,
      },
      message: 'success',
    });
  } catch (error) {
    res.status(500).json({ code: 500, message: String(error) });
  }
}
