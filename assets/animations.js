// Reveal the cards, charts, tables and texts of the app with an animation, once,
// the first time each of them scrolls into view. The animations themselves are
// in style.css: this script only marks each element with data-shown when it is
// seen. Streamlit can run the script again at every page, so it sets itself up
// only the first time.
(() => {
  if (window.bookInsightsAnimations) return;
  window.bookInsightsAnimations = true;

  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  if (reducedMotion.matches || !("IntersectionObserver" in window)) return;

  const SELECTOR = [
    '[data-testid="stMetric"]',
    '[class*="st-key-answer"]',
    '[data-testid="stHeading"]',
    '[data-testid="stImage"]',
    '[data-testid="stDataFrame"]',
    // Texts and controls, except those inside the cards, which move with them
    ':is([data-testid="stMarkdown"], [data-testid="stCaptionContainer"], ' +
      '[data-testid="stSlider"], [data-testid="stExpander"], ' +
      '[data-testid="stAlert"], [data-testid="stSelectbox"])' +
      ':not([class*="st-key-answer"] *)',
  ].join(", ");

  // From now on, style.css hides the elements that were not seen yet
  document.documentElement.classList.add("reveal-ready");

  const observer = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          entry.target.dataset.shown = "true";
          observer.unobserve(entry.target);
        }
      }
    },
    // An element is revealed when it is 40px inside the window
    { rootMargin: "0px 0px -40px 0px" }
  );

  // Safety net for fast scrolling, when an element can jump from below the
  // window to above it between two frames: reveal every element whose top is
  // already above the bottom edge of the window
  const revealPassed = () => {
    const limit = window.innerHeight - 40;
    for (const element of document.querySelectorAll("[data-watched]:not([data-shown])")) {
      // offsetParent is null for hidden elements, e.g. in a closed expander
      if (element.offsetParent !== null && element.getBoundingClientRect().top < limit) {
        element.dataset.shown = "true";
        observer.unobserve(element);
      }
    }
  };
  let scrollScheduled = false;
  // The page scrolls inside a Streamlit container, whose scroll events do not
  // bubble: they are caught on the way down (capture)
  document.addEventListener(
    "scroll",
    () => {
      if (!scrollScheduled) {
        scrollScheduled = true;
        requestAnimationFrame(() => {
          scrollScheduled = false;
          revealPassed();
        });
      }
    },
    { capture: true, passive: true }
  );

  // Watch the elements not seen yet, also those added later by Streamlit when
  // the user changes page or moves a widget. This runs before the browser
  // paints the new elements, so they never flash before being hidden.
  const watchNewElements = () => {
    for (const element of document.querySelectorAll(SELECTOR)) {
      if (!element.dataset.watched) {
        element.dataset.watched = "true";
        observer.observe(element);
      }
    }
  };
  watchNewElements();
  new MutationObserver(watchNewElements).observe(document.body, {
    childList: true,
    subtree: true,
  });
})();
