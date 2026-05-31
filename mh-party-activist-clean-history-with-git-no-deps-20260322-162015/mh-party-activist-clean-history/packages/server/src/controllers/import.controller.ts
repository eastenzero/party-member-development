import type { Request, Response } from 'express';
import { prisma } from '../lib/prisma.js';
import { parseExcelFile } from '../services/import.service.js';
import { resolveStage } from '../constants/stage.js';

export async function importFromExcel(req: Request, res: Response) {
  try {
    if (!req.file) {
      return res.status(400).json({ code: 400, message: '请上传Excel文件' });
    }

    const stage = resolveStage(req.body.stage || req.query.stage);
    const buffer = req.file.buffer;
    const result = await parseExcelFile(buffer as Buffer, stage);

    if (result.data.length === 0) {
      return res.status(422).json({
        code: 422,
        message: '未解析到有效数据',
        errors: result.errors,
      });
    }

    const created = await prisma.partyActivist.createMany({
      data: result.data,
    });

    res.json({
      code: 0,
      data: {
        total: result.success + result.failed,
        success: created.count,
        failed: result.failed,
        errors: result.errors.slice(0, 10),
      },
      message: `成功导入 ${created.count} 条，失败 ${result.failed} 条`,
    });
  } catch (error) {
    res.status(500).json({ code: 500, message: String(error) });
  }
}
