import type { Request, Response, NextFunction } from 'express';
import { ZodError } from 'zod';

export class AppError extends Error {
  constructor(
    public statusCode: number,
    public message: string,
    public code?: string
  ) {
    super(message);
    this.name = 'AppError';
  }
}

export class ValidationError extends AppError {
  constructor(
    public message: string,
    public errors: { field: string; message: string }[]
  ) {
    super(422, message, 'VALIDATION_ERROR');
    this.name = 'ValidationError';
  }
}

export class NotFoundError extends AppError {
  constructor(resource: string = '资源') {
    super(404, `${resource}不存在`, 'NOT_FOUND');
    this.name = 'NotFoundError';
  }
}

export class BadRequestError extends AppError {
  constructor(message: string = '请求参数错误') {
    super(400, message, 'BAD_REQUEST');
    this.name = 'BadRequestError';
  }
}

interface ErrorResponse {
  code: number;
  message: string;
  errors?: { field: string; message: string }[];
  stack?: string;
}

export function errorHandler(
  err: Error,
  _req: Request,
  res: Response,
  _next: NextFunction
): void {
  console.error(`[Error] ${err.name}: ${err.message}`);
  if (process.env.NODE_ENV !== 'production') {
    console.error(err.stack);
  }

  const response: ErrorResponse = {
    code: 500,
    message: '服务器内部错误',
  };

  if (err instanceof AppError) {
    response.code = err.statusCode;
    response.message = err.message;
    if (err instanceof ValidationError) {
      response.errors = err.errors;
    }
  } else if (err instanceof ZodError) {
    response.code = 422;
    response.message = '数据校验失败';
    response.errors = err.errors.map(e => ({
      field: e.path.join('.'),
      message: e.message,
    }));
  } else if (err.name === 'PrismaClientKnownRequestError') {
    const prismaErr = err as { code?: string };
    if (prismaErr.code === 'P2025') {
      response.code = 404;
      response.message = '记录不存在';
    } else if (prismaErr.code === 'P2002') {
      response.code = 409;
      response.message = '数据已存在';
    }
  }

  if (process.env.NODE_ENV !== 'production' && response.code === 500) {
    response.stack = err.stack;
  }

  res.status(response.code).json(response);
}

export function asyncHandler(
  fn: (req: Request, res: Response, next: NextFunction) => Promise<void>
) {
  return (req: Request, res: Response, next: NextFunction) => {
    Promise.resolve(fn(req, res, next)).catch(next);
  };
}
