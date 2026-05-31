import express from 'express';
import cors from 'cors';
import { activistRouter } from './routes/activist.routes.js';
import { statisticsRouter } from './routes/statistics.routes.js';
import { generatorRouter } from './routes/generator.routes.js';
import { importRouter } from './routes/import.routes.js';
import { approvalRouter } from './routes/approval.routes.js';
import { errorHandler } from './middlewares/error.middleware.js';
import { requestLogger } from './middlewares/logger.middleware.js';

const app = express();
const PORT = process.env.PORT || 3001;

app.use(cors());
app.use(express.json());
app.use(requestLogger);

app.use('/api/v1/activists', activistRouter);
app.use('/api/v1/statistics', statisticsRouter);
app.use('/api/v1/generator', generatorRouter);
app.use('/api/v1/import', importRouter);
app.use('/api/v1/approval', approvalRouter);

app.get('/api/health', (_req, res) => {
  res.json({ status: 'ok', timestamp: new Date().toISOString() });
});

app.use(errorHandler);

app.listen(PORT, () => {
  console.log(`Server running on http://localhost:${PORT}`);
});

export default app;
