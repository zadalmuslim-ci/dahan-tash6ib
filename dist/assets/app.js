/* أدوات مشتركة: نسخ رقم فودافون كاش */
(function () {
  var NUM = '01006950062';
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-copy]');
    if (!b) return;
    var val = b.getAttribute('data-copy') || NUM;
    var done = function () {
      var old = b.textContent;
      b.textContent = 'اتنسخ ✓';
      b.classList.add('copy-ok');
      setTimeout(function () { b.textContent = old; b.classList.remove('copy-ok'); }, 2200);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(val).then(done, function () { fallback(val, done); });
    } else {
      fallback(val, done);
    }
  });
  function fallback(val, done) {
    var t = document.createElement('textarea');
    t.value = val; t.setAttribute('readonly', ''); t.style.position = 'absolute'; t.style.left = '-9999px';
    document.body.appendChild(t); t.select();
    try { document.execCommand('copy'); done(); } catch (err) {}
    document.body.removeChild(t);
  }
})();
