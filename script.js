const nav = document.querySelector('.nav');
const navToggle = document.querySelector('.nav__toggle');
const navLinks = document.querySelectorAll('.nav__link, .nav .btn');
const form = document.querySelector('#contact-form');
const formStatus = document.querySelector('.form-status');
const subtitle = document.querySelector('[data-typing-text]');

// Mobile menu toggle with aria-expanded updates for assistive technology.
navToggle?.addEventListener('click', () => {
  const isOpen = nav.classList.toggle('nav--open');
  navToggle.setAttribute('aria-expanded', String(isOpen));
  navToggle.setAttribute('aria-label', isOpen ? 'Close navigation menu' : 'Open navigation menu');
});

// Close the mobile menu after a link is selected.
navLinks.forEach((link) => {
  link.addEventListener('click', () => {
    nav.classList.remove('nav--open');
    navToggle?.setAttribute('aria-expanded', 'false');
    navToggle?.setAttribute('aria-label', 'Open navigation menu');
  });
});

// Lightweight typing effect for the hero subtitle.
if (subtitle) {
  const text = subtitle.dataset.typingText || subtitle.textContent.trim();
  let index = 0;
  subtitle.textContent = '';

  const type = () => {
    subtitle.textContent = text.slice(0, index);
    index += 1;

    if (index <= text.length) {
      window.setTimeout(type, 55);
    }
  };

  window.setTimeout(type, 450);
}

// Simple client-side form validation with helpful status messages.
form?.addEventListener('submit', (event) => {
  event.preventDefault();
  const formData = new FormData(form);
  const name = String(formData.get('name') || '').trim();
  const email = String(formData.get('email') || '').trim();
  const message = String(formData.get('message') || '').trim();
  const emailIsValid = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);

  if (!name || !email || !message) {
    formStatus.textContent = 'Please complete every required field.';
    return;
  }

  if (!emailIsValid) {
    formStatus.textContent = 'Please enter a valid email address.';
    return;
  }

  formStatus.textContent = 'Thanks! Your message is ready to send.';
  form.reset();
});
