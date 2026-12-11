/*
  Lightbox: click an image marked with data-lightbox to view it on a dark
  overlay, scaled to fit the window (never past its real size).
  Close with a click anywhere, the Close button, or Escape.
  Optional: data-caption="..." sets the caption; otherwise the alt text is used.
*/
(function () {
    var overlay, img, caption, lastFocus;

    function build() {
        overlay = document.createElement('div');
        overlay.className = 'lightbox';
        overlay.setAttribute('role', 'dialog');
        overlay.setAttribute('aria-modal', 'true');
        overlay.hidden = true;

        var close = document.createElement('button');
        close.className = 'lightbox-close';
        close.type = 'button';
        close.textContent = 'Close ✕';

        var figure = document.createElement('figure');
        figure.className = 'lightbox-figure';
        img = document.createElement('img');
        img.className = 'lightbox-image';
        caption = document.createElement('figcaption');
        caption.className = 'lightbox-caption';
        figure.append(img, caption);

        overlay.append(close, figure);
        overlay.addEventListener('click', hide);   // any click closes, including the button
        document.body.append(overlay);
    }

    function show(source) {
        if (!overlay) build();
        lastFocus = document.activeElement;
        img.src = source.currentSrc || source.src;
        img.alt = source.alt || '';
        caption.textContent = source.dataset.caption || source.alt || '';
        caption.hidden = !caption.textContent;
        overlay.hidden = false;
        document.documentElement.classList.add('lightbox-open');
        overlay.querySelector('.lightbox-close').focus();
    }

    function hide() {
        if (!overlay || overlay.hidden) return;
        overlay.hidden = true;
        document.documentElement.classList.remove('lightbox-open');
        if (lastFocus) lastFocus.focus();
    }

    document.addEventListener('click', function (event) {
        var target = event.target.closest('img[data-lightbox]');
        if (!target) return;
        event.preventDefault();   // in case the image sits inside a link
        show(target);
    });

    document.addEventListener('keydown', function (event) {
        if (event.key === 'Escape') hide();
        var target = event.target.closest && event.target.closest('img[data-lightbox]');
        if (target && (event.key === 'Enter' || event.key === ' ')) {
            event.preventDefault();
            show(target);
        }
    });

    // Make marked images reachable with the keyboard
    document.querySelectorAll('img[data-lightbox]').forEach(function (el) {
        el.tabIndex = 0;
    });
})();
