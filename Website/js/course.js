/* The course page: a lecture plays in the place of its picture. Nothing comes from YouTube until the
   reader presses the picture or the title. Without this file both are ordinary links to YouTube. */
(function () {
  'use strict';
  var open = null;

  function close() {
    if (!open) return;
    open.item.classList.remove('is-playing');
    open.frame.parentNode.replaceChild(open.picture, open.frame);
    open = null;
  }

  function play(item) {
    var picture = item.querySelector('.course-play');
    var top = item.getBoundingClientRect().top;
    var frame = document.createElement('iframe');
    close();
    frame.className = 'course-frame';
    frame.title = item.querySelector('.course-title').textContent;
    frame.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen; web-share';
    frame.allowFullscreen = true;
    frame.referrerPolicy = 'strict-origin-when-cross-origin';
    frame.src = 'https://www.youtube-nocookie.com/embed/' + picture.getAttribute('data-film') + '?autoplay=1&playsinline=1&rel=0';
    picture.parentNode.replaceChild(frame, picture);
    item.classList.add('is-playing');
    open = { item: item, frame: frame, picture: picture };

    /* A film that closes further up must not move this one away from the reader's eye. */
    window.scrollBy({ top: item.getBoundingClientRect().top - top, behavior: 'instant' });
    var place = frame.getBoundingClientRect();
    if (place.top < 80 || place.bottom > window.innerHeight) frame.scrollIntoView({ block: 'center' });
    frame.focus({ preventScroll: true });
  }

  document.querySelectorAll('.course-lecture').forEach(function (item) {
    item.addEventListener('click', function (event) {
      var link = event.target.closest('.course-play, .course-title');
      if (!link || event.button || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      if (item.classList.contains('is-playing')) return; /* the title now leads to YouTube */
      event.preventDefault();
      play(item);
    });
  });
})();
