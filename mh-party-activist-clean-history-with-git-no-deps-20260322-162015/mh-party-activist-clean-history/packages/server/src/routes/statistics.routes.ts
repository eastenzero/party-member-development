import { Router } from 'express';
import {
  getOverview,
  getPlatformOverview,
  getByEducationLevel,
  getByGrade,
  getByGender,
  getByEthnicity,
  getMonthlyTrend,
} from '../controllers/statistics.controller.js';

export const statisticsRouter = Router();

statisticsRouter.get('/overview', getOverview);
statisticsRouter.get('/platform-overview', getPlatformOverview);
statisticsRouter.get('/by-education', getByEducationLevel);
statisticsRouter.get('/by-grade', getByGrade);
statisticsRouter.get('/by-gender', getByGender);
statisticsRouter.get('/by-ethnicity', getByEthnicity);
statisticsRouter.get('/monthly-trend', getMonthlyTrend);
