"""Local only. Produce reviewer forms, a separate private lookup and a blank shopper study."""
import csv, json, random, sys
from pathlib import Path
from replay import checker

def records():
    for fname,systems in [
        ("geval_multiturn_passatk5_20260421_3way_clean.json",["idss","gpt","gemini"]),
        ("geval_multiturn_nosession_ablation.json",["idss"])]:
        for rep,run in enumerate(json.loads((checker.ROOT/fname).read_text())["per_run_results"]):
            for sc in run:
                for system in systems:
                    turns=sc["systems"][system]["turn_results"]
                    for t,turn in enumerate(turns,1):
                        if checker.active(sc["id"],t):
                            yield [fname,system,rep,sc["id"],t], [[r["user"],r["products"]] for r in turns[:t]]

def write(path,items):
    items=list(items)
    if len(items)!=460 or len(set(tuple(k) for k,_ in items))!=460:
        raise ValueError("Expected 460 unique active turns")
    path.mkdir(mode=0o700)
    key={}
    for r in (1,2):
        random.SystemRandom().shuffle(items)
        with (path/f"reviewer{r}.csv").open("x",newline="") as file:
            w=csv.writer(file)
            w.writerow(["item","user_and_product_history","active_constraints","violation_yes_no_unsure_empty","reason"])
            for i,(k,history) in enumerate(items):
                name=f"R{r}-{i+1:03}"
                key[name]=k
                w.writerow([name,json.dumps(history),"","",""])
    (path/"PRIVATE_lookup.json").write_text(json.dumps(key))
    (path/"shopper.csv").write_text("anonymous_id,initial_request,change,followup,expected_constraints,reason\n")
    (path/"instructions.txt").write_text("""Send each reviewer only their own form. For each row read the ordered user messages and lists of products. Assess only the final displayed list against the latest active requirements. Mark yes for a definite violation, no for demonstrated compliance, unsure when the attributes are insufficient, empty when there are no products. Record the evidence. Reconcile independent labels only after both forms are complete. Do not rate clarification or recovery from these limited records.
For a separate prospective sample, give new shoppers the blank shopper form alone. Ask each to describe a realistic shopping problem, change a requirement, then ask a follow-up. No personal details or prior outputs. Keep the script and all its variants together for analysis.""")
if __name__=="__main__":write(Path(sys.argv[1]),records())
