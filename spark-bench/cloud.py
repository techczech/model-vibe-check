"""OpenAI, OpenRouter and Gemini text generation, with replayable raw attempts."""
from datetime import datetime, timezone
from decimal import Decimal
import json
import os
from pathlib import Path
from threading import Lock
from time import monotonic
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import uuid4

PROVIDERS = {
    "openai": ("https://api.openai.com/v1", "OPENAI_API_KEY"),
    "openrouter": ("https://openrouter.ai/api/v1", "OPENROUTER_API_KEY"),
    # Gemini through its OpenAI-compatible Chat Completions endpoint.
    "gemini": ("https://generativelanguage.googleapis.com/v1beta/openai", "GEMINI_API_KEY"),
}
MAX_OUTPUT = 16384


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def write_json(path, value):
    path = Path(path)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    temporary.replace(path)


def request_body(model, messages):
    body = {"model": model["tag"]}
    maximum = model.get("max_output_tokens", MAX_OUTPUT)
    if model.get("api", "chat") == "responses":
        body = dict(body, input=messages, max_output_tokens=maximum)
        if model["provider"] == "openai":
            body["store"] = False
        else:
            body["provider"] = {"allow_fallbacks": False}
        return body
    if model["provider"] == "openrouter":
        return dict(body, messages=messages, max_tokens=maximum, stream=False,
                    provider={"allow_fallbacks": False})
    return dict(body, messages=messages, max_completion_tokens=maximum, stream=False)


def unpack_response(api, response):
    usage = response.get("usage") or {}
    if api == "responses":
        parts = [part for item in response.get("output", []) if item.get("type") == "message"
                 for part in item.get("content", [])]
        answer = "".join(part["text"] for part in parts if part.get("type") == "output_text")
        thinking = ""
        reason = (response.get("incomplete_details") or {}).get("reason") or response.get("status")
        if reason == "max_output_tokens":
            reason = "length"
        prompt_tokens, generated = usage.get("input_tokens"), usage.get("output_tokens")
        details = usage.get("output_tokens_details") or {}
    else:
        choice = (response.get("choices") or [{}])[0]
        message = choice.get("message") or {}
        answer, thinking = message.get("content") or "", message.get("reasoning") or ""
        reason = choice.get("finish_reason")
        prompt_tokens, generated = usage.get("prompt_tokens"), usage.get("completion_tokens")
        details = usage.get("completion_tokens_details") or {}
        total = usage.get("total_tokens")
        # Gemini's compatible endpoint leaves billed thinking tokens out of completion_tokens.
        if (not details.get("reasoning_tokens") and None not in (total, prompt_tokens, generated)
                and total > prompt_tokens + generated):
            details = {"reasoning_tokens": total - prompt_tokens - generated}
            generated = total - prompt_tokens
    return dict(answer=answer, thinking=thinking, done_reason=reason,
                eval_count=generated, prompt_eval_count=prompt_tokens,
                usage=usage, reasoning_tokens=details.get("reasoning_tokens"))


def price(model, inputs, outputs):
    return (Decimal(str(model["input_usd_per_m"])) * inputs +
            Decimal(str(model["output_usd_per_m"])) * outputs) / 1_000_000


class BudgetExceeded(Exception):
    pass


class Budget:
    """Reserve each attempt before sending it. Interrupted requests retain their maximum."""
    def __init__(self, run_dir, limit):
        self.raw = Path(run_dir) / "raw"
        self.raw.mkdir(exist_ok=True)
        self.limit = Decimal(str(limit))
        self.lock = Lock()
        self.total = sum((Decimal(str(json.loads(path.read_text())["budget_usd"]))
                          for path in self.raw.glob("*.json")), Decimal(0))

    def start(self, stem, record, upper_bound):
        with self.lock:
            if self.total + upper_bound > self.limit:
                raise BudgetExceeded(f"Budget ceiling USD {self.limit}: {self.total:.4f} reserved, next call up to {upper_bound:.4f}")
            path = self.raw / f"{stem}__{uuid4().hex}.json"
            record["budget_usd"] = float(upper_bound)
            write_json(path, record)
            self.total += upper_bound
            return path

    def finish(self, path, record, upper_bound, charge):
        with self.lock:
            record["budget_usd"] = float(charge)
            write_json(path, record)
            self.total += charge - upper_bound


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def scrub(value, token):
    if isinstance(value, str):
        return value.replace(token, "[redacted]")
    if isinstance(value, list):
        return [scrub(item, token) for item in value]
    if isinstance(value, dict):
        return {scrub(key, token): scrub(item, token) for key, item in value.items()}
    return value


def cloud_turn(model, messages, budget, stem, timeout):
    provider = model["provider"]
    api = model.get("api", "chat")
    base, variable = PROVIDERS[provider]
    token = os.environ.get(variable)
    if not token:
        raise ValueError(f"Set {variable} through Bitwarden for {provider}.")
    body = request_body(model, messages)
    endpoint = base + ("/responses" if api == "responses" else "/chat/completions")
    record = dict(provider=provider, endpoint=endpoint, request=body, started_at=now())
    # UTF-8 bytes bound the text tokens, with extra room for message framing.
    input_bound = sum(len(m["content"].encode("utf-8")) + 32 for m in messages) + 128
    upper_bound = price(model, input_bound, model.get("max_output_tokens", MAX_OUTPUT))
    path = budget.start(stem, record, upper_bound)
    start = monotonic()
    charge = upper_bound
    response, status, error, request_id = None, None, None, None
    request = Request(endpoint, json.dumps(body, ensure_ascii=False).encode("utf-8"),
                      headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
    try:
        with build_opener(NoRedirect()).open(request, timeout=timeout) as result:
            status = result.status
            request_id = result.headers.get("x-request-id")
            response = scrub(json.load(result), token)
    except HTTPError as exc:
        status = exc.code
        request_id = exc.headers.get("x-request-id")
        error = f"HTTP {status}"
        if status not in (401, 403):
            try:
                response = scrub(json.load(exc), token)
            except (UnicodeError, ValueError):
                pass
        if status in (400, 401, 402, 403, 404, 422, 429):
            charge = Decimal(0)
    except (OSError, ValueError) as exc:
        error = type(exc).__name__ + ": " + scrub(str(exc), token)

    turn = unpack_response(api, response or {})
    cost = turn["usage"].get("cost", (response or {}).get("cost"))
    cost_source = "api" if cost is not None else None
    if cost is None and turn["prompt_eval_count"] is not None and turn["eval_count"] is not None:
        cost = float(price(model, turn["prompt_eval_count"], turn["eval_count"]))
        cost_source = "usage estimate at standard rates"
    if cost is not None:
        charge = Decimal(str(cost))
    reasoning = (response or {}).get("reasoning")
    reported_effort = reasoning.get("effort") if isinstance(reasoning, dict) else None
    effort = reported_effort or model.get("default_reasoning", "provider default")
    response_error = (response or {}).get("error")
    if response_error:
        detail = response_error.get("message") if isinstance(response_error, dict) else str(response_error)
        error = ": ".join(filter(None, (error, detail)))
    if not error and turn["done_reason"] in ("error", "failed", "cancelled"):
        error = "Provider ended generation with " + turn["done_reason"]
    turn.update(user=messages[-1]["content"], provider=provider, exact_model=(response or {}).get("model"),
                reasoning_effort=effort, api_reported_reasoning_effort=reported_effort,
                thinking_chars=len(turn["thinking"]), answer_chars=len(turn["answer"]),
                cost_usd=cost, cost_source=cost_source, date=record["started_at"],
                raw=str(path.relative_to(budget.raw.parent)), http_status=status, wall_s=round(monotonic() - start, 3))
    record.update(response=response, status=status, error=error, request_id=request_id,
                  ended_at=now(), wall_s=turn["wall_s"], cost_usd=cost, cost_source=cost_source)
    budget.finish(path, record, upper_bound, charge)
    return turn, error


def generate(model, item, run_id, budget, stem, timeout):
    messages, turns, error = [], [], None
    start, tick = now(), monotonic()
    for prompt in item["turns"]:
        messages.append({"role": "user", "content": prompt})
        try:
            turn, error = cloud_turn(model, messages, budget, stem, timeout)
        except (BudgetExceeded, ValueError) as exc:
            error = str(exc)
            break
        turns.append(turn)
        if error:
            break
        if not turn["answer"].strip() and item.get("creative"):
            break
        messages.append({"role": "assistant", "content": turn["answer"]})
    costs = [turn["cost_usd"] for turn in turns]
    return dict(run_id=run_id, model=model["tag"], provider=model["provider"], think="default",
                item=item["id"], options={"reasoning": "provider default (omitted from request)",
                                          "max_output_tokens": model.get("max_output_tokens", MAX_OUTPUT)},
                date=start, turns=turns, planned_turns=len(item["turns"]), error=error, wall_s=round(monotonic() - tick, 3),
                reasoning_effort=(turns[-1]["reasoning_effort"] if turns else model.get("default_reasoning")),
                exact_model=next((turn["exact_model"] for turn in reversed(turns) if turn["exact_model"]), None),
                cost_usd=round(sum(costs), 10) if costs and all(cost is not None for cost in costs) else None,
                truncated=any(turn["done_reason"] == "length" for turn in turns))
