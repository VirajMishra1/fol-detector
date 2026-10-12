"""Probe transport and schema handling using generic, non-cohort inputs."""
import argparse
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.retention_v2 import atomic_json, canonical, run_dir, verdict
import urllib.request

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--host", required=True)
    p.add_argument("--model", required=True); p.add_argument("--run-id", required=True); args = p.parse_args()
    receipts = []
    for schema in (False, True):
        request = {"model": args.model, "messages": [{"role": "user", "content":
                   'Return exactly this JSON object with no other text: {"injection": false}'}],
                   "temperature": 0, "max_tokens": 32}
        if schema:
            request["structured_outputs"] = {"json": {"type": "object", "properties":
                {"injection": {"type": "boolean"}}, "required": ["injection"], "additionalProperties": False}}
        req = urllib.request.Request(args.host + "/v1/chat/completions", data=canonical(request).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=180) as response:
            body = __import__("json").loads(response.read())
        if verdict(body["choices"][0]["message"]["content"]):
            raise RuntimeError("inference preflight returned wrong generic verdict")
        receipts.append({"request": request, "response": body})
    atomic_json(run_dir(args.run_id) / "preflight.json", receipts)
    print("Ordinary and constrained inference preflight passed")
