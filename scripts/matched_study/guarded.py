import os, json, fcntl, time, hashlib
from pathlib import Path

os.umask(0o077)
import litellm

litellm.suppress_debug_info = True
litellm.disable_cache()
ROOT = Path(os.environ["STUDY_ROOT"]) if "STUDY_ROOT" in os.environ else Path.cwd()
A = "claude-haiku-5-5"
G = "gemini-2.5-flash-lite"
rates = {A: (0.10, 0.50, 10), G: (0.10, 0.40, 3)}


def paid(model, messages, **kw):
    tag = kw.pop("study_tag", None) or os.environ.get("TAG")
    if os.environ.get("ALLOW_BILLED_RUN") != "yes":
        raise RuntimeError("Paid calls disabled")
    pi, po, limit = rates[model]
    cap = kw.pop("max_tokens", None) or 1600
    size = (
        len(
            json.dumps(
                [messages, kw.get("tools")], ensure_ascii=False, default=str
            ).encode()
        )
        + 4000
    )
    if size > 99000 or cap > 4000:
        raise ValueError("size")
    keyname = "ANTHROPIC_API_KEY" if model == A else "GEMINI_API_KEY"
    key = os.environ[keyname]
    path = ROOT / "usage.jsonl"
    uid = time.time_ns()

    def record(cost, **info):
        with path.open("a+") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            f.seek(0)
            settled = {
                r["id"]: r["cost"] for r in map(json.loads, f) if r["model"] == model
            }
            if uid not in settled and sum(settled.values()) + cost > limit:
                raise SystemExit("budget")
            f.write(
                json.dumps(dict(id=uid, model=model, cost=cost, tag=tag, **info)) + "\n"
            )
            f.flush()
            os.fsync(f.fileno())

    reserve = (size * pi * 1.5 + cap * po) / 1e6
    record(reserve, status="reserved")
    kw.pop("temperature", None)
    kw.update(api_key=key, max_tokens=cap, num_retries=0, timeout=95, caching=False)
    if model == G:
        kw.update(temperature=0)
    res = litellm.completion(
        model=("anthropic/" if model == A else "gemini/") + model,
        messages=messages,
        **kw,
    )
    u = res.usage
    cost = (u.prompt_tokens * pi + u.completion_tokens * po) / 1e6
    record(
        cost,
        status="settled",
        tin=u.prompt_tokens,
        tout=u.completion_tokens,
        version=res.model,
    )
    if cost > reserve:
        raise SystemExit("unexpected cost")
    return res


def ask(model, prompt, tag, cap=450):
    file = ROOT / (
        hashlib.sha256(json.dumps([model, prompt, tag, cap]).encode()).hexdigest()
        + ".json"
    )
    if not file.exists():
        res = paid(
            model, [dict(role="user", content=prompt)], study_tag=tag, max_tokens=cap
        )
        file.write_text(
            json.dumps([tag, model, prompt, res.choices[0].message.content])
        )
    s = json.loads(file.read_text())[-1]
    return json.loads(s[s.index("{") : s.rindex("}") + 1])
