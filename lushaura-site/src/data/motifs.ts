import type { Text } from '../i18n/types';

export type MotifId = 'crane' | 'dragon' | 'butterfly' | 'plum' | 'peony' | 'longlife' | 'garden' | 'scroll';

export type Motif = {
  id: MotifId;
  name: Text;
  meaning: Text;
  /** 문양 확대 사진. shape: panel = 검은 판, round = 손거울 */
  image: { src: string; shape: 'panel' | 'round'; alt: Text };
};

export const motifs: Motif[] = [
  {
    id: 'crane',
    name: { en: 'Crane', ja: '鶴' },
    meaning: { en: 'Long life and grace', ja: '長寿と気品' },
    image: {
      src: 'motifs/crane', shape: 'panel',
      alt: { en: 'Two cranes facing each other under a red sun, with shell pines below', ja: '赤い太陽の下で向かい合う2羽の鶴と、足もとに広がる松の螺鈿' },
    },
  },
  {
    id: 'dragon',
    name: { en: 'Dragon', ja: '龍' },
    meaning: { en: 'Rising to success', ja: '飛躍と成功' },
    image: {
      src: 'motifs/dragon', shape: 'panel',
      alt: { en: 'A dragon among clouds, reaching for a green jewel above the waves', ja: '雲と波の間で緑の珠を追う龍の螺鈿' },
    },
  },
  {
    id: 'plum',
    name: { en: 'Plum blossom', ja: '梅' },
    meaning: { en: 'Perseverance and dignity', ja: '忍耐と気高さ' },
    image: {
      src: 'products/mirror-ume', shape: 'round',
      alt: { en: 'Pink plum blossoms on black, on the lid of a round mirror', ja: '黒地に桃色の梅が咲く、丸い手鏡のふた' },
    },
  },
  {
    id: 'longlife',
    name: { en: 'Ten symbols of long life', ja: '十長生' },
    meaning: { en: 'A wish for a long life', ja: '不老長寿の願い' },
    image: {
      src: 'motifs/longlife', shape: 'panel',
      alt: { en: 'Cranes, turtles, a pine, a peach tree, mountains and the sun in one landscape', ja: '鶴、亀、松、桃、山、太陽を描いた十長生の風景' },
    },
  },
  {
    id: 'butterfly',
    name: { en: 'Butterfly', ja: '蝶' },
    meaning: { en: 'Joy and happiness', ja: '喜びと幸福' },
    image: {
      src: 'products/mirror-hanacho', shape: 'round',
      alt: { en: 'Butterflies and small flowers in many colors on black, on the lid of a round mirror', ja: '黒地に色とりどりの蝶と小花が舞う、丸い手鏡のふた' },
    },
  },
  {
    id: 'peony',
    name: { en: 'Peony', ja: '牡丹' },
    meaning: { en: 'Wealth and honor', ja: '富貴' },
    image: {
      src: 'motifs/peony', shape: 'panel',
      alt: { en: 'White, purple and green peonies with two butterflies', ja: '白、紫、緑の牡丹と2匹の蝶の螺鈿' },
    },
  },
  {
    id: 'garden',
    name: { en: 'Flowers and insects', ja: '草虫図' },
    meaning: { en: 'A thriving family', ja: '子孫繁栄' },
    image: {
      src: 'products/mirror-sochu', shape: 'round',
      alt: { en: 'Yellow flowers, butterflies and a frog on pale shell, on the lid of a round mirror', ja: '白い貝の上に黄色い花、蝶、蛙を描いた丸い手鏡のふた' },
    },
  },
  {
    id: 'scroll',
    name: { en: 'Scrolling vine', ja: '唐草' },
    meaning: { en: 'Prosperity and good ties', ja: '繁栄と良縁' },
    image: {
      src: 'motifs/scroll', shape: 'panel',
      alt: { en: 'Scrolling vines around a purple flower inside a diamond frame', ja: '菱形の中心に紫の花を置き、唐草で埋めた螺鈿' },
    },
  },
];

export const motif = (id: MotifId) => motifs.find((m) => m.id === id)!;
