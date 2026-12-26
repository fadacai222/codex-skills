/*
 * 展示型网页动效配方。按页面选几个，整段复制后改选择器、文案关系和节奏，不要全部套用。
 * 用打包工具：保留 import，每个页面或组件挂载后调用 initMotion(root)，卸载时执行返回的清理函数。
 * 纯静态页：删掉 import 与 export，按顺序用 <script> 引入 gsap、ScrollTrigger、SplitText、Flip 的 min.js。
 * 共同约定：HTML 默认就是完整终态。脚本没加载、减少动态、打印时都能直接阅读。
 */
import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { SplitText } from 'gsap/SplitText';
import { Flip } from 'gsap/Flip';

gsap.registerPlugin(ScrollTrigger, SplitText, Flip);

const MOVE = '(prefers-reduced-motion: no-preference)';

/* SplitText 靠空格找断行点，中文整段没有空格，直接拆行会得到一整块。
 * 先按词插入零宽标记再拆：词不被切断，句读跟前词走，开引号和开括号跟后词走。 */
const MARK = '\u200c';
const CHINESE = {
  wordDelimiter: { delimiter: /\u200c/, replaceWith: '' },
  prepareText(text) {
    const parts = window.Intl && Intl.Segmenter
      ? Array.from(new Intl.Segmenter('zh', { granularity: 'word' }).segment(text), (part) => part.segment)
      : text.match(/[\u3400-\u9fff]|\s|[^\u3400-\u9fff\s]+/g) || [text];
    return parts.reduce((line, part, i) => {
      const glue = i === 0 || /^[，。、；：？！…—·”’）》」』】〉,.;:?!%)\]}]/.test(part) || /[“‘（《「『【〈([{]$/.test(line);
      return line + (glue ? '' : MARK) + part;
    }, '');
  },
};

/* 首屏：主图先动，标题按行升起，说明和按钮收尾。
 * <section data-hero><div data-hero-media><img></div><h1 data-hero-title>…</h1><p data-hero-item>…</p></section> */
function hero(root) {
  const el = root.querySelector('[data-hero]');
  if (!el) return;
  const q = gsap.utils.selector(el);
  const image = q('[data-hero-media] img, [data-hero-media] video');
  const items = q('[data-hero-item]');
  if (image.length) gsap.from(image, { scale: 1.12, duration: 1.6, ease: 'expo.out' });
  if (items.length) gsap.from(items, { y: 24, opacity: 0, duration: 0.7, stagger: 0.09, delay: 0.55, ease: 'power3.out' });
  // autoSplit 会等字体，并在宽度变化时重拆。动画必须写在 onSplit 里并返回。
  q('[data-hero-title]').forEach((title) => SplitText.create(title, {
    type: 'lines', mask: 'lines', autoSplit: true, ...(/[\u3400-\u9fff]/.test(title.textContent) ? CHINESE : {}),
    onSplit: (self) => gsap.from(self.lines, { yPercent: 105, duration: 1, stagger: 0.12, delay: 0.15, ease: 'expo.out' }),
  }));
}

/* 段落入场：同时进入视口的一组一起错开。用 opacity，不用 autoAlpha，链接才能一直被键盘和读屏找到。
 * <article data-reveal>…</article> */
function reveal(root) {
  const items = gsap.utils.toArray(root.querySelectorAll('[data-reveal]'));
  if (!items.length) return;
  gsap.set(items, { opacity: 0, y: 36 });
  ScrollTrigger.batch(items, {
    start: 'clamp(top 86%)', once: true, interval: 0.1,
    onEnter: (group) => gsap.to(group, { opacity: 1, y: 0, duration: 0.8, stagger: 0.09, ease: 'power3.out', overwrite: true, clearProps: 'transform,opacity' }),
  });
}

/* 场景展开：小画幅扩成完整画面，文字随后落位。到位即自行播完，停下滚轮也能看完。
 * <section data-scene><div data-scene-media><img></div><div data-scene-copy>…</div></section> */
function scene(root) {
  root.querySelectorAll('[data-scene]').forEach((el) => {
    const media = el.querySelector('[data-scene-media]');
    const copy = el.querySelector('[data-scene-copy]');
    if (!media) return;
    const tl = gsap.timeline({ scrollTrigger: { trigger: media, start: 'clamp(top 68%)', once: true }, defaults: { ease: 'expo.out' } });
    tl.from(media, { clipPath: 'inset(12% 16% 12% 16%)', duration: 1.15, ease: 'power3.inOut', clearProps: 'clipPath' });
    const inner = media.querySelector('img, video');
    if (inner) tl.from(inner, { scale: 1.18, duration: 1.5 }, 0);
    if (copy) tl.from(copy.children, { y: 28, opacity: 0, duration: 0.7, stagger: 0.1 }, 0.55);
  });
}

/* 景深：图片在固定画框内缓慢位移。图片要比画框高约 16%，画框 overflow: hidden。
 * <div data-depth><img></div> */
function depth(root) {
  root.querySelectorAll('[data-depth] > img').forEach((img) => {
    gsap.fromTo(img, { yPercent: -6 }, { yPercent: 6, ease: 'none', scrollTrigger: { trigger: img.parentElement, start: 'top bottom', end: 'bottom top', scrub: true } });
  });
}

/* 数字：HTML 写真实终值，如 12,800 或 98.6%，播完还原成原文。
 * <strong data-count>12,800</strong>，样式加 font-variant-numeric: tabular-nums */
function count(root) {
  const originals = new Map();
  root.querySelectorAll('[data-count]').forEach((el) => {
    const text = el.textContent;
    const found = text.match(/\d[\d,]*(?:\.\d+)?/);
    if (!found) return;
    const end = Number(found[0].replace(/,/g, ''));
    const digits = (found[0].split('.')[1] || '').length;
    const format = new Intl.NumberFormat('en-US', { minimumFractionDigits: digits, maximumFractionDigits: digits, useGrouping: found[0].includes(',') });
    const state = { n: 0 };
    gsap.to(state, {
      n: end, duration: 1.4, ease: 'power3.out',
      scrollTrigger: { trigger: el, start: 'clamp(top 85%)', once: true },
      onUpdate: () => { el.textContent = text.replace(found[0], format.format(state.n)); },
      onComplete: () => { el.textContent = text; },
    });
    originals.set(el, text);
  });
  return () => originals.forEach((text, el) => { el.textContent = text; }); // 卸载时不停在半截数字
}

/* 图随文换：画面用 CSS sticky 停住，右侧文字照常滚动，不增加空白行程。减少动态时直接切换。
 * <section data-story><div class="sticky"><img data-frame>×N</div><div><article data-step>×N</div></section>
 * 仅在脚本就绪后加 .is-live，由它把多张 data-frame 叠在一起；窄屏保持图文上下排列。 */
function story(root, animate) {
  const live = [];
  root.querySelectorAll('[data-story]').forEach((el) => {
    const frames = gsap.utils.toArray(el.querySelectorAll('[data-frame]'));
    const steps = gsap.utils.toArray(el.querySelectorAll('[data-step]'));
    if (frames.length < 2 || frames.length !== steps.length) return;
    el.classList.add('is-live');
    live.push([el, steps]);
    let current = -1;
    const show = (index) => {
      if (index === current) return;
      const first = current < 0;
      current = index;
      steps.forEach((step, i) => step.classList.toggle('is-current', i === index));
      gsap.to(frames, { autoAlpha: (i) => (i === index ? 1 : 0), scale: (i) => (i === index ? 1 : 1.04), duration: animate && !first ? 0.6 : 0, ease: 'power2.out', overwrite: true });
    };
    show(0);
    steps.forEach((step, i) => ScrollTrigger.create({ trigger: step, start: 'top 60%', end: 'bottom 60%', onToggle: (self) => self.isActive && show(i) }));
  });
  return () => live.forEach(([el, steps]) => { el.classList.remove('is-live'); steps.forEach((step) => step.classList.remove('is-current')); });
}

/* 顶栏：向下收起，明确回滚才恢复。累计位移过滤触控板抖动；焦点在导航内时保持可见。
 * <header data-header>，position: fixed 或 sticky */
function header(root) {
  const el = root.querySelector('[data-header]');
  if (!el) return undefined;
  const slide = gsap.quickTo(el, 'yPercent', { duration: 0.35, ease: 'power3.out' });
  let last = window.scrollY;
  let travel = 0;
  const move = (y) => {
    const delta = y - last;
    last = y;
    travel = Math.sign(delta) === Math.sign(travel) ? travel + delta : delta;
    if (y < 80 || el.contains(document.activeElement)) { slide(0); travel = 0; }
    else if (travel > 60) slide(-100);
    else if (travel < -40) slide(0);
  };
  const focus = () => slide(0);
  ScrollTrigger.create({ start: 0, end: 'max', onUpdate: (self) => move(self.scroll()) });
  el.addEventListener('focusin', focus);
  return () => el.removeEventListener('focusin', focus);
}

/* 筛选重排：change 里改 DOM 或显隐，卡片从旧位置滑到新位置。由点击调用，可被下一次点击打断。
 * filter(list.querySelectorAll('.card'), () => cards.forEach(c => c.hidden = …)) */
export function filter(cards, change) {
  if (!window.matchMedia(MOVE).matches) { change(); ScrollTrigger.refresh(); return; }
  Flip.killFlipsOf(cards, true);
  const state = Flip.getState(cards);
  change();
  Flip.from(state, {
    duration: 0.5, ease: 'power3.inOut', absolute: true, stagger: 0.02,
    onEnter: (els) => gsap.fromTo(els, { opacity: 0, scale: 0.94 }, { opacity: 1, scale: 1, duration: 0.35, clearProps: 'opacity,transform' }),
    onComplete: () => ScrollTrigger.refresh(),
  });
}

export function initMotion(root = document) {
  const mm = gsap.matchMedia();
  const print = () => {
    ScrollTrigger.getAll().forEach((t) => t.animation && !t.vars.scrub && t.animation.progress(1));
    gsap.set(root.querySelectorAll('[data-reveal]'), { clearProps: 'opacity,transform' });
  };
  // 自上而下的页面顺序；只留本页用到的配方
  mm.add(MOVE, () => {
    const undo = [hero, header, scene, count, depth, reveal].map((recipe) => recipe(root));
    return () => undo.forEach((fn) => fn && fn());
  });
  mm.add({ wide: '(min-width: 900px)', move: MOVE }, (context) => {
    return context.conditions.wide ? story(root, context.conditions.move) : undefined;
  });
  const loaded = () => ScrollTrigger.refresh();
  if (document.readyState !== 'complete') window.addEventListener('load', loaded, { once: true });
  document.documentElement.classList.add('motion-ready');
  window.addEventListener('beforeprint', print);
  return () => {
    window.removeEventListener('load', loaded);
    window.removeEventListener('beforeprint', print);
    mm.revert();
    document.documentElement.classList.remove('motion-ready');
  };
}
