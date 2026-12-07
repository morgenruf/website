/* sign_up_click (OCT-654): know which page sent each product sign-up.
 *
 * 1. Every link to the product app gets utm_source=morgenruf.dev, utm_medium=website and
 *    utm_content=<this page's path>, so the app can see the landing page.
 * 2. A click on one sends the GA4 event sign_up_click (page_path, link_url)
 *    through the page's own gtag, so it follows the cookie banner exactly like
 *    the page view does (Consent Mode: cookieless ping until Accept).
 * If gtag.js has not loaded yet when a same-tab link is clicked, the
 * navigation waits for the hit, at most 800 ms.
 */
(function () {
  var SITE = 'morgenruf.dev';
  function isApp(u) { return u.hostname === 'app.morgenruf.dev' && /^\/install/.test(u.pathname); }
  function tag(a) {
    var u;
    try { u = new URL(a.href, location.href); } catch (e) { return null; }
    if (!isApp(u)) return null;
    if (!u.searchParams.has('utm_source')) {
      u.searchParams.set('utm_source', SITE);
      u.searchParams.set('utm_medium', 'website');
      u.searchParams.set('utm_content', location.pathname);
      a.href = u.toString();
    }
    return u;
  }
  function tagAll() {
    var links = document.querySelectorAll('a[href]');
    for (var i = 0; i < links.length; i++) tag(links[i]);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', tagAll);
  else tagAll();
  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    var u = a && tag(a);
    if (!u || typeof window.gtag !== 'function') return;
    var params = { page_path: location.pathname, link_url: u.origin + u.pathname };
    var sameTab = !e.defaultPrevented && e.button === 0 && !e.metaKey && !e.ctrlKey && !e.shiftKey && !e.altKey &&
      (!a.target || a.target === '_self');
    if (sameTab && !window.google_tag_manager) {
      e.preventDefault();
      var gone = false, href = a.href;
      var go = function () { if (!gone) { gone = true; location.href = href; } };
      params.event_callback = go;
      setTimeout(go, 800);
    }
    window.gtag('event', 'sign_up_click', params);
  });
})();
