(() => {
  const page = window.location;
  if (page.protocol !== 'https:' || !['/', '/index.html'].includes(page.pathname)) return;

  // Keep form paths and URLs with query data out of the referrer payload.
  if (document.referrer) {
    const referrer = new URL(document.referrer);
    if (referrer.search || referrer.hash) return;
    if (referrer.origin === page.origin &&
        /^\/(acolhimento|faca-parte)(\/|$)/i.test(referrer.pathname)) return;
  }

  const endpoint = '/_vercel/insights/script.js';
  if (document.querySelector('script[src="' + endpoint + '"]')) return;

  window.va = window.va || function () {
    (window.vaq = window.vaq || []).push(arguments);
  };

  window.va('beforeSend', event => {
    if (event.type !== 'pageview') return null;
    const url = new URL(event.url);
    if (url.origin !== page.origin || !['/', '/index.html'].includes(url.pathname)) return null;
    url.search = '';
    url.hash = '';
    return { ...event, url: url.toString() };
  });

  const script = document.createElement('script');
  script.src = endpoint;
  script.async = true;
  document.head.append(script);
})();