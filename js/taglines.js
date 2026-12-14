/*
  Random masthead tagline. Edit the list below: one tagline per line,
  in quotes, each followed by a comma.

  Each page loads this right after its masthead (<div class="hero">),
  without defer, so the swap happens before the browser first paints the
  header and the page's own tagline (the no-JavaScript default) never
  flashes.
*/
var TAGLINES = [
    // Taglines the pages already had
    "Eternity whispers.",
    "Endless searching.",
    "Endless finding.",
    "You seek forbidden knowledge.",
    "Variations on Om.",
    "Ego smear.",
    "The void can paint too.",
    "What's been going through my earbuds lately.",
    "Digging in deep now.",

    // New
    "Signal found. Meaning pending.",
    "The oscillator never stops.",
    "Hand-coded. Barely.",
    "Thinking out loud in HTML.",
    "Low-pass filtered thoughts.",
    "Reverb on everything.",
    "Listening, mostly.",
    "Twenty-five albums a week. No regrets.",
    "Best viewed at 960 pixels wide.",
    "Still loading the meaning of life.",
    "Your visit has been logged by no one.",
    "Dispatches from inside the clay pot.",
    "The cosmos, unsponsored.",
    "Under construction, permanently."
];

(function () {
    var tagline = document.querySelector(".hero p");
    if (tagline && TAGLINES.length) {
        tagline.textContent = TAGLINES[Math.floor(Math.random() * TAGLINES.length)];
    }
})();
