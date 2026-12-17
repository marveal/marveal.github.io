// Mobile menu
const menuBtn = document.querySelector('.menu-btn');
const menu = document.getElementById('menu');

menuBtn.addEventListener('click', () => {
  const open = menu.classList.toggle('open');
  menuBtn.setAttribute('aria-expanded', open);
});
menu.addEventListener('click', (e) => {
  if (e.target.tagName === 'A') {
    menu.classList.remove('open');
    menuBtn.setAttribute('aria-expanded', false);
  }
});

// Top bar: transparent over the hero photo, solid once the photo has scrolled away.
// Pages without a hero photo (research pages) keep it solid.
const topbar = document.getElementById('topbar');
const hero = document.querySelector('.hero');
if (hero) {
  new IntersectionObserver(([entry]) => {
    topbar.classList.toggle('solid', !entry.isIntersecting);
  }, { rootMargin: '-64px 0px 0px 0px' }).observe(hero);
} else {
  topbar.classList.add('solid');
}

// Underline the menu item of the section in view
const links = [...menu.querySelectorAll('a')];
const observer = new IntersectionObserver((entries) => {
  entries.forEach((entry) => {
    if (entry.isIntersecting) {
      links.forEach((a) => a.classList.toggle('active', a.getAttribute('href') === '#' + entry.target.id));
    }
  });
}, { rootMargin: '-45% 0px -50% 0px' });
document.querySelectorAll('main section[id]').forEach((s) => observer.observe(s));

// Publication filter (all / first-authored)
const chips = document.querySelectorAll('.pub-tools .chip');
const count = document.querySelector('.pub-tools .count');

function applyFilter(filter) {
  let shown = 0;
  document.querySelectorAll('#pub-list .pub-year').forEach((group) => {
    let any = false;
    group.querySelectorAll('.pub').forEach((pub) => {
      const show = filter === 'all' || pub.hasAttribute('data-first');
      pub.hidden = !show;
      if (show) { any = true; shown++; }
    });
    group.hidden = !any;
  });
  if (count) count.textContent = '(' + shown + ')';
}

chips.forEach((chip) => chip.addEventListener('click', () => {
  chips.forEach((c) => c.setAttribute('aria-pressed', c === chip));
  applyFilter(chip.dataset.filter);
}));
if (chips.length) applyFilter('all');

document.getElementById('year').textContent = new Date().getFullYear();
