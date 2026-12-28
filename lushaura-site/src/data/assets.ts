import type { ImageMetadata } from 'astro';
const files = import.meta.glob<{ default: ImageMetadata }>('../assets/{products,scenes,motifs}/*.webp', { eager: true });
/** 'products/mirror-ume' 처럼 폴더/이름으로 사진을 찾는다 */
export function asset(name: string): ImageMetadata {
  const f = files[`../assets/${name}.webp`];
  if (!f) throw new Error(`사진을 찾을 수 없습니다: src/assets/${name}.webp`);
  return f.default;
}
