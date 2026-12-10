import asyncio
import base64
import io
import json
import logging
import os
import re
import sys
import uuid
from pathlib import Path

from dotenv import load_dotenv
from fastapi import APIRouter, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel
from starlette.middleware.cors import CORSMiddleware

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / ".env")
sys.path.insert(0, str(ROOT_DIR / "engine"))

from logo_engine import ATTR_INFO, GENERAL, INDUSTRIES, PARAMS, LogoEngine, LogoInputError, prepare_image  # noqa: E402
from emergentintegrations.llm.chat import ImageContent, LlmChat, UserMessage  # noqa: E402

DATA = ROOT_DIR / "data"
engine = LogoEngine(str(DATA / "model_config.json"), str(DATA / "reference_brands.csv"))
MAX_BYTES = 10 * 1024 * 1024
ALLOWED_EXT = (".png", ".jpg", ".jpeg", ".webp", ".svg")
LLM_MODEL = ("anthropic", "claude-sonnet-4-6")
CUE_KEYS = ["gold_or_metallic", "serif_lettering", "script_lettering", "picture_or_mascot",
            "black_and_white_only", "badge_or_seal", "founding_year"]
HOLI_MAP = {"approachable": "approachability", "premium": "premiumness", "exciting": "excitement"}
logger = logging.getLogger("logolens")
logging.basicConfig(level=logging.INFO)

app = FastAPI(title="LogoLens API", version="1.0")
api = APIRouter(prefix="/api")

PARAM_TEXT = {
    "approachability": "Friendly, warm and easy to relate to. Opposite: cold, distant, formal.",
    "premiumness": "Luxurious, upscale, high-end. Opposite: basic, budget, everyday.",
    "excitement": "Energetic, bold, lively, youthful. Opposite: calm, quiet, subdued.",
}


@api.get("/meta")
def meta():
    cfg = engine.cfg
    return dict(industries=INDUSTRIES + [GENERAL], parameters=PARAM_TEXT,
                attributes={k: dict(label=v[0], scale=v[1]) for k, v in ATTR_INFO.items()},
                drivers=cfg["drivers"], human_validation=cfg["human_validation"],
                classmate_check=cfg["classmate_check"], wave2_validation=cfg["wave2_validation"],
                survey_evidence=cfg["survey_evidence"],
                attribute_percentiles={i: cfg["industries"][i]["attribute_percentiles"] for i in INDUSTRIES},
                pooled_attribute_percentiles=cfg["pooled_attribute_percentiles"])


async def _read(upload: UploadFile) -> bytes:
    data = await upload.read()
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "File is larger than 10 MB.")
    name = (upload.filename or "").lower()
    ctype = (upload.content_type or "").lower()
    if not (name.endswith(ALLOWED_EXT) or ctype.startswith("image/")):
        raise HTTPException(422, "That file doesn't look like an image. Try PNG, JPG, WEBP or SVG.")
    return data


def _llm(session: str, system: str, temperature: float) -> LlmChat:
    return (LlmChat(api_key=os.environ["EMERGENT_LLM_KEY"], session_id=f"{session}-{uuid.uuid4()}", system_message=system)
            .with_model(*LLM_MODEL).with_params(temperature=temperature))


LLM_SLOTS = asyncio.Semaphore(int(os.environ.get("LLM_MAX_CONCURRENCY", "2")))


async def _ask(chat: LlmChat, msg: UserMessage, timeout: float):
    # the Universal Key allows only a few parallel requests, so calls queue here and retry on 429
    for attempt in range(3):
        async with LLM_SLOTS:
            try:
                return await asyncio.wait_for(chat.send_message(msg), timeout=timeout)
            except Exception as e:
                if "429" not in str(e) and "concurrent" not in str(e).lower() or attempt == 2:
                    raise
        await asyncio.sleep(1.5 * (attempt + 1))


DESC_PROMPT = """You are rating a brand logo for an academic study on logo design.

Rate the logo's DESCRIPTIVENESS on a 1-7 scale:
1 = completely abstract: an abstract mark or a plain wordmark that gives no visual hint of the product or category
4 = partly descriptive: some element hints at the category (e.g. a leaf for a natural brand, a drop for a drinks brand)
7 = clearly descriptive: the logo directly shows the product or what the business does

Industry of the brand: {industry}
{brand_line}
Judge only what is visible in the logo image. Text that literally names the product type
(e.g. the word "Coffee") counts as partly descriptive (3-4).

Reply with JSON only: {{"descriptiveness": <integer 1-7>, "reason": "<max 20 words>"}}"""

NARRATIVE_PROMPT = """You are a brand-design analyst writing a short, plain-English summary of a logo analysis for a
marketing audience. Use ONLY the numbers in the JSON below; do not invent any new numbers, brands
or claims. Scores are on a 1-7 scale and are model estimates.

Write 120-180 words in markdown with three short parts:
1. "Overall read": one or two sentences on how the logo is likely to come across, naming the
   strongest and weakest of approachability / premiumness / excitement and the industry benchmark.
2. "What drives it": the two or three biggest drivers (from scores.*.contributions), in everyday
   design language (e.g. "the rounded shapes", "the bright orange").
3. "If you want to shift it": summarise the top suggestions, and mention any trade-off listed in
   side_effects.

Rules: mention that the Excitement score is experimental if you discuss it. Be specific and
neutral, no hype, no emojis. Use the holistic scores as the headline and mention any design cues spotted.
Brand name (may be empty): {brand_name}

JSON:
{result_json}"""


HOLISTIC_PROMPT = """You are taking part in an academic study of how brand logos are perceived.
Look only at the logo image. Go with your first impression of how an urban Indian
adult would see it. Judge how the LOGO looks, not how you feel about the company,
its products or its prices.

Industry of the brand: {industry}

Rate the logo from 1 (not at all) to 7 (very much) on:
- APPROACHABLE: friendly, warm and easy to relate to (opposite: cold, distant or formal)
- PREMIUM: luxurious, upscale and prestigious, worth paying extra for (opposite: basic, budget or everyday)
- EXCITING: energetic, bold and lively (opposite: calm, quiet or subdued)
A logo can be high on one and low on another, so judge each on its own.

Also list which of these cues are clearly visible (true/false):
gold_or_metallic, serif_lettering, script_lettering, picture_or_mascot,
black_and_white_only, badge_or_seal, founding_year

Reply with JSON only:
{{"approachable": <1-7>, "premium": <1-7>, "exciting": <1-7>,
 "cues": {{"gold_or_metallic": bool, "serif_lettering": bool, "script_lettering": bool,
          "picture_or_mascot": bool, "black_and_white_only": bool, "badge_or_seal": bool,
          "founding_year": bool}},
 "reason": "<max 25 words>"}}"""


async def _holistic_once(b64: str, industry: str):
    try:
        chat = _llm("holi", "You rate logos for an academic study and reply with JSON only.", 0)
        msg = UserMessage(text=HOLISTIC_PROMPT.format(industry=industry), file_contents=[ImageContent(image_base64=b64)])
        reply = await _ask(chat, msg, 25)
        obj = json.loads(re.search(r"\{.*\}", str(reply), re.S).group(0))
        scores = {p: float(obj[k]) for k, p in HOLI_MAP.items()}
        if not all(1 <= v <= 7 for v in scores.values()):
            return None
        cues = obj.get("cues") or {}
        return dict(scores=scores, cues={c: bool(cues.get(c)) for c in CUE_KEYS}, reason=str(obj.get("reason") or "")[:250])
    except Exception as e:
        logger.warning("holistic LLM call failed: %s", type(e).__name__)
        return None


async def rate_logo_holistic(b64: str, industry: str):
    runs = [r for r in await asyncio.gather(*[_holistic_once(b64, industry) for _ in range(3)]) if r]
    if len(runs) < 2:
        return None
    return dict(
        available=True,
        scores={p: round(sum(r["scores"][p] for r in runs) / len(runs), 1) for p in PARAMS},
        cues={c: sum(r["cues"][c] for r in runs) >= 2 for c in CUE_KEYS},
        reason=next((r["reason"] for r in runs if r["reason"]), ""),
        n_calls=len(runs),
    )


def _attach_holistic(res: dict, holistic):
    if holistic and holistic.get("available"):
        h = dict(holistic, cues={**{c: bool(holistic["cues"].get(c)) for c in CUE_KEYS}})
        h["cues"]["warm_main_colour"] = res["attributes"]["warm_hue"] >= 0.6
        res["holistic"] = h
    else:
        res["holistic"] = dict(available=False, scores=None, cues={"warm_main_colour": res["attributes"]["warm_hue"] >= 0.6}, reason=None)
    return res


def _png_b64(data: bytes, filename: str) -> str:
    im = prepare_image(data, filename)
    im.thumbnail((768, 768))
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return base64.b64encode(buf.getvalue()).decode()


async def rate_descriptiveness_with_llm(b64: str, industry: str, brand_name: str | None):
    try:
        brand_line = f"Brand name (for context only, do not judge the name's meaning): {brand_name}\n" if brand_name else ""
        chat = _llm("desc", "You rate logos and reply with JSON only.", 0)
        msg = UserMessage(text=DESC_PROMPT.format(industry=industry, brand_line=brand_line),
                          file_contents=[ImageContent(image_base64=b64)])
        reply = await _ask(chat, msg, 15)
        m = re.search(r"\{.*\}", str(reply), re.S)
        obj = json.loads(m.group(0)) if m else {}
        val = float(obj.get("descriptiveness"))
        if not 1 <= val <= 7:
            return None, None
        return val, str(obj.get("reason") or "")[:200]
    except Exception as e:
        logger.warning("descriptiveness LLM failed: %s", type(e).__name__)
        return None, None


async def write_narrative_with_llm(result: dict, brand_name: str | None):
    try:
        chat = _llm("narr", "You write concise, neutral brand-design summaries.", 0.3)
        text = NARRATIVE_PROMPT.format(brand_name=brand_name or "", result_json=json.dumps(result, default=str))
        reply = await _ask(chat, UserMessage(text=text), 20)
        return str(reply).strip() or None
    except Exception as e:
        logger.warning("narrative LLM failed: %s", type(e).__name__)
        return None


def _parse_targets(targets: str | None):
    if not targets:
        return None
    try:
        t = json.loads(targets)
    except json.JSONDecodeError:
        raise HTTPException(422, "Targets must be valid JSON.")
    t = {k: v for k, v in t.items() if k in PARAMS and v in ("increase", "decrease", "keep")}
    return t if any(v != "keep" for v in t.values()) else None


@api.post("/analyse")
async def analyse(file: UploadFile = File(...), industry: str = Form(...),
                  descriptiveness: float | None = Form(None), descriptiveness_origin: str | None = Form(None),
                  descriptiveness_reason: str | None = Form(None), targets: str | None = Form(None),
                  brand_name: str | None = Form(None), reuse_holistic: str | None = Form(None)):
    data = await _read(file)
    if industry not in INDUSTRIES and industry != GENERAL:
        raise HTTPException(422, f"Unknown industry '{industry}'.")
    target = _parse_targets(targets)
    try:
        b64 = await run_in_threadpool(_png_b64, data, file.filename or "")
    except LogoInputError as e:
        raise HTTPException(422, str(e))
    reason = None
    holistic = None
    if reuse_holistic:
        try:
            holistic = json.loads(reuse_holistic)
        except json.JSONDecodeError:
            holistic = None
    holi_task = None if holistic else asyncio.create_task(rate_logo_holistic(b64, industry))
    if descriptiveness is not None:
        if not 1 <= descriptiveness <= 7:
            raise HTTPException(422, "Descriptiveness must be between 1 and 7.")
        origin = "ai" if descriptiveness_origin == "ai" else "user"
        reason = descriptiveness_reason if origin == "ai" else None
    else:
        descriptiveness, reason = await rate_descriptiveness_with_llm(b64, industry, brand_name)
        origin = "ai" if descriptiveness is not None else "default"
    try:
        res = await run_in_threadpool(engine.analyse, data, industry, descriptiveness, file.filename or "", target)
    except LogoInputError as e:
        if holi_task:
            holi_task.cancel()
        raise HTTPException(422, str(e))
    if holi_task:
        holistic = await holi_task
    _attach_holistic(res, holistic)
    res["descriptiveness_origin"] = origin
    res["descriptiveness_reason"] = reason
    res["narrative"] = None
    return res


class NarrativeIn(BaseModel):
    result: dict
    brand_name: str | None = None


@api.post("/narrative")
async def narrative(body: NarrativeIn):
    return {"narrative": await write_narrative_with_llm(body.result, body.brand_name)}


@api.post("/compare")
async def compare(file_a: UploadFile = File(...), file_b: UploadFile = File(...), industry: str = Form(...)):
    da, db_ = await _read(file_a), await _read(file_b)
    try:
        a = await run_in_threadpool(engine.analyse, da, industry, None, file_a.filename or "")
        b = await run_in_threadpool(engine.analyse, db_, industry, None, file_b.filename or "")
        ba = await run_in_threadpool(_png_b64, da, file_a.filename or "")
        bb = await run_in_threadpool(_png_b64, db_, file_b.filename or "")
    except LogoInputError as e:
        raise HTTPException(422, str(e))
    ha, hb = await asyncio.gather(rate_logo_holistic(ba, industry), rate_logo_holistic(bb, industry))
    _attach_holistic(a, ha)
    _attach_holistic(b, hb)
    use_h = a["holistic"]["available"] and b["holistic"]["available"]
    verdict = {}
    for p in PARAMS:
        sa = a["holistic"]["scores"][p] if use_h else a["scores"][p]["score"]
        sb = b["holistic"]["scores"][p] if use_h else b["scores"][p]["score"]
        gap = round(sa - sb, 2)
        verdict[p] = dict(winner="A" if gap > 0.25 else "B" if gap < -0.25 else "About equal", gap=gap,
                          confidence=a["scores"][p]["confidence"])
    return dict(logo_a=a, logo_b=b, verdict=verdict, basis="holistic" if use_h else "design")


app.include_router(api)
app.add_middleware(CORSMiddleware, allow_credentials=True,
                   allow_origins=os.environ.get("CORS_ORIGINS", "*").split(","), allow_methods=["*"], allow_headers=["*"])
