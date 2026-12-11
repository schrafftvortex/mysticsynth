/*
  Lightbox: click an image marked with data-lightbox to view it on a dark
  overlay, scaled to fit the window (never past its real size).
  Close with a click anywhere, the Close button, or Escape.
  Optional: data-caption="..." sets the caption; otherwise the alt text is used.
  Its styles live in this file (STYLES below), not in styles.css.
*/
(function () {
    var overlay, img, caption, lastFocus;

    // The viewer carries its own styles, so it works even when a browser
    // still has an older cached copy of styles.css.
    var STYLES = `
        img[data-lightbox] {
            cursor: zoom-in;
        }

        img[data-lightbox]:focus-visible {
            outline: 2px solid #89CFF0;
            outline-offset: 4px;
        }

        html.lightbox-open {
            overflow: hidden; /* no page scrolling behind the overlay */
        }

        .lightbox {
            position: fixed;
            inset: 0;
            z-index: 1000;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 3vh 3vw;
            background-color: rgba(8, 5, 14, 0.92);
            cursor: zoom-out;
            animation: lightbox-fade 0.15s ease-out;
        }

        .lightbox[hidden] {
            display: none;
        }

        .lightbox-figure {
            margin: 0;
            display: flex;
            flex-direction: column;
            align-items: center;
            max-width: 100%;
            max-height: 100%;
        }

        .lightbox-image {
            display: block;
            max-width: 94vw;
            max-height: 86vh; /* leaves room for the caption */
            width: auto;
            height: auto;
            border-radius: 4px;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.7);
        }

        .lightbox-caption {
            margin-top: 12px;
            max-width: 80ch;
            text-align: center;
            color: #ddd;
            font-size: 0.95rem;
        }

        .lightbox-close {
            position: absolute;
            top: 14px;
            right: 18px;
            padding: 6px 12px;
            font: inherit;
            font-size: 0.9rem;
            color: #ddd;
            background-color: rgba(30, 30, 30, 0.8);
            border: 1px solid #555;
            border-radius: 4px;
            cursor: pointer;
        }

        .lightbox-close:hover,
        .lightbox-close:focus-visible {
            color: #FF7F00;
            border-color: #FF7F00;
        }

        @keyframes lightbox-fade {
            from { opacity: 0; }
            to   { opacity: 1; }
        }

        @media (prefers-reduced-motion: reduce) {
            .lightbox {
                animation: none;
            }
        }
    `;

    function addStyles() {
        if (document.getElementById('lightbox-styles')) return;
        var style = document.createElement('style');
        style.id = 'lightbox-styles';
        style.textContent = STYLES;
        document.head.append(style);
    }
    addStyles();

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
