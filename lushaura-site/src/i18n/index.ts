import { en } from './en';
import { ja } from './ja';
import type { Lang } from './types';
import type { UI } from './ui';
export type { Lang } from './types';
export const ui: Record<Lang, UI> = { en, ja };
/** 언어에 맞는 내부 주소. path 는 '/' 로 시작하고 끝난다. */
export const href = (lang: Lang, path: string) => (lang === 'ja' ? `/ja${path}` : path);
