"""Exercises demo (latincy-learn): interactive drills from a passage.

Follows the drill viewer that ``latincy-build-site`` writes for each text: the
passage's exercise bank is inlined in the page and latincy-learn's own drill
engine (``drill_engine.js`` + ``drill.css``, package data, served from the
installed package, never vendored) mounts it, showing a random round of cards
with a type filter and a Skip button.

Same shape as the vocab demo: one inference on the SHARED lg model, then
latincy-lexicon's ``whitakers_words`` pipe (main._get_vocab_pipe, built lazily)
applied post-hoc for glosses, then ``exercises_from_doc``. latincy-learn's own
lexicon adapter (inflection, principal parts) loads on the first request that
needs it: about 125 MB more resident, measured locally, paid only by visitors
to this page.
"""
from __future__ import annotations

import html
import json
from functools import lru_cache
from importlib.resources import files
from urllib.parse import quote

from fastapi import APIRouter, Query
from fastapi.responses import HTMLResponse, Response

from . import main as m

router = APIRouter()

ROUTE = "/exercises"
DEFAULT_TEXT = m.SAMPLE_PASSAGES["Ritchie, Perseus"]   # the README's example passage
COUNT_PER_TYPE = 4   # the engine draws random rounds of 10 from the whole bank


def _site_types() -> list[str]:
    """The types ``latincy-build-site`` puts on a text page (latincy-learn pinned ==0.1.0)."""
    from latincy_learn.site import _SITE_TYPES

    return list(_SITE_TYPES)


def bank(text: str) -> dict:
    """The passage's exercise bank, in the shape the drill engine reads.

    Seeded from the text so the page and its JSON download hold the same cards;
    generation runs under the inference lock because the seed is ``random``'s
    global state.
    """
    from latincy_learn.docs import exercises_from_doc

    ww = m._get_vocab_pipe()
    capped = m._cap(text)   # tokenize+truncate before taking the inference lock
    with m._lock:
        doc = m._nlp(capped)
        doc = ww.get_pipe("whitakers_words")(doc)
        drills = exercises_from_doc(doc, types=_site_types(), count_per_type=COUNT_PER_TYPE,
                                    seed=capped)
    return drills.to_bank()


def _json_for_script(obj) -> str:
    """JSON safe to inline in a <script> element."""
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def form(text: str) -> str:
    return m.input_form(ROUTE, text, button="Make exercises")


def result(text: str) -> tuple[str, str]:
    """``(left, right)``: the summary, download and credit under the form; the drills beside it."""
    b = bank(text)
    exercises = b["exercises"]
    if not exercises:
        return ('<h2 class="summary" id="results" tabindex="-1">No exercises could be made from this '
                f'passage.<a href="{ROUTE}" class="clear">Clear</a></h2>'), ""
    n_types = len({e["type"] for e in exercises})
    downloads = (f'<div class="downloads"><span class="dllabel">Download:</span>'
                 f'<a href="{ROUTE}.json?text={quote(text)}" class="clear" download>Bank (JSON)</a></div>')
    # <<PJB: review>>
    note = ('<p class="uonly">Exercises and drill engine from '
            '<a href="https://github.com/latincy/latincy-learn"><code>latincy-learn</code></a>; '
            'answers are read from the model’s annotations. '
            'Probabilistic output — verify before classroom use.</p>')
    # Markup follows latincy-learn's drill_template.html, with the bar moved under
    # the slot so the card's top lines up with the text box beside it.
    drills = f"""
    <div id="slot" lang="la"></div>
    <div class="bar latincy-drills-bar">
      <button id="skip" class="ghost" type="button">Skip →</button>
      <label class="visually-hidden" for="filter">Exercise type</label>
      <select id="filter" class="vfilter"><option value="">all types</option></select>
      <span class="progress" id="progress"></span>
    </div>
    <script src="{ROUTE}/drill_engine.js?v={m.LEARN_VERSION}"></script>
    <script>
    LatincyDrills.mount(document.getElementById("slot"), {_json_for_script(exercises)}, {{
      progressEl: document.getElementById("progress"),
      filterEl: document.getElementById("filter"),
      skipEl: document.getElementById("skip"),
      schedule: false,
    }});
    </script>"""
    summary = (f'<h2 class="summary" id="results" tabindex="-1">{len(exercises)} exercises of '
               f'{n_types} types from this passage.<a href="{ROUTE}" class="clear">Clear</a></h2>')
    return summary + downloads + note, drills


# <<PJB: review>>
INTRO = ('Make interactive exercises from a passage: cloze, parsing, principal parts, '
         'vocabulary matching, sentence tiles and more, shown in random rounds. '
         'Filter by type, or skip a card.')


# PJB's wording (2026-12-23).
NOTICE = ('<code>latincy-learn</code> is a beta release. Please report errors and other feedback to '
          '<a href="mailto:patrick@diyclassics.org">patrick@diyclassics.org</a>.')


def _page(text: str | None) -> str:
    """Two panels, so the drills never push the passage out of view: the form
    (sticky) on the left, the drill card on the right. The first visit drills
    the sample passage, so the right panel is never empty."""
    head = f'<link rel="stylesheet" href="{ROUTE}/drill.css?v={m.LEARN_VERSION}">'
    text = m._clean(text) or DEFAULT_TEXT
    left, right = result(text)
    body = (f'{head}<div class="split"><div class="split-left">{form(text)}{left}</div>'
            f'<div class="split-right">{right}</div></div>')
    return m.layout(ROUTE, INTRO, body, wide=True, notice=NOTICE)


@router.get(ROUTE, response_class=HTMLResponse)
def exercises(text: str = Query(None)):
    return _page(text)


@router.get(ROUTE + ".json")
def exercises_download(text: str = Query(None)):
    """The passage's bank as JSON: the file latincy-learn's drill engine and site builder read."""
    text = m._clean(text) or DEFAULT_TEXT
    return Response(
        content=json.dumps(bank(text), indent=2, ensure_ascii=False),
        media_type="application/json; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="latincy-exercises.json"'},
    )


@lru_cache(maxsize=None)
def _asset(name: str) -> str:
    return files("latincy_learn").joinpath("templates", name).read_text(encoding="utf-8")


ASSETS = {"drill_engine.js": "text/javascript", "drill.css": "text/css"}


@router.get(ROUTE + "/{name}")
def asset(name: str):
    """latincy-learn's drill engine and its styles, read from the installed package."""
    media = ASSETS.get(name)
    if media is None:
        return Response("Not found", status_code=404, media_type="text/plain")
    return Response(_asset(name), media_type=f"{media}; charset=utf-8",
                    headers={"Cache-Control": "public, max-age=86400"})
