// Power Zone: live open/closed status, the day timeline's "now" marker, and the page's motion (GSAP + Lenis).
import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import Lenis from 'lenis';

// ---- schedule, in minutes after midnight, Satnali time ----
type Slot = { a: number; b: number; name: string };
const WEEK: Slot[] = [
  { a: 300, b: 600, name: 'General shift' },
  { a: 600, b: 690, name: 'Ladies batch' },
  { a: 960, b: 1020, name: 'Ladies batch' },
  { a: 1020, b: 1320, name: 'General shift' },
];
const SUNDAY: Slot[] = [{ a: 360, b: 600, name: 'Sunday conditioning' }];
const clock = (m: number) => { const h = Math.floor(m / 60), mm = m % 60, h12 = h % 12 || 12; return `${h12}${mm ? `:${String(mm).padStart(2, '0')}` : ''} ${h < 12 ? 'AM' : 'PM'}`; };
const nowIST = () => {
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-GB', { timeZone: 'Asia/Kolkata', weekday: 'short', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).formatToParts(new Date()).map(x => [x.type, x.value]));
  return { day: p.weekday as string, m: +p.hour * 60 + +p.minute };
};

function status() {
  const { day, m } = nowIST(), today = day === 'Sun' ? SUNDAY : WEEK;
  const open = today.find(s => m >= s.a && m < s.b);
  const el = document.querySelector<HTMLElement>('[data-status]');
  if (el) {
    let text: string;
    if (open) text = `Open now · ${open.name} until ${clock(open.b)}`;
    else {
      const next = today.find(s => s.a > m) ?? (day === 'Sat' ? SUNDAY[0] : WEEK[0]);
      text = `Closed now · opens ${clock(next.a)}${today.includes(next) ? '' : ' tomorrow'}`;
    }
    el.toggleAttribute('data-open', !!open);
    el.querySelector('span')!.textContent = text;
  }
  // the timeline shows Monday to Saturday from 5 AM to 10 PM
  const now = document.querySelector<HTMLElement>('[data-now]');
  if (now) {
    const on = day !== 'Sun' && m >= 300 && m <= 1320;
    now.classList.toggle('is-on', on);
    if (on) now.style.left = `${((m - 300) / 1020) * 100}%`;
  }
}
status();
setInterval(status, 60_000);

// ---- nav turns solid once the hero is behind it ----
const nav = document.querySelector('[data-nav]')!;
const solid = () => nav.classList.toggle('is-solid', scrollY > 40);
addEventListener('scroll', solid, { passive: true }); solid();

// ---- program rows: a photo follows the pointer (fine pointers only) ----
const peek = document.querySelector<HTMLElement>('[data-peek]'), list = document.querySelector<HTMLElement>('[data-progs]');
if (peek && list && matchMedia('(hover: hover) and (min-width: 48.01rem)').matches) {
  const pic = peek.querySelector('img')!;
  const x = gsap.quickTo(peek, 'x', { duration: .5, ease: 'power3' }), y = gsap.quickTo(peek, 'y', { duration: .5, ease: 'power3' });
  list.addEventListener('pointermove', e => { x(e.clientX + 24); y(e.clientY - peek.offsetHeight / 2); });
  list.querySelectorAll<HTMLElement>('.prog').forEach(li => li.addEventListener('pointerenter', () => { pic.src = li.dataset.pic!; }));
  list.addEventListener('pointerenter', () => gsap.to(peek, { opacity: 1, scale: 1, duration: .35, ease: 'power3.out' }));
  list.addEventListener('pointerleave', () => gsap.to(peek, { opacity: 0, scale: .92, duration: .25 }));
  gsap.set(peek, { scale: .92 });
}

// ---- motion (skipped entirely for reduced motion; everything is visible without it) ----
if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
  gsap.registerPlugin(ScrollTrigger);
  const lenis = new Lenis({ lerp: .12 });
  lenis.on('scroll', ScrollTrigger.update);
  gsap.ticker.add(t => lenis.raf(t * 1000)); gsap.ticker.lagSmoothing(0);
  document.querySelectorAll<HTMLAnchorElement>('a[href^="#"]').forEach(a => a.addEventListener('click', e => {
    const t = document.querySelector(a.getAttribute('href')!); if (!t) return;
    e.preventDefault(); lenis.scrollTo(t as HTMLElement, { offset: a.getAttribute('href') === '#top' ? 0 : -72 });
  }));

  // the one authored moment: the hero assembles
  const intro = gsap.timeline({ defaults: { ease: 'expo.out' } });
  intro.from('.hero h1 .ln > span', { yPercent: 105, duration: 1.2, stagger: .12 })
    .from('[data-hp]', { yPercent: 18, opacity: 0, clipPath: 'inset(100% 0 0 0)', duration: 1.4, stagger: .12 }, 0.1)
    .from('[data-status], [data-hero-fade]', { y: 18, opacity: 0, duration: .9, stagger: .08 }, .45);

  // hero photos drift apart as the page scrolls
  const mm = gsap.matchMedia();
  mm.add('(min-width: 48.01rem)', () => {
    [['.hp--a', -14], ['.hp--b', -32], ['.hp--c', 10]].forEach(([s, y]) => gsap.to(s as string, { yPercent: y as number, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } }));
    gsap.to('.hero h1', { yPercent: 30, opacity: .2, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });

  });
  mm.add('(max-width: 48rem)', () => {
    gsap.to('.hp--a img', { scale: 1.12, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
  });

  // the medal band drifts behind its text (the same device as the hero photos)
  gsap.fromTo('[data-band]', { yPercent: -8, scale: 1.15 }, { yPercent: 8, scale: 1.15, ease: 'none', scrollTrigger: { trigger: '.pride', start: 'top bottom', end: 'bottom top', scrub: true } });
  gsap.utils.toArray<HTMLElement>('[data-parallax]').forEach(el => gsap.fromTo(el, { scale: 1.12, yPercent: -4 }, { scale: 1.12, yPercent: 4, ease: 'none', scrollTrigger: { trigger: el.parentElement, start: 'top bottom', end: 'bottom top', scrub: true } }));

}
