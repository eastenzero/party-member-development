import type { Request, Response, NextFunction } from 'express';

const colors = {
  reset: '\x1b[0m',
  green: '\x1b[32m',
  yellow: '\x1b[33m',
  red: '\x1b[31m',
  cyan: '\x1b[36m',
  gray: '\x1b[90m',
};

function getStatusColor(status: number): string {
  if (status >= 500) return colors.red;
  if (status >= 400) return colors.yellow;
  if (status >= 300) return colors.cyan;
  return colors.green;
}

function formatDate(): string {
  const now = new Date();
  return now.toISOString().replace('T', ' ').slice(0, 19);
}

export function requestLogger(req: Request, res: Response, next: NextFunction): void {
  const start = Date.now();
  const { method, url } = req;

  res.on('finish', () => {
    const duration = Date.now() - start;
    const { statusCode } = res;
    const statusColor = getStatusColor(statusCode);
    
    console.log(
      `${colors.gray}[${formatDate()}]${colors.reset} ` +
      `${statusColor}${statusCode}${colors.reset} ` +
      `${method.padEnd(7)} ${url} ` +
      `${colors.gray}${duration}ms${colors.reset}`
    );
  });

  next();
}
