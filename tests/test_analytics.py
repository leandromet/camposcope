"""The statistics tag never gets the property's code or place (analytics.py)."""

from __future__ import annotations

import json
import shutil
import subprocess

import pytest

from camposcope.analytics import PRIVATE_PARAMS, head_components, tag_script
from camposcope.components.place_link import PARAMS

NODE = shutil.which("node")

_HARNESS = """
const sent = [];
global.window = global;
global.location = {href: 'https://x.example/?car=CODE1&lat=-1.5&lon=-2.5&lang=pt'};
global.document = {referrer: 'https://x.example/?pid=CODE2&lang=en'};
Object.defineProperty(global, 'navigator', {value: {sendBeacon: (u, d) => sent.push(u, d)}, configurable: true});
global.XMLHttpRequest = function () {};
XMLHttpRequest.prototype.open = function (m, u) { sent.push(u); };
XMLHttpRequest.prototype.send = function (d) { sent.push(d); };
global.HTMLImageElement = function () {};
Object.defineProperty(HTMLImageElement.prototype, 'src',
  {configurable: true, get() { return ''; }, set(u) { sent.push(u); }});
global.fetch = (u, o) => { sent.push(String(u), o && o.body); };
SCRIPT
const dl = encodeURIComponent(location.href), twice = encodeURIComponent('https://y.example/?u=' + dl);
const hit = 'https://region1.google-analytics.com/g/collect?v=2&dl=' + dl + '&dr=' + twice;
const body = 'en=page_view&dl=' + dl + '\\r\\nen=click&ep.link_url=' + dl;
fetch(hit, {method: 'POST', body});
navigator.sendBeacon(hit, body);
const x = new XMLHttpRequest(); x.open('POST', hit); x.send(body);
new HTMLImageElement().src = hit;
const google = sent.splice(0);
fetch('https://tiles.example/?lat=1&lon=2');
console.log(JSON.stringify({google, other: sent, config: Array.from(dataLayer[1])}));
"""


def test_every_property_parameter_of_the_link_format_is_private():
    assert set(PRIVATE_PARAMS) <= set(PARAMS) and {"car", "pid", "lat", "lon"} <= set(PRIVATE_PARAMS)


def test_no_tag_without_an_id():
    assert head_components("") == [] and len(head_components("G-TEST")) == 2


@pytest.mark.skipif(not NODE, reason="needs node")
def test_whatever_the_tag_sends_leaves_without_the_property():
    out = subprocess.run([NODE, "-e", _HARNESS.replace("SCRIPT", tag_script("G-TEST"))],
                         capture_output=True, text=True, check=True, timeout=30).stdout
    got = json.loads(out)
    assert len(got["google"]) == 7                      # four ways out, three with a body
    text = json.dumps([got["google"], got["config"]])
    for secret in ("CODE1", "CODE2", "1.5", "2.5"):
        assert secret not in text, secret
    assert "lang%3Dpt" in text and "page_view" in text  # the rest is untouched
    assert got["other"][0] == "https://tiles.example/?lat=1&lon=2"
    assert got["config"][1] == "G-TEST"
