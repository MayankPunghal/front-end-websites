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
const clock = (m: number) => { const h = Math.floor(m / 60), mm = m % 60, h12 = h % 12 || 12; return `${h12}${mm ? `:${String(mm).padStart(2, '0')}` : ''} ${h < 12 ? 'AM' : 'PM'}`; };
const nowIST = () => {
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-GB', { timeZone: 'Asia/Kolkata', weekday: 'short', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).formatToParts(new Date()).map(x => [x.type, x.value]));
  return { day: p.weekday as string, m: +p.hour * 60 + +p.minute };
};

function status() {
  const { day, m } = nowIST(), today = day === 'Sun' ? [] : WEEK;
  const open = today.find(s => m >= s.a && m < s.b);
  const el = document.querySelector<HTMLElement>('[data-status]');
  if (el) {
    let text: string;
    if (open) text = `Open now · ${open.name} until ${clock(open.b)}`;
    else {
      const next = today.find(s => s.a > m);
      text = next ? `Closed now · opens ${clock(next.a)}` : `Closed now · opens ${day === 'Sat' ? 'Monday' : 'tomorrow'} 5 AM`;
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

// ---- hero photos: crossfade every 6 s with a progress bar; under reduced motion they only change on click ----
{
  const slides = [...document.querySelectorAll<HTMLElement>('[data-slide]')], btns = [...document.querySelectorAll<HTMLButtonElement>('[data-go]')];
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let cur = 0, run: gsap.core.Tween | undefined;
  const bar = () => {
    if (still) return;
    run?.kill(); gsap.set('[data-bar]', { scaleX: 0 });
    run = gsap.fromTo(btns[cur].querySelector('[data-bar]'), { scaleX: 0 }, { scaleX: 1, duration: 6, ease: 'none', onComplete: () => go((cur + 1) % slides.length) });
  };
  const go = (n: number) => {
    if (n !== cur) {
      const a = slides[cur], b = slides[n];
      b.classList.add('is-on');
      if (still) a.classList.remove('is-on');
      else {
        gsap.set(b, { zIndex: 1 }); gsap.set(a, { zIndex: 0 });
        gsap.fromTo(b, { opacity: 0 }, { opacity: 1, duration: 1.4, ease: 'power2.inOut', onComplete: () => { a.classList.remove('is-on'); gsap.set(a, { opacity: 0 }); } });
        gsap.fromTo(b.querySelector('img'), { scale: 1.14 }, { scale: 1, duration: 7.4, ease: 'power1.out' });
      }
      btns.forEach((x, i) => x.setAttribute('aria-pressed', String(i === n)));
      cur = n;
    }
    bar();
  };
  btns.forEach((x, i) => x.addEventListener('click', () => go(i)));
  if (slides.length > 1) setTimeout(bar, still ? 0 : 1600);
}

// ---- instagram row: scroll, swipe or drag it sideways; with motion allowed it also drifts on its own and loops ----
{
  const row = document.querySelector<HTMLElement>('[data-igrow]');
  if (row) {
    const drift = !matchMedia('(prefers-reduced-motion: reduce)').matches;
    let held = false, idle = 0, x = 0, drag: { x: number; s: number } | null = null, moved = false;
    if (drift) {
      // one copy's width: where the duplicate starts, minus the lead-in padding of the first card
      const first = row.querySelector<HTMLElement>('li')!, dup = row.querySelector<HTMLElement>('.ig__dup')!;
      const half = () => dup.offsetLeft - parseFloat(getComputedStyle(first).paddingLeft);
      const tick = (t: number) => {
        if (!held && !drag && t > idle) { x = (x || row.scrollLeft) + .5; if (x >= dup.offsetLeft) x -= half(); row.scrollLeft = x; }
        else x = row.scrollLeft;
        requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
      const rest = () => { idle = performance.now() + 2500; };
      row.addEventListener('pointerenter', () => (held = true));
      row.addEventListener('pointerleave', () => { held = false; rest(); });
      row.addEventListener('focusin', () => (held = true));
      row.addEventListener('focusout', () => (held = false));
      row.addEventListener('wheel', rest, { passive: true });
      row.addEventListener('touchstart', rest, { passive: true });
      row.addEventListener('scroll', () => { if (row.scrollLeft >= dup.offsetLeft) row.scrollLeft -= half(); }, { passive: true });
    }
    // drag with a mouse; a drag never opens the post
    row.addEventListener('pointerdown', e => { if (e.pointerType !== 'mouse') return; drag = { x: e.clientX, s: row.scrollLeft }; moved = false; });
    addEventListener('pointermove', e => { if (!drag) return; const d = e.clientX - drag.x; if (Math.abs(d) > 4) { moved = true; row.classList.add('is-drag'); } row.scrollLeft = drag.s - d; });
    addEventListener('pointerup', () => { drag = null; row.classList.remove('is-drag'); });
    row.addEventListener('click', e => { if (moved) { e.preventDefault(); moved = false; } }, true);
    row.addEventListener('dragstart', e => e.preventDefault());
  }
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
    .from('.slide.is-on img', { scale: 1.25, duration: 2.4, ease: 'expo.out' }, 0)
    .from('[data-status], [data-hero-fade]', { y: 18, opacity: 0, duration: .9, stagger: .08 }, .45);

  // hero photos drift apart as the page scrolls
  const mm = gsap.matchMedia();
  mm.add('(min-width: 48.01rem)', () => {
    gsap.to('[data-slides]', { yPercent: 18, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
    gsap.to('.hero h1', { yPercent: 30, opacity: .2, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });

  });
  mm.add('(max-width: 48rem)', () => {
    gsap.to('[data-slides]', { yPercent: 12, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
  });

  // the medal band drifts behind its text (the same device as the hero photos)
  gsap.fromTo('[data-band]', { yPercent: -8, scale: 1.15 }, { yPercent: 8, scale: 1.15, ease: 'none', scrollTrigger: { trigger: '.pride', start: 'top bottom', end: 'bottom top', scrub: true } });
  gsap.utils.toArray<HTMLElement>('[data-parallax]').forEach(el => gsap.fromTo(el, { scale: 1.12, yPercent: -4 }, { scale: 1.12, yPercent: 4, ease: 'none', scrollTrigger: { trigger: el.parentElement, start: 'top bottom', end: 'bottom top', scrub: true } }));

  // ---- page-wide movement ----
  // nav tucks away while reading down, returns on the way up
  const nav = document.querySelector<HTMLElement>("[data-nav]");
  if (nav) ScrollTrigger.create({ start: 120, end: "max", onUpdate: s => nav.classList.toggle("is-tucked", s.direction === 1 && s.scroll() > 400) });

  // headings rise out of a mask, then their lines follow
  gsap.utils.toArray<HTMLElement>("main h2").forEach(h => gsap.from(h, { yPercent: 60, opacity: 0, clipPath: "inset(0 0 100% 0)", duration: 1.1, ease: "expo.out", scrollTrigger: { trigger: h, start: "top 88%" } }));
  ScrollTrigger.batch(".sec__head p, .prog, .plan, .pt, .fees__note, .faq details, .visit__grid > div, .visit__cta, .coach__text > *, .pride__text p, .medal, .pride__news, .ladies__lede, .ladies .btn", {
    start: "top 90%", once: true,
    onEnter: els => gsap.from(els, { y: 36, opacity: 0, duration: .9, ease: "expo.out", stagger: .07, overwrite: true }),
  });

  // the gold field wipes up, then its times slide in
  gsap.from(".ladies", { clipPath: "inset(18% 0 0 0)", ease: "none", scrollTrigger: { trigger: ".ladies", start: "top bottom", end: "top 35%", scrub: true } });
  gsap.from(".slot", { x: 60, opacity: 0, duration: 1, ease: "expo.out", stagger: .12, scrollTrigger: { trigger: ".slots", start: "top 85%" } });

  // the day fills in from 5 AM, then the now marker drops in
  const day = gsap.timeline({ scrollTrigger: { trigger: "[data-day]", start: "top 80%" } });
  day.from(".blk", { scaleX: 0, transformOrigin: "0 50%", duration: .9, ease: "power3.out", stagger: .12 })
    .from("[data-now]", { y: -24, opacity: 0, duration: .6, ease: "back.out(2)" }, "-=.3")
    .from(".sched > div", { y: 20, opacity: 0, duration: .6, ease: "expo.out", stagger: .05 }, "-=.6");

  // the ticker runs on its own and speeds up with the scroll
  const track = document.querySelector<HTMLElement>("[data-ticker]");
  if (track) {
    const loop = gsap.to(track, { xPercent: -50, duration: 28, ease: "none", repeat: -1 });
    ScrollTrigger.create({ trigger: ".ticker", start: "top bottom", end: "bottom top", onUpdate: s => {
      const v = gsap.utils.clamp(-6, 6, s.getVelocity() / 300);
      gsap.to(loop, { timeScale: (s.direction || 1) * (1 + Math.abs(v)), duration: .2, overwrite: true });
      gsap.to(loop, { timeScale: s.direction || 1, duration: 1.2, delay: .2, overwrite: false });
    } });
  }

  // the closing line grows as it arrives
  gsap.fromTo("#visit-h", { scale: .86, transformOrigin: "0 100%" }, { scale: 1, ease: "none", scrollTrigger: { trigger: ".visit", start: "top bottom", end: "top 30%", scrub: true } });

  // buttons lean toward the pointer on desktops
  if (matchMedia("(hover: hover) and (pointer: fine)").matches) document.querySelectorAll<HTMLElement>(".btn").forEach(b => {
    const x = gsap.quickTo(b, "x", { duration: .4, ease: "power3" }), y = gsap.quickTo(b, "y", { duration: .4, ease: "power3" });
    b.addEventListener("pointermove", e => { const r = b.getBoundingClientRect(); x((e.clientX - r.left - r.width / 2) * .18); y((e.clientY - r.top - r.height / 2) * .3); });
    b.addEventListener("pointerleave", () => { x(0); y(0); });
  });


}
