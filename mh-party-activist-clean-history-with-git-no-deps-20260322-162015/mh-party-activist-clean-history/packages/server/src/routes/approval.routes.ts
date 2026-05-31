import { Router } from 'express';
import {
  getApprovalList,
  approveActivist,
  getApprovalRecords,
  submitForApproval,
  getApprovalStats,
} from '../controllers/approval.controller.js';

export const approvalRouter = Router();

approvalRouter.get('/', getApprovalList);
approvalRouter.get('/stats', getApprovalStats);
approvalRouter.get('/:id/records', getApprovalRecords);
approvalRouter.post('/:id/submit', submitForApproval);
approvalRouter.post('/:id/approve', approveActivist);
