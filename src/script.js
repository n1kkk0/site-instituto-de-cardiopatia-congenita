const toggle = document.querySelector('.menu-toggle');
const nav = document.querySelector('.main-nav');
toggle?.addEventListener('click', () => {
  const open = toggle.getAttribute('aria-expanded') !== 'true';
  toggle.setAttribute('aria-expanded', String(open));
  toggle.setAttribute('aria-label', open ? 'Fechar menu' : 'Abrir menu');
  nav.classList.toggle('is-open', open);
});
nav?.querySelectorAll('a').forEach(link => link.addEventListener('click', () => {
  nav.classList.remove('is-open');
  toggle.setAttribute('aria-expanded', 'false');
  toggle.setAttribute('aria-label', 'Abrir menu');
}));
document.getElementById('year').textContent = new Date().getFullYear();

const pillarTrack = document.querySelector('#pillar-carousel');
if (pillarTrack) {
  const cards = [...pillarTrack.querySelectorAll('.pillar-card')];
  const previous = document.querySelector('.carousel-previous');
  const next = document.querySelector('.carousel-next');
  const pagination = document.querySelector('.carousel-pagination');
  const dots = cards.map((card, index) => {
    const dot = document.createElement('button');
    dot.type = 'button';
    dot.setAttribute('aria-label', `Mostrar pilar ${index + 1}: ${card.querySelector('h3').textContent}`);
    dot.addEventListener('click', () => card.scrollIntoView({ behavior: 'smooth', block: 'nearest', inline: 'start' }));
    pagination.append(dot);
    return dot;
  });
  const updateCarousel = () => {
    const max = pillarTrack.scrollWidth - pillarTrack.clientWidth;
    previous.disabled = pillarTrack.scrollLeft <= 2;
    next.disabled = pillarTrack.scrollLeft >= max - 2;
    let active = 0;
    cards.forEach((card, index) => { if (card.offsetLeft - pillarTrack.offsetLeft <= pillarTrack.scrollLeft + 8) active = index; });
    dots.forEach((dot, index) => dot.setAttribute('aria-current', String(index === active)));
  };
  const move = direction => pillarTrack.scrollBy({ left: direction * (cards[0].getBoundingClientRect().width + 14), behavior: 'smooth' });
  previous.addEventListener('click', () => move(-1));
  next.addEventListener('click', () => move(1));
  pillarTrack.addEventListener('scroll', updateCarousel, { passive: true });
  window.addEventListener('resize', updateCarousel);
  updateCarousel();
}
