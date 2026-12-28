// 모든 페이지에서 쓰는 작은 동작: 메뉴, 언어 안내, 문양 선택, 지나가는 빛, 영상 재생
const $ = <T extends HTMLElement>(s: string, r: ParentNode = document) => r.querySelector<T>(s);
const $$ = <T extends HTMLElement>(s: string, r: ParentNode = document) => [...r.querySelectorAll<T>(s)];

// 상단 Shop 펼침
const shop = $<HTMLDetailsElement>('[data-shop]');
if (shop) {
  document.addEventListener('click', (e) => { if (!shop.contains(e.target as Node)) shop.open = false; });
  shop.addEventListener('keydown', (e) => { if (e.key === 'Escape') { shop.open = false; $('summary', shop)?.focus(); } });
  shop.addEventListener('focusout', (e) => { if (e.relatedTarget && !shop.contains(e.relatedTarget as Node)) shop.open = false; });
}

// 모바일 전체 화면 메뉴
const menu = $<HTMLDialogElement>('[data-menu]');
if (menu) {
  $('[data-menu-open]')?.addEventListener('click', (e) => { e.preventDefault(); menu.showModal(); });
  $('[data-menu-close]', menu)?.addEventListener('click', () => menu.close());
  menu.addEventListener('click', (e) => { if ((e.target as Element).closest('a')) menu.close(); });
  matchMedia('(min-width: 821px)').addEventListener('change', (m) => { if (m.matches) menu.close(); });
}

// 일본어 브라우저로 영어 페이지에 왔을 때만 보이는 한 줄 안내
const hint = $('[data-ja-hint]');
if (hint) {
  let closed = false;
  try { closed = sessionStorage.getItem('ja-hint') === 'closed'; } catch {}
  if (!closed && /^ja\b/i.test(navigator.language)) hint.hidden = false;
  $('button', hint)?.addEventListener('click', () => { hint.hidden = true; try { sessionStorage.setItem('ja-hint', 'closed'); } catch {} });
}

// 언어를 바꿔도 고른 문양이 유지되도록 # 를 붙여 준다
$$<HTMLAnchorElement>('[data-keep-hash]').forEach((a) => a.addEventListener('click', () => { a.hash = location.hash; }));

// 제품군 페이지의 문양 선택
const picker = $('[data-picker]');
if (picker) {
  const tabs = $$<HTMLAnchorElement>('a', picker);
  const slugs = tabs.map((a) => a.hash.slice(1));
  const live = $('[data-live]');
  const show = (slug: string, announce = false) => {
    if (!slugs.includes(slug)) slug = slugs[0];
    $$('[data-piece]').forEach((el) => el.classList.toggle('on', el.dataset.piece === slug));
    tabs.forEach((a) => { if (a.hash === `#${slug}`) { a.setAttribute('aria-current', 'true'); if (announce && live) live.textContent = a.dataset.name ?? ''; } else a.removeAttribute('aria-current'); });
  };
  const fromUrl = () => show(location.hash.slice(1), true);
  picker.addEventListener('click', (e) => {
    const a = (e.target as Element).closest<HTMLAnchorElement>('a');
    if (!a || e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault();
    if (location.hash !== a.hash) history.pushState(null, '', a.hash);
    show(a.hash.slice(1), true);
  });
  addEventListener('popstate', fromUrl);
  addEventListener('hashchange', fromUrl);
  show(location.hash.slice(1));
  if (slugs.includes(location.hash.slice(1))) requestAnimationFrame(() => scrollTo({ top: 0, behavior: 'instant' }));
}

// 영상: 누를 때만 내려받는다
$$<HTMLButtonElement>('[data-video]').forEach((b) => b.addEventListener('click', () => {
  const v = document.createElement('video');
  v.src = b.dataset.video!; v.controls = true; v.playsInline = true; v.muted = true; v.width = 1280; v.height = 720;
  v.setAttribute('aria-label', b.dataset.label ?? '');
  b.replaceWith(v); v.focus(); void v.play();
}));

// 지나가는 빛. --light 값(가로 위치)만 바꾼다.
const lit = $$('[data-light]');
if (lit.length && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const fine = matchMedia('(hover: hover) and (pointer: fine)').matches;
  const state = new Map(lit.map((el) => [el, { now: 0, to: 0 }]));
  const seen = new Set<HTMLElement>();
  let raf = 0;
  const tick = () => {
    raf = 0; let moving = false;
    for (const el of seen) {
      const s = state.get(el)!; s.now += (s.to - s.now) * 0.09;
      if (Math.abs(s.to - s.now) > 0.05) moving = true;
      el.style.setProperty('--light', `${s.now.toFixed(2)}%`);
    }
    if (moving) raf = requestAnimationFrame(tick);
  };
  const go = () => { raf ||= requestAnimationFrame(tick); };
  const RANGE = 23; // 가운데에서 좌우로 움직이는 폭(%)
  const byScroll = () => { for (const el of seen) { const r = el.getBoundingClientRect(); state.get(el)!.to = ((r.top + r.height / 2) / innerHeight - 0.5) * -2 * RANGE; } go(); };
  const io = new IntersectionObserver((es) => { es.forEach((e) => (e.isIntersecting ? seen.add(e.target as HTMLElement) : seen.delete(e.target as HTMLElement))); if (!fine) byScroll(); }, { rootMargin: '10%' });
  lit.forEach((el) => io.observe(el));
  if (fine) addEventListener('pointermove', (e) => { for (const el of seen) { const r = el.getBoundingClientRect(); const x = (e.clientX - r.left) / r.width; state.get(el)!.to = Math.max(-1, Math.min(1, x * 2 - 1)) * RANGE; } go(); }, { passive: true });
  else addEventListener('scroll', byScroll, { passive: true });
}
