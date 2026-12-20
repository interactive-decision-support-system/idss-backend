"""Official retail test split, one trial, shared Claude user."""

from guarded import A, G, paid
from loguru import logger

logger.remove()
from tau2.domains.retail.environment import get_tasks
from tau2.utils import llm_utils as ll
from tau2.runner.batch import run_single_task
from tau2.data_model.simulation import TextRunConfig
import os, sys, json
from pathlib import Path
from tau2.evaluator import evaluator_nl_assertions as nl

original_generate = nl.generate


def decode_assertions(*args, **kwargs):
    message = original_generate(*args, **kwargs)
    raw = message.content.strip()
    if raw.startswith("```") and raw.endswith("```"):
        inner = raw.split("\n", 1)[1][:-3].strip()
        json.loads(inner)
        message.content = inner
    return message


nl.generate = decode_assertions
nl.DEFAULT_LLM_NL_ASSERTIONS = A
nl.DEFAULT_LLM_NL_ASSERTIONS_ARGS = {}


def bounded(model, messages, **kw):
    for attempt in range(2):
        res = paid(model, messages, **kw)
        msg = res.choices[0].message
        if msg.content or msg.tool_calls:
            return res
    raise ValueError("empty response twice")


ll.completion = bounded
ll.get_response_cost = lambda r: (
    (
        r.usage.prompt_tokens * 0.1
        + r.usage.completion_tokens * (0.5 if "claude" in r.model else 0.4)
    )
    / 1e6
)
tasks = get_tasks("test")
assert len(tasks) == 40
for i, t in enumerate(tasks[: int(sys.argv[1])]):
    if i % int(sys.argv[2]) != int(sys.argv[3]):
        continue
    for m in [G, A]:
        tag = "tau_" + m + "_" + str(t.id)
        file = Path(tag + ".json")
        if file.exists() and "error" not in json.loads(file.read_text()):
            continue
        file = Path("recovery_" + file.name)
        if (
            not file.exists()
            or json.loads(file.read_text()).get("error") != "JSONDecodeError"
        ):
            continue
        file = Path("format_" + file.name)
        if file.exists():
            continue
        os.environ["TAG"] = tag
        cfg = TextRunConfig(
            domain="retail",
            agent="llm_agent",
            llm_agent=m,
            llm_args_agent={},
            user="user_simulator",
            llm_user=A,
            llm_args_user={},
            max_steps=60,
            max_concurrency=1,
            num_trials=1,
            seed=20261218,
        )
        try:
            sim = run_single_task(cfg, t, seed=20261218 + i)
        except Exception as e:
            file.write_text(json.dumps({"error": type(e).__name__}))
            print(tag, type(e).__name__, flush=True)
            continue
        file.write_text(sim.model_dump_json())
        print(
            tag,
            sim.termination_reason,
            sim.reward_info.reward if sim.reward_info else None,
            flush=True,
        )
