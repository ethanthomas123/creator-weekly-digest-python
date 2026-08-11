import json
import hashlib
import os
import time
import urllib.error
import urllib.request


BASE_URL = "https://api.infrai.cc"
DIGEST_QUEUE = "weekly-digest"


class InfraiError(RuntimeError):
    pass


def request(path, method="POST", payload=None, attempts=4):
    key = os.environ["INFRAI_API_KEY"]
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    if body is not None:
        identity = hashlib.sha256(path.encode("utf-8") + body).hexdigest()
        headers["Idempotency-Key"] = identity
    for attempt in range(attempts):
        request_obj = urllib.request.Request(
            f"{BASE_URL}{path}", data=body, headers=headers, method=method
        )
        try:
            with urllib.request.urlopen(request_obj, timeout=30) as response:
                result = json.loads(response.read().decode("utf-8"))
            if not result.get("ok"):
                raise InfraiError(str(result.get("error") or "request failed"))
            return result.get("data") or {}
        except urllib.error.HTTPError as error:
            if error.code != 429 or attempt == attempts - 1:
                raise InfraiError(f"HTTP {error.code}") from error
            retry_after = error.headers.get("Retry-After")
            delay = float(retry_after) if retry_after else 2**attempt
            time.sleep(delay)
    raise InfraiError("request failed")


def create_digest_schedule(task_url):
    return request("/v1/cron/create", payload={"cron_expr": "0 9 * * 1", "task": task_url})


def publish_digest(payload):
    return request(
        "/v1/queue/publish",
        payload={"queue": DIGEST_QUEUE, "payload": payload},
    )


def consume_digests(max_messages=10, visibility_timeout=60):
    return request(
        "/v1/queue/consume",
        payload={
            "queue": DIGEST_QUEUE,
            "max_messages": max_messages,
            "visibility_timeout": visibility_timeout,
        },
    )


def ack_digest(message_id):
    return request(
        "/v1/queue/ack",
        payload={"queue": DIGEST_QUEUE, "message_id": message_id},
    )
