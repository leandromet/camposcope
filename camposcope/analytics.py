"""The Google Analytics tag, kept from learning which property is on screen.

The address names the property (``state/_link.py``), and the tag reads the address by itself: with
"page changes based on browser history events" on, it sends the live address and the previous one
after every ``replaceState``, whatever ``page_location`` or ``send_page_view`` the ``config`` command
was given. Clicks on links to the other platforms carry the place too. So the values are blanked in
what the tag is about to send, whichever event it belongs to; the names stay, and tell only that some
property was open.

Google offers the same in the console ("Redact data", URL query parameters). This does not replace
that setting, and does not depend on it.
"""

from __future__ import annotations

import json
from typing import Any, List

import reflex as rx

#: What identifies a property in an address.
PRIVATE_PARAMS = ("car", "pid", "lat", "lon")

_JS = r"""
(function () {
  var pairs = /((?:[?&]|%(?:25)*(?:3F|26))(?:NAMES)(?:=|%(?:25)*3D))(?:(?!%(?:25)*(?:26|23))[^&#\s])*/gi;
  var google = /^https:\/\/([\w-]+\.)*(google-analytics|googletagmanager|google|doubleclick)\.[a-z.]+\//i;
  function clean(s) { return typeof s === 'string' ? s.replace(pairs, '$1') : s; }
  function toGoogle(u) { return google.test(String(u && u.url || u)); }
  var send = window.fetch, beacon = navigator.sendBeacon, open = XMLHttpRequest.prototype.open,
      post = XMLHttpRequest.prototype.send,
      src = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, 'src');
  window.fetch = function (u, o) {
    if (!toGoogle(u)) return send.apply(window, arguments);
    if (o && typeof o.body === 'string') o = Object.assign({}, o, {body: clean(o.body)});
    return send.call(window, u && u.url ? new Request(clean(u.url), u) : clean(String(u)), o);
  };
  if (beacon) navigator.sendBeacon = function (u, d) {
    return toGoogle(u) ? beacon.call(navigator, clean(String(u)), clean(d)) : beacon.call(navigator, u, d);
  };
  XMLHttpRequest.prototype.open = function (m, u) {
    this.__toGoogle = toGoogle(u);
    if (this.__toGoogle) arguments[1] = clean(String(u));
    return open.apply(this, arguments);
  };
  XMLHttpRequest.prototype.send = function (d) { return post.call(this, this.__toGoogle ? clean(d) : d); };
  Object.defineProperty(HTMLImageElement.prototype, 'src', {
    configurable: true, enumerable: src.enumerable, get: src.get,
    set: function (u) { src.set.call(this, toGoogle(u) ? clean(String(u)) : u); }
  });
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { window.dataLayer.push(arguments); };
  gtag('js', new Date());
  gtag('config', ID, {page_location: clean(window.location.href), page_referrer: clean(document.referrer)});
})();
"""


def tag_script(measurement_id: str) -> str:
    return _JS.replace("NAMES", "|".join(PRIVATE_PARAMS)).replace("ID,", json.dumps(measurement_id) + ",")


def head_components(measurement_id: str) -> List[Any]:
    """Nothing without an id (local work). The inline script comes first: it must be in place before
    the tag loads."""
    if not measurement_id:
        return []
    return [
        rx.el.script(tag_script(measurement_id)),
        rx.el.script(src=f"https://www.googletagmanager.com/gtag/js?id={measurement_id}", async_=True),
    ]
