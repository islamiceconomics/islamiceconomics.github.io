/**
 * Islamic Economics Website - Main JavaScript
 * Provides core functionality for navigation, animations, forms, and interactive features
 */

// ============================================================================
// FORMSPREE CONFIGURATION
// ============================================================================
// To enable contact form and newsletter:
// 1. Go to https://formspree.io and create a free account
// 2. Create a new form → copy the form ID (e.g. 'xrgvblqk')
// 3. Replace 'YOUR_FORMSPREE_ID' below with your form ID
// Messages will be forwarded to the email you used to sign up.
// ============================================================================
const FORMSPREE_ENDPOINT = 'https://formspree.io/f/mnjbonlp';

const getLocaleStrings = () => {
  const lang = (document.documentElement.lang || 'en').toLowerCase();
  const locale = lang.startsWith('ur') ? 'ur' : lang.startsWith('ar') ? 'ar' : lang.startsWith('tr') ? 'tr' : 'en';

  const strings = {
    en: {
      invalidEmail: 'Please enter a valid email address',
      genericError: 'Something went wrong. Please try again.',
      sending: 'Sending...',
      contactSuccess: 'Thank you! Your message has been sent successfully.',
    },
    ur: {
      invalidEmail: 'براہ کرم درست ای میل درج کریں',
      genericError: 'کچھ غلط ہو گیا۔ براہ کرم دوبارہ کوشش کریں۔',
      sending: 'بھیجا جا رہا ہے...',
      contactSuccess: 'شکریہ! آپ کا پیغام کامیابی سے بھیج دیا گیا ہے۔',
    },
    ar: {
      invalidEmail: 'يرجى إدخال بريد إلكتروني صحيح',
      genericError: 'حدث خطأ ما. يرجى المحاولة مرة أخرى.',
      sending: 'جارٍ الإرسال...',
      contactSuccess: 'شكرا لك! تم إرسال رسالتك بنجاح.',
    },
    tr: {
      invalidEmail: 'Lütfen geçerli bir e-posta adresi girin',
      genericError: 'Bir sorun oluştu. Lütfen tekrar deneyin.',
      sending: 'Gönderiliyor...',
      contactSuccess: 'Teşekkürler! Mesajınız başarıyla gönderildi.',
    },
  };

  return strings[locale];
};

// ============================================================================
// 1. MOBILE NAVIGATION TOGGLE
// ============================================================================

const mobileNavToggle = () => {
  const navToggleBtn = document.querySelector('[data-nav-toggle]');
  const menu = document.querySelector('.nav-menu');
  const body = document.body;

  if (navToggleBtn) {
    const setOpen = (isOpen) => {
      body.classList.toggle('nav-open', isOpen);
      navToggleBtn.setAttribute('aria-expanded', String(isOpen));
    };

    if (menu) {
      if (!menu.id) menu.id = 'site-menu';
      navToggleBtn.setAttribute('aria-controls', menu.id);

      // Close the menu when a page is chosen
      menu.querySelectorAll('a').forEach(link => link.addEventListener('click', () => setOpen(false)));
    }

    setOpen(false);
    navToggleBtn.addEventListener('click', () => setOpen(!body.classList.contains('nav-open')));

    // ... with a touch beside the menu, and with the Escape key
    document.addEventListener('pointerdown', (event) => {
      if (body.classList.contains('nav-open') && !event.target.closest('.nav')) setOpen(false);
    });
    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && body.classList.contains('nav-open')) {
        setOpen(false);
        navToggleBtn.focus();
      }
    });
  }

  // The list under "Learn". Most pages open it with a script of their own, so
  // this step only acts where the state has not changed by the end of the click.
  const lists = Array.from(document.querySelectorAll('.nav-dropdown'));
  const toggleOf = (event) => event.target.closest('.nav-dropdown-toggle');
  const showStates = () => lists.forEach(list => {
    list.querySelector('.nav-dropdown-toggle')?.setAttribute('aria-expanded', String(list.classList.contains('open')));
  });
  let wasOpen = false;

  document.addEventListener('click', (event) => {
    wasOpen = Boolean(toggleOf(event)?.closest('.nav-dropdown.open'));
  }, true);
  document.addEventListener('click', (event) => {
    const list = toggleOf(event)?.closest('.nav-dropdown');
    if (!list) return;
    if (list.classList.contains('open') === wasOpen) list.classList.toggle('open');
    showStates();
  });
  // Where the menu is a row, a touch elsewhere closes the list
  document.addEventListener('pointerdown', (event) => {
    if (event.target.closest('.nav-dropdown') || !navToggleBtn || getComputedStyle(navToggleBtn).display !== 'none') return;
    lists.forEach(list => list.classList.remove('open'));
    showStates();
  });
  showStates();
};

// ============================================================================
// 2. SCROLL-BASED NAVIGATION
// ============================================================================

const scrollBasedNavigation = () => {
  const nav = document.querySelector('nav');
  if (!nav) return;

  const scrollThreshold = 50;

  window.addEventListener('scroll', () => {
    if (window.scrollY > scrollThreshold) {
      nav.classList.add('scrolled');
    } else {
      nav.classList.remove('scrolled');
    }
  });
};

// ============================================================================
// 3. SMOOTH SCROLL FOR ANCHOR LINKS
// ============================================================================

const smoothScroll = () => {
  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', (e) => {
      const href = anchor.getAttribute('href');

      // Ignore empty hashes
      if (href === '#') return;

      const target = document.querySelector(href);
      if (!target) return;

      e.preventDefault();

      target.scrollIntoView({
        behavior: 'smooth',
        block: 'start'
      });
    });
  });
};

// ============================================================================
// 4. FADE-IN ON SCROLL WITH INTERSECTION OBSERVER
// ============================================================================

const fadeInOnScroll = () => {
  const elements = document.querySelectorAll('[class*="fade-in"]');
  if (elements.length === 0) return;

  const observerOptions = {
    threshold: 0.1,
    rootMargin: '0px'
  };

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        // Optional: unobserve after element becomes visible
        // observer.unobserve(entry.target);
      }
    });
  }, observerOptions);

  elements.forEach(element => {
    observer.observe(element);
  });
};

// ============================================================================
// 5. ACTIVE NAVIGATION HIGHLIGHTING
// ============================================================================

const activeNavigation = () => {
  const navLinks = document.querySelectorAll('.nav-link, a[data-nav-link]');
  // An address that ends in "/" is the index page of its folder
  const pageOf = path => path.replace(/\/$/, '/index.html');
  const currentPath = pageOf(window.location.pathname);

  navLinks.forEach(link => {
    // Check if the link leads to the current page
    if (link.getAttribute('href') && pageOf(link.pathname) === currentPath) {
      link.classList.add('active');
      link.setAttribute('aria-current', 'page');
    } else {
      link.classList.remove('active');
      link.removeAttribute('aria-current');
    }
  });
};

// ============================================================================
// 6b. CONTACT FORM HANDLER
// ============================================================================

const contactFormHandler = () => {
  const form = document.querySelector('[data-contact-form]');
  if (!form) return;

  const localeStrings = getLocaleStrings();
  form.addEventListener('submit', async (e) => {
    e.preventDefault();

    const name = form.querySelector('#contact-name')?.value || '';
    const email = form.querySelector('#contact-email')?.value || '';
    const subject = form.querySelector('#contact-subject')?.value || '';
    const message = form.querySelector('#contact-message')?.value || '';

    if (!email || !isValidEmail(email)) {
      showFormError(form, localeStrings.invalidEmail);
      return;
    }

    const submitBtn = form.querySelector('.btn-submit');
    const originalText = submitBtn.textContent;
    submitBtn.textContent = localeStrings.sending;
    submitBtn.disabled = true;

    try {
      const response = await fetch(FORMSPREE_ENDPOINT, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
        body: JSON.stringify({ name, email, subject, message, _formtype: 'contact' })
      });

      if (response.ok) {
        form.innerHTML = `<div class="form-success" role="alert"><p>${localeStrings.contactSuccess}</p></div>`;
      } else {
        throw new Error('Submission failed');
      }
    } catch (err) {
      submitBtn.textContent = originalText;
      submitBtn.disabled = false;
      showFormError(form, localeStrings.genericError);
    }
  });
};

/**
 * Basic email validation helper
 */
const isValidEmail = (email) => {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return emailRegex.test(email);
};

/**
 * Show form error message
 */
const showFormError = (form, message) => {
  let errorElement = form.querySelector('.form-error');

  if (!errorElement) {
    errorElement = document.createElement('div');
    errorElement.className = 'form-error';
    errorElement.setAttribute('role', 'alert');
    form.insertBefore(errorElement, form.firstChild);
  }

  errorElement.textContent = message;
  errorElement.style.display = 'block';

  // Hide error after 5 seconds
  setTimeout(() => {
    errorElement.style.display = 'none';
  }, 5000);
};

// ============================================================================
// 7. DASHBOARD PLACEHOLDER - CSS-BASED BAR CHART
// ============================================================================

/**
 * Creates a simple bar chart using CSS
 * @param {Object} data - Object with country/label as key and value as number
 * @param {HTMLElement} containerElement - Target element to render chart
 */
const createBarChart = (data, containerElement) => {
  if (!containerElement || !data || Object.keys(data).length === 0) {
    console.warn('Invalid data or container for bar chart');
    return;
  }

  // Find max value for scaling
  const values = Object.values(data);
  const maxValue = Math.max(...values);

  // Clear container
  containerElement.innerHTML = '';

  // Create chart wrapper
  const chartWrapper = document.createElement('div');
  chartWrapper.className = 'bar-chart';

  // Create bars
  Object.entries(data).forEach(([label, value]) => {
    const barContainer = document.createElement('div');
    barContainer.className = 'bar-item';

    const label_el = document.createElement('div');
    label_el.className = 'bar-label';
    label_el.textContent = label;

    const barOuter = document.createElement('div');
    barOuter.className = 'bar-outer';

    const bar = document.createElement('div');
    bar.className = 'bar';

    // Calculate percentage for width
    const percentage = (value / maxValue) * 100;
    bar.style.width = percentage + '%';

    const valueLabel = document.createElement('span');
    valueLabel.className = 'bar-value';
    valueLabel.textContent = value.toLocaleString();

    barOuter.appendChild(bar);
    barOuter.appendChild(valueLabel);

    barContainer.appendChild(label_el);
    barContainer.appendChild(barOuter);

    chartWrapper.appendChild(barContainer);
  });

  containerElement.appendChild(chartWrapper);
};

// ============================================================================
// 8. COUNTER ANIMATION FOR STAT CARDS
// ============================================================================

const counterAnimation = () => {
  const countElements = document.querySelectorAll('[data-count]');
  if (countElements.length === 0) return;

  const observerOptions = {
    threshold: 0.5,
    rootMargin: '0px'
  };

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting && !entry.target.classList.contains('counted')) {
        const targetValue = parseInt(entry.target.getAttribute('data-count'), 10);
        animateCounter(entry.target, targetValue);
        entry.target.classList.add('counted');
      }
    });
  }, observerOptions);

  countElements.forEach(element => {
    observer.observe(element);
  });
};

/**
 * Animate a counter from 0 to target value
 */
const animateCounter = (element, targetValue) => {
  const duration = 2000; // 2 seconds
  const startTime = Date.now();
  const startValue = 0;

  const updateCounter = () => {
    const elapsed = Date.now() - startTime;
    const progress = Math.min(elapsed / duration, 1);

    // Easing function for smooth animation
    const easedProgress = progress < 0.5
      ? 2 * progress * progress
      : -1 + (4 - 2 * progress) * progress;

    const currentValue = Math.floor(startValue + (targetValue - startValue) * easedProgress);
    element.textContent = currentValue.toLocaleString();

    if (progress < 1) {
      requestAnimationFrame(updateCounter);
    } else {
      element.textContent = targetValue.toLocaleString();
    }
  };

  updateCounter();
};

// ============================================================================
// 9. SEARCH/FILTER FOR BLOG POSTS
// ============================================================================

const searchFilter = () => {
  const filterButtons = document.querySelectorAll('[data-filter-btn]');
  const filterCards = document.querySelectorAll('[data-category]');

  if (filterButtons.length === 0 || filterCards.length === 0) return;

  filterButtons.forEach(button => {
    button.addEventListener('click', () => {
      const category = button.getAttribute('data-filter-btn');

      // Update active button
      filterButtons.forEach(btn => btn.classList.remove('active'));
      button.classList.add('active');

      // Filter cards
      filterCards.forEach(card => {
        const cardCategory = card.getAttribute('data-category');

        if (category === 'all' || cardCategory === category) {
          card.style.display = '';
          // Trigger fade-in animation
          setTimeout(() => {
            card.classList.add('visible');
          }, 10);
        } else {
          card.style.display = 'none';
          card.classList.remove('visible');
        }
      });
    });
  });
};

// ============================================================================
// 10. BACK TO TOP BUTTON
// ============================================================================

const backToTopButton = () => {
  const backToTopBtn = document.querySelector('[data-back-to-top]');
  if (!backToTopBtn) return;

  const scrollThreshold = 500;
  let lastY = window.scrollY;

  // Show/hide button based on scroll position
  window.addEventListener('scroll', () => {
    // On phones it stays away while the reader moves down, so that it covers no text
    if (Math.abs(window.scrollY - lastY) > 8) {
      backToTopBtn.classList.toggle('is-resting', window.scrollY > lastY);
      lastY = window.scrollY;
    }
    if (window.scrollY > scrollThreshold) {
      backToTopBtn.classList.add('visible');
    } else {
      backToTopBtn.classList.remove('visible');
    }
  });

  // Scroll to top on click
  backToTopBtn.addEventListener('click', (e) => {
    e.preventDefault();
    window.scrollTo({
      top: 0,
      behavior: 'smooth'
    });
  });
};

// ============================================================================
// 11. THEME TOGGLE (DARK / LIGHT MODE)
// ============================================================================

const themeToggle = () => {
  const toggleBtn = document.querySelector('.theme-toggle');
  if (!toggleBtn) return;

  // Apply saved theme immediately (also handled by inline script for flash-free load)
  const savedTheme = localStorage.getItem('ie-theme');
  if (savedTheme) {
    document.documentElement.setAttribute('data-theme', savedTheme);
  }

  toggleBtn.addEventListener('click', () => {
    const currentTheme = document.documentElement.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';

    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('ie-theme', newTheme);
  });
};

// ============================================================================
// 12. LANGUAGE SWITCHER DROPDOWN
// ============================================================================

const languageSwitcherDropdown = () => {
  const switchers = document.querySelectorAll('.lang-switcher');
  if (switchers.length === 0) return;

  const closeAllSwitchers = (exception = null) => {
    switchers.forEach((switcher) => {
      if (switcher === exception) return;

      const trigger = switcher.querySelector('.lang-toggle.active') || switcher.querySelector('.lang-toggle');
      switcher.classList.remove('is-open');

      if (trigger) {
        trigger.setAttribute('aria-expanded', 'false');
      }
    });
  };

  switchers.forEach((switcher, index) => {
    if (switcher.dataset.dropdownReady === 'true') return;

    const links = Array.from(switcher.querySelectorAll('.lang-toggle'));
    if (links.length <= 1) return;

    const activeLink = switcher.querySelector('.lang-toggle.active') || links[0];
    const alternativeLinks = links.filter(link => link !== activeLink);
    if (alternativeLinks.length === 0) return;

    const menu = document.createElement('div');
    menu.className = 'lang-menu';
    menu.id = `lang-menu-${index + 1}`;
    menu.setAttribute('aria-label', switcher.getAttribute('aria-label') || 'Language selector');

    alternativeLinks.forEach((link) => {
      menu.appendChild(link);
    });

    switcher.appendChild(menu);
    switcher.classList.add('lang-switcher--dropdown');
    switcher.dataset.dropdownReady = 'true';

    activeLink.setAttribute('aria-haspopup', 'true');
    activeLink.setAttribute('aria-expanded', 'false');
    activeLink.setAttribute('aria-controls', menu.id);

    activeLink.addEventListener('click', (event) => {
      event.preventDefault();

      const isOpening = !switcher.classList.contains('is-open');
      closeAllSwitchers(isOpening ? switcher : null);
      switcher.classList.toggle('is-open', isOpening);
      activeLink.setAttribute('aria-expanded', isOpening ? 'true' : 'false');
    });

    activeLink.addEventListener('keydown', (event) => {
      if (event.key === 'ArrowDown') {
        event.preventDefault();
        closeAllSwitchers(switcher);
        switcher.classList.add('is-open');
        activeLink.setAttribute('aria-expanded', 'true');
        alternativeLinks[0]?.focus();
      }

      if (event.key === 'Escape') {
        switcher.classList.remove('is-open');
        activeLink.setAttribute('aria-expanded', 'false');
      }
    });

    menu.addEventListener('keydown', (event) => {
      if (event.key === 'Escape') {
        switcher.classList.remove('is-open');
        activeLink.setAttribute('aria-expanded', 'false');
        activeLink.focus();
      }
    });
  });

  document.addEventListener('pointerdown', (event) => {
    if (!event.target.closest('.lang-switcher')) {
      closeAllSwitchers();
    }
  });

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') {
      closeAllSwitchers();
    }
  });
};

// ============================================================================
// 13. LONG PAGES ON PHONES: PARTS THAT OPEN AND CLOSE
// ============================================================================

// The part of the page that the address names after its # mark
const targetOfAddress = () => {
  try {
    return location.hash.length > 1 ? document.getElementById(decodeURIComponent(location.hash.slice(1))) : null;
  } catch (error) {
    return null;
  }
};

// The letters arrive a moment after the page, and lines may break anew. A reader who came by a
// link to one part is brought to that part once more, unless the page has been moved by hand.
const followAddress = () => {
  if (!targetOfAddress()) return;
  let touched = false;
  ['wheel', 'touchstart', 'pointerdown', 'keydown'].forEach(type => {
    window.addEventListener(type, () => { touched = true; }, { once: true, passive: true });
  });
  const bringBack = () => document.fonts.ready.then(() => {
    if (!touched) targetOfAddress()?.scrollIntoView({ behavior: 'instant' });
  });
  if (document.readyState === 'complete') bringBack();
  else window.addEventListener('load', bringBack, { once: true });
};

// Which part is open at first is written in css/style.css (section 28), so that
// the page has its final height before this script runs. Wide screens show all.
const foldedParts = () => {
  const phone = window.matchMedia('(max-width: 767px)');
  const kinds = [
    { part: '.media-tab', head: '.curriculum-part' },
    { part: '.review-section', head: '.review-section-title' },
    { part: '.book-category', head: '.book-category-title' },
    { part: '.chapters-grid > .chapter-card', head: '.chapter-title' },
  ];

  kinds.forEach(kind => document.querySelectorAll(kind.part).forEach(part => {
    const head = part.querySelector(kind.head);
    if (!head || part.children.length < 2) return;

    let button = null;
    const isOpen = () => part.classList.contains('is-open') ||
      (!part.classList.contains('is-closed') && getComputedStyle(part).getPropertyValue('--fold').trim() !== 'closed');
    const setOpen = (open) => {
      part.classList.toggle('is-open', open);
      part.classList.toggle('is-closed', !open);
      button?.setAttribute('aria-expanded', String(open));
    };
    const arrange = () => {
      if (phone.matches && !button) {
        button = document.createElement('button');
        button.type = 'button';
        button.className = 'fold-button';
        button.append(...head.childNodes);
        head.append(button);
        setOpen(isOpen());
        button.addEventListener('click', () => setOpen(!part.classList.contains('is-open')));
      } else if (!phone.matches && button) {
        button.replaceWith(...button.childNodes);
        button = null;
      }
    };

    arrange();
    phone.addEventListener('change', arrange);

    // An address or a link that points into a closed part opens it
    const openForAddress = () => {
      const target = targetOfAddress();
      if (!phone.matches || !target || !part.contains(target)) return;
      setOpen(true);
      target.scrollIntoView();
    };
    openForAddress();
    window.addEventListener('hashchange', openForAddress);
  }));
};

// ============================================================================
// 14. PODCAST EPISODES
// ============================================================================

// Each episode row opens its player. The recording is asked for only then.
const episodeRows = () => {
  document.querySelectorAll('.episode-row[data-episode]').forEach(row => {
    const details = document.getElementById(`ep-${row.dataset.episode}`);
    if (!details) return;

    row.setAttribute('role', 'button');
    row.setAttribute('aria-controls', details.id);
    row.tabIndex = 0;
    row.addEventListener('keydown', (event) => {
      if (event.key !== 'Enter' && event.key !== ' ') return;
      event.preventDefault();
      row.click();
    });

    const showState = () => {
      const isOpen = details.classList.contains('open');
      row.setAttribute('aria-expanded', String(isOpen));
      if (isOpen) details.querySelectorAll('audio[preload="none"]').forEach(audio => { audio.preload = 'metadata'; });
    };
    new MutationObserver(showState).observe(details, { attributes: true, attributeFilter: ['class'] });
    showState();
  });
};

// ============================================================================
// INITIALIZATION
// ============================================================================

/**
 * Initialize all modules when DOM is ready
 */
const initializeApp = () => {
  // Ensure DOM is fully loaded
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initModules);
  } else {
    initModules();
  }
};

/**
 * Load all modules
 */
const initModules = () => {
  console.log('Initializing Islamic Economics Website features...');

  themeToggle();
  mobileNavToggle();
  scrollBasedNavigation();
  smoothScroll();
  fadeInOnScroll();
  activeNavigation();
  contactFormHandler();
  counterAnimation();
  searchFilter();
  backToTopButton();
  languageSwitcherDropdown();
  foldedParts();
  episodeRows();
  followAddress();

  console.log('All features initialized successfully.');
};

// Start initialization
initializeApp();

// ============================================================================
// EXPORTS FOR EXTERNAL USE (if needed in other modules)
// ============================================================================

window.IslamicEconomics = {
  createBarChart,
  animateCounter,
  isValidEmail,
  showFormError
};
