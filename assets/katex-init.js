/* KaTeX auto-render — Material's document$ fires on every (instant) navigation */
document$.subscribe(function () {
  renderMathInElement(document.body, {
    delimiters: [
      { left: "\\(", right: "\\)", display: false },
      { left: "\\[", right: "\\]", display: true },
    ],
    strict: "ignore",
    throwOnError: false,
  });
});
