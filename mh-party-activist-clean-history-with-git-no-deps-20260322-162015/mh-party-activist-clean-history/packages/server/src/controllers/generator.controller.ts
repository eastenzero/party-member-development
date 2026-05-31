import type { Request, Response } from 'express';
import { prisma } from '../lib/prisma.js';
import { generateActivists } from '../generators/activist.generator.js';
import { resolveStage } from '../constants/stage.js';

export async function generateTestData(req: Request, res: Response) {
  try {
    const { count = 10 } = req.body;
    const stage = resolveStage(req.body.stage || req.query.stage);
    const num = Math.min(Math.max(1, Number(count)), 1000);

    const data = generateActivists(num, stage);
    
    const result = await prisma.partyActivist.createMany({
      data: data.map(item => ({
        ...item,
        isTestData: true,
      })),
    });

    res.json({
      code: 0,
      data: { count: result.count },
      message: `成功生成 ${result.count} 条测试数据`,
    });
  } catch (error) {
    res.status(500).json({ code: 500, message: String(error) });
  }
}
