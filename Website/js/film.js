/* A film page: nothing comes from YouTube until the reader presses the button.
   Then its frame, from the address without cookies, takes the place of our own picture.
   Without this file the button and the parts are ordinary links to YouTube. */
(function () {
  'use strict';
  var play = document.querySelector('.fp-play[data-film]');
  if (!play) return;
  var box = play.parentNode;

  function start(seconds) {
    var frame = document.createElement('iframe');
    frame.title = play.getAttribute('data-title');
    frame.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen; web-share';
    frame.allowFullscreen = true;
    frame.referrerPolicy = 'strict-origin-when-cross-origin';
    frame.src = 'https://www.youtube-nocookie.com/embed/' + play.getAttribute('data-film') +
      '?autoplay=1&playsinline=1&rel=0' + (seconds ? '&start=' + seconds : '');
    box.textContent = '';
    box.appendChild(frame);
    frame.focus({ preventScroll: true });
  }

  function plain(event) { return event.button || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey; }

  play.addEventListener('click', function (event) {
    if (plain(event)) return;
    event.preventDefault();
    start(0);
  });
  document.querySelectorAll('.fp-parts a[data-start]').forEach(function (link) {
    link.addEventListener('click', function (event) {
      if (plain(event)) return;
      event.preventDefault();
      start(Number(link.getAttribute('data-start')));
      var top = box.getBoundingClientRect().top;
      if (top < 80 || top > window.innerHeight / 2) box.scrollIntoView({ block: 'center' });
    });
  });
})();
