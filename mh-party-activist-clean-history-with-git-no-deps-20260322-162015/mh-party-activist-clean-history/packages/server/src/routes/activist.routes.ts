import { Router } from 'express';
import {
  getActivists,
  getActivistById,
  createActivist,
  updateActivist,
  deleteActivist,
  batchDeleteActivists,
  validateActivist,
  exportActivists,
  deleteTestData,
} from '../controllers/activist.controller.js';

export const activistRouter = Router();

activistRouter.get('/', getActivists);
activistRouter.get('/export', exportActivists);
activistRouter.post('/validate', validateActivist);
activistRouter.post('/batch-delete', batchDeleteActivists);
activistRouter.delete('/test-data', deleteTestData);
activistRouter.get('/:id', getActivistById);
activistRouter.post('/', createActivist);
activistRouter.put('/:id', updateActivist);
activistRouter.delete('/:id', deleteActivist);
