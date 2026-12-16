"""Run two fresh full reads through the running application's normal queue."""

import argparse
import http.client
import json
import time

from modbus import RTU_OVER_TCP


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", default=8791, type=int)
    parser.add_argument("--expect-mode", choices=["demo", "proxy", RTU_OVER_TCP], required=True)
    parser.add_argument("--runs", type=int, default=2)
    args = parser.parse_args()
    if not 2 <= args.runs <= 1000:
        parser.error("--runs must be between 2 and 1000")

    def api(path, post=False):
        conn = http.client.HTTPConnection("127.0.0.1", args.port, timeout=10)
        try:
            conn.request(
                "POST" if post else "GET",
                path,
                body=b"{}" if post else None,
                headers={"Content-Type": "application/json"} if post else {},
            )
            response = conn.getresponse()
            result = json.load(response)
            if response.status >= 400:
                raise RuntimeError(result)
            return result
        finally:
            conn.close()

    for n in range(1, args.runs + 1):
        state = api("/api/state")
        if state["mode"] != args.expect_mode:
            parser.exit(
                2, "Selected application profile does not match --expect-mode.\n"
            )
        job_id = api("/api/read", True)["id"]
        while True:
            job = api("/api/jobs/" + job_id)
            if job["status"] not in ("queued", "running"):
                break
            time.sleep(0.1)
        print(
            json.dumps(
                {
                    "run": n,
                    "id": job_id,
                    "status": job["status"],
                    "points": job["done"],
                    "expected": job["total"],
                    "metrics": job["metrics"],
                    "log": job["log"],
                    "error": job.get("error"),
                },
                ensure_ascii=False,
            ),
            flush=True,
        )
        if (
            job["status"] != "done"
            or job["done"] != job["total"]
            or not job["metrics"]["requests"]
        ):
            raise SystemExit(1)


if __name__ == "__main__":
    main()
