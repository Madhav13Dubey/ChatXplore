"""JSON API for the React frontend. Analysis logic lives in preprocessor.py / helper.py (unchanged)."""
import base64
import hashlib
import io
import os
import threading
import time
from collections import OrderedDict
from concurrent.futures import Future

from starlette.applications import Starlette
from starlette.background import BackgroundTask
from starlette.concurrency import run_in_threadpool
from starlette.responses import JSONResponse
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

import helper
import preprocessor

WORDCLOUD_COLORMAPS = {"light": "ocean", "dark": "summer"}


class _Memo:
    """Tiny in-memory cache (size + time limited). Only lives in RAM; nothing is written to disk."""

    def __init__(self, size, ttl):
        self.size, self.ttl, self.items, self.lock = size, ttl, OrderedDict(), threading.Lock()

    def get(self, key, compute):
        now = time.monotonic()
        with self.lock:
            for k in [k for k, (t, _) in self.items.items() if now - t > self.ttl]:
                del self.items[k]
            if key in self.items:
                self.items.move_to_end(key)
                future, owner = self.items[key][1], False
            else:
                future, owner = Future(), True
                self.items[key] = (now, future)
                while len(self.items) > self.size:
                    self.items.popitem(last=False)
        if owner:  # others asking for the same key meanwhile wait for this result instead of repeating the work
            try:
                future.set_result(compute())
            except BaseException as exc:
                with self.lock:
                    if self.items.get(key, (0, None))[1] is future:
                        del self.items[key]
                future.set_exception(exc)
        return future.result()


# The same file is read by /api/users and then by every /api/analyze (one per person), so keep the parsed
# chat for a few minutes instead of re-parsing it each time.
_PARSED = _Memo(size=2, ttl=300)
_RESULTS = _Memo(size=8, ttl=300)


def _parse(raw: bytes):
    df = preprocessor.preprocess(raw.decode("utf-8"))
    users = sorted(u for u in df["user"].unique().tolist() if u != "group_notification")
    return df, ["Overall"] + users


def _load(raw: bytes):
    return _PARSED.get(hashlib.sha256(raw).hexdigest(), lambda: _parse(raw))


def _png_b64(wc, colormap):
    wc.background_color = None
    wc.mode = "RGBA"
    img = wc.recolor(colormap=colormap).to_image()
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def _analyze(raw: bytes, user: str):
    return _RESULTS.get((hashlib.sha256(raw).hexdigest(), user), lambda: _compute(raw, user))


def _compute(raw: bytes, user: str):
    df, users = _load(raw)
    if user not in users:
        user = "Overall"

    messages, words, media, links = helper.fetch_stats(user, df)
    monthly = helper.monthly_timeline(user, df)
    daily = helper.daily_timeline(user, df)
    busy_day = helper.week_activity_map(user, df)
    busy_month = helper.month_activity_map(user, df)
    heat = helper.activity_heatmap(user, df)
    common = helper.most_common_words(user, df)
    emojis = helper.emoji_helper(user, df)

    out = {
        "user": user,
        "users": users,
        "dateRange": [str(df["only_date"].min()), str(df["only_date"].max())],
        "stats": {"messages": int(messages), "words": int(words), "media": int(media), "links": int(links)},
        "monthly": [{"label": t, "value": int(v)} for t, v in zip(monthly["time"], monthly["message"])],
        "daily": [{"label": str(d), "value": int(v)} for d, v in zip(daily["only_date"], daily["message"])],
        "weekday": [{"label": str(k), "value": int(v)} for k, v in busy_day.items()],
        "month": [{"label": str(k), "value": int(v)} for k, v in busy_month.items()],
        "heatmap": {"rows": [str(r) for r in heat.index], "cols": [str(c) for c in heat.columns],
                    "values": [[int(v) for v in row] for row in heat.values]},
        "commonWords": [{"label": str(w), "value": int(c)} for w, c in zip(common[0], common[1])],
        "emoji": [{"label": str(e), "value": int(c)} for e, c in zip(emojis["Emoji"], emojis["Count"])],
        "contributors": None,
    }

    if user == "Overall":
        top, table = helper.most_bust_users(df)
        out["contributors"] = {
            "top": [{"label": str(k), "value": int(v)} for k, v in top.items()],
            "table": [{"name": str(r[0]), "percent": float(r[1])} for r in table.itertuples(index=False)],
        }

    wc = helper.create_wordcloud(user, df)
    out["wordcloud"] = {mode: _png_b64(wc, cmap) for mode, cmap in WORDCLOUD_COLORMAPS.items()}
    return out


async def _read(request):
    form = await request.form()
    upload = form.get("file")
    if upload is None:
        raise ValueError("No file uploaded")
    return await upload.read(), str(form.get("user") or "Overall")


async def health(request):
    return JSONResponse({"ok": True})


async def users(request):
    try:
        raw, _ = await _read(request)
        df, names = await run_in_threadpool(_load, raw)
        # start the default analysis right away, so it is ready (or well underway) when the user asks for it
        return JSONResponse({"users": names, "dateRange": [str(df["only_date"].min()), str(df["only_date"].max())]},
                            background=BackgroundTask(_analyze, raw, "Overall"))
    except Exception as exc:  # unreadable or unsupported export format
        return JSONResponse({"error": f"Could not read this chat file: {exc}"}, status_code=400)


async def analyze(request):
    try:
        raw, user = await _read(request)
        return JSONResponse(await run_in_threadpool(_analyze, raw, user))
    except Exception as exc:
        return JSONResponse({"error": f"Could not analyze this chat file: {exc}"}, status_code=400)


routes = [Route("/api/health", health), Route("/api/users", users, methods=["POST"]), Route("/api/analyze", analyze, methods=["POST"])]

# After `npm run build` the same server also serves the React app on one port.
DIST = os.path.join(os.path.dirname(__file__), "frontend", "dist")
if os.path.isdir(DIST):
    routes.append(Mount("/", app=StaticFiles(directory=DIST, html=True)))

app = Starlette(routes=routes)
