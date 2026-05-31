import type { PartyStage } from '@mh/shared';

export type StageRouteKey = 'activist' | 'development-target' | 'probationary';

export const STAGE_ROUTE_TO_VALUE: Record<StageRouteKey, PartyStage> = {
  activist: 'ACTIVIST',
  'development-target': 'DEVELOPMENT_TARGET',
  probationary: 'PROBATIONARY',
};

export const STAGE_VALUE_TO_ROUTE: Record<PartyStage, StageRouteKey> = {
  ACTIVIST: 'activist',
  DEVELOPMENT_TARGET: 'development-target',
  PROBATIONARY: 'probationary',
};

export const STAGE_META: Record<PartyStage, { moduleName: string; shortName: string; stageLabel: string }> = {
  ACTIVIST: {
    moduleName: '积极分子管理',
    shortName: '积极分子',
    stageLabel: '入党积极分子',
  },
  DEVELOPMENT_TARGET: {
    moduleName: '发展对象管理',
    shortName: '发展对象',
    stageLabel: '发展对象',
  },
  PROBATIONARY: {
    moduleName: '预备党员管理',
    shortName: '预备党员',
    stageLabel: '预备党员',
  },
};

export function getStageFromRoute(stageKey?: string): PartyStage {
  if (stageKey === 'development-target') {
    return 'DEVELOPMENT_TARGET';
  }
  if (stageKey === 'probationary') {
    return 'PROBATIONARY';
  }
  return 'ACTIVIST';
}

export function getStageRoutePath(stage: PartyStage): string {
  return `/module/${STAGE_VALUE_TO_ROUTE[stage]}`;
}
