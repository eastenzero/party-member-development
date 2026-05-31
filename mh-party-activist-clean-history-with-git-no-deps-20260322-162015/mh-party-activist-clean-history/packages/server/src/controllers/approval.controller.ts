import type { Request, Response } from 'express';
import { prisma } from '../lib/prisma.js';
import { resolveStage } from '../constants/stage.js';

async function getRecordByStage(id: number, stage: string) {
  const record = await prisma.partyActivist.findUnique({ where: { id } });
  if (!record || record.stage !== stage) {
    return null;
  }
  return record;
}

export async function getApprovalList(req: Request, res: Response) {
  try {
    const { status, page = 1, pageSize = 20 } = req.query;
    const stage = resolveStage(req.query.stage);
    const where: Record<string, unknown> = { stage };
    if (status) where.approvalStatus = status;

    const [list, total] = await Promise.all([
      prisma.partyActivist.findMany({
        where,
        skip: (Number(page) - 1) * Number(pageSize),
        take: Number(pageSize),
        orderBy: { createdAt: 'desc' },
        include: { approvalRecords: { orderBy: { createdAt: 'desc' }, take: 1 } },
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

export async function approveActivist(req: Request, res: Response) {
  try {
    const { id } = req.params;
    const { action, comment, approver } = req.body;
    const stage = resolveStage(req.body.stage || req.query.stage);

    const record = await getRecordByStage(Number(id), stage);
    if (!record) {
      return res.status(404).json({ code: 404, message: '记录不存在' });
    }

    if (!['APPROVE', 'REJECT', 'RETURN'].includes(action)) {
      return res.status(400).json({ code: 400, message: '无效的审批动作' });
    }
    if (!approver) {
      return res.status(400).json({ code: 400, message: '审批人不能为空' });
    }

    const statusMap: Record<string, string> = {
      APPROVE: 'APPROVED',
      REJECT: 'REJECTED',
      RETURN: 'RETURNED',
    };

    const [activist] = await prisma.$transaction([
      prisma.partyActivist.update({
        where: { id: Number(id) },
        data: { approvalStatus: statusMap[action] },
      }),
      prisma.approvalRecord.create({
        data: {
          activistId: Number(id),
          action,
          comment: comment || null,
          approver,
        },
      }),
    ]);

    res.json({
      code: 0,
      data: activist,
      message: action === 'APPROVE' ? '审批通过' : action === 'REJECT' ? '已驳回' : '已退回',
    });
  } catch (error) {
    res.status(500).json({ code: 500, message: String(error) });
  }
}

export async function getApprovalRecords(req: Request, res: Response) {
  try {
    const { id } = req.params;
    const stage = resolveStage(req.query.stage);
    const activist = await getRecordByStage(Number(id), stage);
    if (!activist) {
      return res.status(404).json({ code: 404, message: '记录不存在' });
    }

    const records = await prisma.approvalRecord.findMany({
      where: { activistId: Number(id) },
      orderBy: { createdAt: 'desc' },
    });
    res.json({ code: 0, data: records, message: 'success' });
  } catch (error) {
    res.status(500).json({ code: 500, message: String(error) });
  }
}

export async function submitForApproval(req: Request, res: Response) {
  try {
    const { id } = req.params;
    const stage = resolveStage(req.body.stage || req.query.stage);
    const submitter = String(req.body.submitter || '系统提交');
    const comment = req.body.comment ? String(req.body.comment) : null;
    const record = await getRecordByStage(Number(id), stage);
    if (!record) {
      return res.status(404).json({ code: 404, message: '记录不存在' });
    }

    const [activist] = await prisma.$transaction([
      prisma.partyActivist.update({
        where: { id: Number(id) },
        data: { approvalStatus: 'PENDING' },
      }),
      prisma.approvalRecord.create({
        data: {
          activistId: Number(id),
          action: 'SUBMIT',
          comment,
          approver: submitter,
        },
      }),
    ]);
    res.json({ code: 0, data: activist, message: '已提交审批' });
  } catch (error) {
    res.status(500).json({ code: 500, message: String(error) });
  }
}

export async function getApprovalStats(req: Request, res: Response) {
  try {
    const stage = resolveStage(req.query.stage);
    const [pending, approved, rejected, returned] = await Promise.all([
      prisma.partyActivist.count({ where: { stage, approvalStatus: 'PENDING' } }),
      prisma.partyActivist.count({ where: { stage, approvalStatus: 'APPROVED' } }),
      prisma.partyActivist.count({ where: { stage, approvalStatus: 'REJECTED' } }),
      prisma.partyActivist.count({ where: { stage, approvalStatus: 'RETURNED' } }),
    ]);
    res.json({
      code: 0,
      data: { pending, approved, rejected, returned, total: pending + approved + rejected + returned },
      message: 'success',
    });
  } catch (error) {
    res.status(500).json({ code: 500, message: String(error) });
  }
}
