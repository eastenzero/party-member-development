import type { PartyStage } from '@mh/shared';

export const DEFAULT_STAGE: PartyStage = 'ACTIVIST';

export const STAGE_LABEL_MAP: Record<PartyStage, string> = {
  ACTIVIST: '积极分子',
  DEVELOPMENT_TARGET: '发展对象',
  PROBATIONARY: '预备党员',
};

export const STAGE_EXPORT_TITLE_MAP: Record<PartyStage, string> = {
  ACTIVIST: '山东第一医科大学（山东省医学科学院）学生入党积极分子备案表',
  DEVELOPMENT_TARGET: '山东第一医科大学（山东省医学科学院）学生发展对象备案表',
  PROBATIONARY: '山东第一医科大学（山东省医学科学院）学生预备党员备案表',
};

export const STAGE_EXPORT_FILENAME_MAP: Record<PartyStage, string> = {
  ACTIVIST: '入党积极分子备案表',
  DEVELOPMENT_TARGET: '发展对象备案表',
  PROBATIONARY: '预备党员备案表',
};

export function resolveStage(value: unknown): PartyStage {
  const stage = String(value || '').toUpperCase();
  if (stage === 'DEVELOPMENT_TARGET' || stage === 'PROBATIONARY' || stage === 'ACTIVIST') {
    return stage;
  }
  return DEFAULT_STAGE;
}
