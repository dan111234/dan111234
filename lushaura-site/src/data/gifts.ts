import type { Family } from './products';
// 상황별 추천. 순서는 i18n 의 occasions 와 같다. 제품군 전체는 family, 낱개는 sku 로 적는다.
export type GiftPick = { family: Family } | { sku: string };
export const giftPicks: GiftPick[][] = [
  [{ family: 'business-card-holders' }, { sku: 'LSA-PEN-RYU' }],
  [{ family: 'ballpoint-pens' }],
  [{ family: 'compact-mirrors' }, { sku: 'LSA-JBOX-BOTAN13' }],
  [{ sku: 'LSA-JBOX-TSURU10' }, { sku: 'LSA-JBOX-SHOKAKU11' }, { sku: 'LSA-MEISHI-JUCHO' }],
];
