import type { Text } from '../i18n/types';
import type { MotifId } from './motifs';

export type Family = 'compact-mirrors' | 'ballpoint-pens' | 'jewelry-boxes' | 'business-card-holders' | 'card-cases';

// ── 판매처 ─────────────────────────────────────────────
// 미국 아마존에 등록되면 us 를 { asin: 'B0XXXXXXXX', status: 'live' } 로 바꾼다.
export type Market = { asin: string | null; url?: string; status: 'live' | 'coming_soon' };
export type ProductImage = { src: string; alt: Text; role: 'main' | 'detail' | 'open' | 'gift'; photo?: boolean };
export type Product = {
  sku: string;
  /** 주소 뒤에 붙는 이름. 예: /compact-mirrors/#ume */
  slug: string;
  family: Family;
  motifs: MotifId[];
  name: Text;
  /** 문양의 기본 뜻과 다르게 쓰는 제품만 적는다 */
  meaning?: Text;
  /** 보석함처럼 제품마다 크기와 특징이 다를 때만 적는다 */
  size?: Text;
  features?: Text;
  jp: Market;
  us: Market;
  images: ProductImage[];
};

/** 카드케이스에 들어가는 최대 매수. 바뀌면 이 숫자만 고친다. */
export const CARD_CASE_MAX = 7;

export const familyOrder: Family[] = ['compact-mirrors', 'ballpoint-pens', 'jewelry-boxes', 'business-card-holders', 'card-cases'];

const usSoon: Market = { asin: null, status: 'coming_soon' };
const jp = (asin: string): Market => ({ asin, status: 'live' });

const mirrorOpen: ProductImage = {
  src: 'products/mirror-open', role: 'open',
  alt: { en: 'White butterfly compact mirror standing open, with a mirror inside', ja: '開いた状態の白い蝶のコンパクトミラー。内側に鏡が見える' },
};
const penImages = (id: string, en: string, ja: string): ProductImage[] => [
  { src: `products/pen-${id}`, role: 'main', photo: true, alt: { en: `Black ballpoint pen with ${en} and gold-tone trim`, ja: `${ja}の文様に金色のクリップが付いた黒いボールペン` } },
  { src: `products/pen-${id}-detail`, role: 'detail', alt: { en: `Close view of ${en} on the pen barrel`, ja: `ボールペンの軸に入った${ja}の文様` } },
  { src: `products/pen-${id}-case`, role: 'gift', alt: { en: 'The pen lying in its black gift case', ja: '黒いギフトケースに収めたボールペン' } },
];
const holderImages = (id: string, en: string, ja: string): ProductImage[] => [
  { src: `products/meishi-${id}`, role: 'main', alt: { en: `Steel business card holder with ${en}, slightly open`, ja: `${ja}の名刺入れ。ふたを少し開けた状態` } },
  { src: `products/meishi-${id}-front`, role: 'detail', alt: { en: `Front of the card holder with ${en}`, ja: `${ja}の名刺入れの正面` } },
  { src: `products/meishi-${id}-gift`, role: 'gift', alt: { en: 'The card holder in its black gift box with gray satin', ja: '灰色のサテンを敷いた黒いギフトボックス入りの名刺入れ' } },
];

export const products: Product[] = [
  // ── 손거울 ──
  {
    sku: 'LSA-MIRROR-UME', slug: 'ume', family: 'compact-mirrors', motifs: ['plum'],
    name: { en: 'Plum Blossom Compact Mirror', ja: '螺鈿コンパクトミラー 梅' },
    jp: jp('B0HPJD59NT'), us: usSoon,
    images: [{ src: 'products/mirror-ume', role: 'main', alt: { en: 'Black compact mirror with pink plum blossoms, closed', ja: '桃色の梅を描いた黒いコンパクトミラー。閉じた状態' } }, mirrorOpen],
  },
  {
    sku: 'LSA-MIRROR-HANACHO', slug: 'hanacho', family: 'compact-mirrors', motifs: ['butterfly'],
    name: { en: 'Flowers and Butterflies Compact Mirror', ja: '螺鈿コンパクトミラー 花と蝶' },
    jp: jp('B0HPHZ93D6'), us: usSoon,
    images: [{ src: 'products/mirror-hanacho', role: 'main', alt: { en: 'Black compact mirror with bright butterflies and small flowers, closed', ja: '色鮮やかな蝶と小花を描いた黒いコンパクトミラー。閉じた状態' } }, mirrorOpen],
  },
  {
    sku: 'LSA-MIRROR-SOCHU', slug: 'sochu', family: 'compact-mirrors', motifs: ['garden'],
    name: { en: 'Garden Insects Compact Mirror', ja: '螺鈿コンパクトミラー 草虫図' },
    jp: jp('B0HPJ6SXRK'), us: usSoon,
    images: [{ src: 'products/mirror-sochu', role: 'main', alt: { en: 'Pale shell compact mirror with yellow flowers, butterflies and a frog, closed', ja: '黄色い花、蝶、蛙を描いた白い貝のコンパクトミラー。閉じた状態' } }, mirrorOpen],
  },
  {
    sku: 'LSA-MIRROR-SHIROCHO', slug: 'shirocho', family: 'compact-mirrors', motifs: ['butterfly'],
    name: { en: 'White Butterfly Compact Mirror', ja: '螺鈿コンパクトミラー 白い蝶' },
    meaning: { en: 'Happiness on its way', ja: '幸せの訪れ' },
    jp: jp('B0HPJ9YXCT'), us: usSoon,
    images: [{ src: 'products/mirror-shirocho', role: 'main', alt: { en: 'Pale shell compact mirror with large yellow and red butterflies, closed', ja: '黄色と赤の大きな蝶を描いた白い貝のコンパクトミラー。閉じた状態' } }, mirrorOpen],
  },
  {
    sku: 'LSA-MIRROR-BOTAN', slug: 'botan', family: 'compact-mirrors', motifs: ['peony'],
    name: { en: 'White Peony Compact Mirror', ja: '螺鈿コンパクトミラー 白牡丹' },
    jp: jp('B0HPJ3HDV7'), us: usSoon,
    images: [{ src: 'products/mirror-botan', role: 'main', alt: { en: 'Pale shell compact mirror with red, yellow and pink peonies, closed', ja: '赤、黄、桃色の牡丹を描いた白い貝のコンパクトミラー。閉じた状態' } }, mirrorOpen],
  },
  // ── 볼펜 ──
  {
    sku: 'LSA-PEN-RYU', slug: 'ryu', family: 'ballpoint-pens', motifs: ['dragon'],
    name: { en: 'Dragon Ballpoint Pen', ja: '螺鈿ボールペン 龍' },
    jp: jp('B0HPJD8WV3'), us: usSoon, images: penImages('ryu', 'a pale green shell dragon', '淡い緑の龍'),
  },
  {
    sku: 'LSA-PEN-TSURU', slug: 'tsuru', family: 'ballpoint-pens', motifs: ['crane'],
    name: { en: 'Crane and Flower Ballpoint Pen', ja: '螺鈿ボールペン 花と鶴' },
    jp: jp('B0HPJ85HDT'), us: usSoon, images: penImages('tsuru', 'a white shell crane and flower', '白い鶴と花'),
  },
  {
    sku: 'LSA-PEN-HAKUBAI', slug: 'hakubai', family: 'ballpoint-pens', motifs: ['plum'],
    name: { en: 'White Plum Ballpoint Pen', ja: '螺鈿ボールペン 白梅' },
    jp: jp('B0HPJD59WQ'), us: usSoon, images: penImages('hakubai', 'white shell plum blossoms', '白い梅'),
  },
  {
    sku: 'LSA-PEN-KOUBAI', slug: 'koubai', family: 'ballpoint-pens', motifs: ['plum'],
    name: { en: 'Red Plum Ballpoint Pen', ja: '螺鈿ボールペン 紅梅' },
    jp: jp('B0HPHZ8BP3'), us: usSoon, images: penImages('koubai', 'pink and purple shell plum blossoms', '桃色と紫の梅'),
  },
  // ── 보석함 ──
  {
    sku: 'LSA-SSANGHAP-CHO', slug: 'cho', family: 'jewelry-boxes', motifs: ['butterfly', 'scroll'],
    name: { en: 'Butterfly Double Jewelry Box', ja: '螺鈿ジュエリーボックス 蝶と唐草' },
    size: { en: 'About 5.5 × 2.8 × 2.8 in (14 × 7 × 7 cm)', ja: '約14 × 7 × 7 cm' },
    features: { en: 'Opens from the center to both sides. Four drawers with red lining.', ja: '中央から左右に開き、中に引き出しが4つ。内張りは赤です。' },
    jp: jp('B0HPJYZKRZ'), us: usSoon,
    images: [
      { src: 'products/ssanghap-cho', role: 'main', alt: { en: 'Black double jewelry box with shell butterflies and vines, closed', ja: '蝶と唐草の螺鈿をあしらった黒いジュエリーボックス。閉じた状態' } },
      { src: 'products/ssanghap-cho-open', role: 'open', photo: true, alt: { en: 'The double box swung open with two red-lined drawers pulled out', ja: '左右に開き、赤い内張りの引き出しを2つ引き出した状態' } },
      { src: 'products/ssanghap-cho-front', role: 'detail', alt: { en: 'The open box from the front, showing four drawers with shell butterflies', ja: '開いた箱の正面。蝶の螺鈿が付いた引き出しが4つ並ぶ' } },
    ],
  },
  {
    sku: 'LSA-JBOX-TSURU10', slug: 'tsuru', family: 'jewelry-boxes', motifs: ['crane'],
    name: { en: 'Crane Jewelry Box', ja: '螺鈿ジュエリーボックス 鶴' },
    meaning: { en: 'Long life and good fortune', ja: '長寿と幸運' },
    size: { en: 'About 3.9 × 3.9 × 2.4 in (10 × 10 × 6 cm)', ja: '約10 × 10 × 6 cm' },
    features: { en: 'A ring holder inside and a turtle-shaped clasp.', ja: '内側にリングホルダー、留め具は亀の形です。' },
    jp: jp('B0HPJJ7FSD'), us: usSoon,
    images: [
      { src: 'products/jbox-tsuru10', role: 'main', alt: { en: 'Square black jewelry box with two shell cranes and purple pines on the lid', ja: 'ふたに2羽の鶴と紫の松を配した、黒い正方形のジュエリーボックス' } },
      { src: 'products/jbox-tsuru10-top', role: 'detail', alt: { en: 'The lid from above, with cranes, pines and a moon', ja: '真上から見たふた。鶴と松、月の文様' } },
      { src: 'products/jbox-tsuru10-front', role: 'detail', alt: { en: 'The front of the box with its turtle-shaped clasp', ja: '亀の形の留め具が付いた箱の正面' } },
    ],
  },
  {
    sku: 'LSA-JBOX-SHOKAKU11', slug: 'shokaku', family: 'jewelry-boxes', motifs: ['crane'],
    name: { en: 'Crane and Pine Jewelry Box', ja: '螺鈿ジュエリーボックス 松鶴' },
    size: { en: 'About 4.3 × 3.0 × 2.4 in (11 × 7.5 × 6 cm)', ja: '約11 × 7.5 × 6 cm' },
    features: { en: 'Shell decoration on the lid and the sides.', ja: 'ふたから側面まで螺鈿で飾っています。' },
    jp: jp('B0HPK1DDG9'), us: usSoon,
    images: [
      { src: 'products/jbox-shokaku11', role: 'main', alt: { en: 'Black jewelry box with two cranes under a red sun, flowers on the sides', ja: '赤い太陽の下に2羽の鶴、側面に花をあしらった黒いジュエリーボックス' } },
      { src: 'products/jbox-shokaku11-top', role: 'detail', alt: { en: 'The lid from above, with cranes framed by a shell border', ja: '真上から見たふた。貝の縁取りの中に鶴の文様' } },
      { src: 'products/jbox-shokaku11-front', role: 'detail', alt: { en: 'The front of the box with shell flowers and a turtle-shaped clasp', ja: '花の螺鈿と亀の形の留め具が見える箱の正面' } },
    ],
  },
  {
    sku: 'LSA-JBOX-BOTAN13', slug: 'botan', family: 'jewelry-boxes', motifs: ['peony'],
    name: { en: 'Peony Jewelry Box', ja: '螺鈿ジュエリーボックス 牡丹' },
    size: { en: 'About 5.3 × 3.5 × 2.2 in (13.5 × 9 × 5.5 cm)', ja: '約13.5 × 9 × 5.5 cm' },
    features: { en: 'A mirror inside the lid, a burgundy velvet ring holder and a butterfly-shaped clasp.', ja: 'ふたの裏に鏡、内側はバーガンディのベルベットのリングホルダー。留め具は蝶の形です。' },
    jp: jp('B0HPJTC6VN'), us: usSoon,
    images: [
      { src: 'products/jbox-botan13', role: 'main', alt: { en: 'Black jewelry box with white, purple and green peonies and butterflies', ja: '白、紫、緑の牡丹と蝶をあしらった黒いジュエリーボックス' } },
      { src: 'products/jbox-botan13-top', role: 'detail', alt: { en: 'The lid from above, with peonies framed by a shell border', ja: '真上から見たふた。貝の縁取りの中に牡丹の文様' } },
      { src: 'products/jbox-botan13-front', role: 'detail', alt: { en: 'The front of the box with its butterfly-shaped clasp', ja: '蝶の形の留め具が付いた箱の正面' } },
    ],
  },
  // ── 명함케이스 ──
  {
    sku: 'LSA-MEISHI-JUCHO', slug: 'jucho', family: 'business-card-holders', motifs: ['longlife'],
    name: { en: 'Ten Symbols of Long Life Card Holder', ja: '螺鈿名刺入れ 十長生' },
    jp: jp('B0HPNPB28M'), us: usSoon, images: holderImages('jucho', 'cranes, turtles and a pine tree', '鶴、亀、松を描いた十長生'),
  },
  {
    sku: 'LSA-MEISHI-SHOKAKU', slug: 'shokaku', family: 'business-card-holders', motifs: ['crane'],
    name: { en: 'Crane and Pine Card Holder', ja: '螺鈿名刺入れ 松鶴' },
    jp: jp('B0HPNTQ4J7'), us: usSoon, images: holderImages('shokaku', 'two cranes beside a pond', '水辺に2羽の鶴が立つ松鶴'),
  },
  {
    sku: 'LSA-MEISHI-UNKAKU', slug: 'unkaku', family: 'business-card-holders', motifs: ['crane'],
    name: { en: 'Crane in Clouds Card Holder', ja: '螺鈿名刺入れ 雲鶴' },
    meaning: { en: 'Integrity and rising high', ja: '高潔と飛躍' },
    jp: jp('B0HPNP1Y3R'), us: usSoon, images: holderImages('unkaku', 'two cranes flying past a moon', '月と雲の間を2羽の鶴が飛ぶ雲鶴'),
  },
  // ── 카드케이스 ──
  {
    sku: 'LSA-CC-RYU', slug: 'ryu', family: 'card-cases', motifs: ['dragon'],
    name: { en: 'Dragon Card Case', ja: '螺鈿カードケース 龍' },
    jp: jp('B0HPNRTKCG'), us: usSoon,
    images: [{ src: 'products/cc-ryu', role: 'main', alt: { en: 'Aluminum card case with a shell dragon in clouds on black', ja: '黒地に雲と龍の螺鈿をあしらったアルミのカードケース' } }],
  },
  {
    sku: 'LSA-CC-SHOKAKU', slug: 'shokaku', family: 'card-cases', motifs: ['crane'],
    name: { en: 'Crane and Pine Card Case', ja: '螺鈿カードケース 松鶴' },
    jp: jp('B0HPNM4JYP'), us: usSoon,
    images: [{ src: 'products/cc-shokaku', role: 'main', alt: { en: 'Aluminum card case with two shell cranes beside a pond on black', ja: '黒地に水辺の鶴の螺鈿をあしらったアルミのカードケース' } }],
  },
  {
    sku: 'LSA-CC-KARAKUSA', slug: 'karakusa', family: 'card-cases', motifs: ['scroll'],
    name: { en: 'Scrolling Vine Card Case', ja: '螺鈿カードケース 唐草' },
    jp: jp('B0HPNWSV91'), us: usSoon,
    images: [{ src: 'products/cc-karakusa', role: 'main', alt: { en: 'Aluminum card case covered in shell scrolling vines', ja: '全面に唐草の螺鈿をあしらったアルミのカードケース' } }],
  },
];

export const byFamily = (f: Family) => products.filter((p) => p.family === f);
export const byMotif = (m: MotifId) => products.filter((p) => p.motifs.includes(m));
export const bySku = (sku: string) => products.find((p) => p.sku === sku)!;
export const anyUsLive = () => products.some((p) => p.us.status === 'live' && p.us.asin);

export const amazonUrl = (p: Product, market: 'jp' | 'us'): string | null => {
  const m = p[market];
  if (m.status !== 'live' || !m.asin) return null;
  return m.url ?? `https://www.amazon.${market === 'jp' ? 'co.jp' : 'com'}/dp/${m.asin}`;
};

// ── 실제 크기 비교 ─────────────────────────────────────
// ref = 사진 안에서 잰 제품의 실제 외곽(px), cm = 그 길이의 실제 치수.
// start = 눈금자에서 제품이 시작하는 위치(cm).
export type ScaleItem = { family: Family; src: string; start: number; cm: number; ref: [number, number]; axis: 'x' | 'y'; img: [number, number] };
export const scaleItems: ScaleItem[] = [
  { family: 'compact-mirrors', src: 'products/mirror-ume', start: 0, cm: 6, ref: [6, 1028], axis: 'x', img: [1034, 1125] },
  { family: 'ballpoint-pens', src: 'products/pen-ryu-upright', start: 9, cm: 13, ref: [7, 1225], axis: 'y', img: [122, 1231] },
  { family: 'jewelry-boxes', src: 'products/ssanghap-cho-front', start: 13, cm: 14, ref: [36, 1201], axis: 'x', img: [1221, 485] },
  { family: 'business-card-holders', src: 'products/meishi-jucho-front', start: 30, cm: 9.2, ref: [6, 1198], axis: 'x', img: [1204, 768] },
  { family: 'card-cases', src: 'products/cc-ryu', start: 42, cm: 9.5, ref: [6, 1830], axis: 'x', img: [1916, 1171] },
];
export const SCALE_LENGTH_CM = 52;
