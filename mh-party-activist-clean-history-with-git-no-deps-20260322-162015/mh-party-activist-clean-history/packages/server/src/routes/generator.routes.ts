import { Router } from 'express';
import { generateTestData } from '../controllers/generator.controller.js';

export const generatorRouter = Router();

generatorRouter.post('/activists', generateTestData);
