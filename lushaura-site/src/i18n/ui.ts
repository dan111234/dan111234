import type { Family } from '../data/products';

type QA = { q: string; a: string };
export type FaqId = 'real' | 'photo' | 'care' | 'tap' | 'refill' | 'usSoon' | 'usLive';
export type FamilyText = {
  name: string; short: string; title: string; description: string; lead: string;
  facts: [string, string][];
  stories: { image: string; alt: string; title: string; body: string }[];
};
type Page = { title: string; description: string; h1: string };

export type UI = {
  langName: string; otherLangName: string; skip: string; newTab: string; breadcrumb: string;
  nav: Record<'shop' | 'motifs' | 'gifts' | 'about' | 'faq' | 'privacy' | 'home' | 'menu' | 'close' | 'main' | 'language', string>;
  hint: { text: string; close: string };
  home: Page & Record<'lead' | 'cta' | 'cta2' | 'heroAlt' | 'motifTitle' | 'motifLead' | 'sizeTitle' | 'sizeLead' | 'sizeRegion' | 'sizeOpenNote' | 'shellTitle' | 'shellLead' | 'shellHonest' | 'shellLink' | 'shellAlt' | 'giftTitle' | 'giftLink' | 'giftAlt' | 'buyTitle' | 'buyLead', string>;
  families: Record<Family, FamilyText>;
  family: Record<'choose' | 'meaning' | 'size' | 'details' | 'features' | 'sizes' | 'care' | 'careBody' | 'questions' | 'allQuestions' | 'sameMotif' | 'openCaption' | 'tapNote' | 'video' | 'playVideo', string>;
  buy: Record<'us' | 'jpFromUs' | 'jp' | 'soon' | 'shipNote' | 'price' | 'statusUs' | 'statusJp' | 'usSoonBody' | 'usLiveBody' | 'jpBody' | 'shop', string>;
  motifs: Page & Record<'lead' | 'leadTouch' | 'jump' | 'pieces', string>;
  gifts: Page & Record<'lead' | 'boxTitle' | 'boxBody' | 'boxAlt' | 'motifLink', string>;
  /** 순서는 src/data/gifts.ts 의 추천 목록과 같다 */
  occasions: { name: string; why: string }[];
  about: Page & { lead: string; heroAlt: string; detailAlt: string; blocks: { title: string; body: string }[]; careTitle: string; care: string[] };
  faq: Page & { items: Partial<Record<FaqId, QA>> };
  privacy: Page & { body: string[] };
  footer: Record<'shop' | 'learn' | 'line' | 'sold' | 'contact', string>;
};
