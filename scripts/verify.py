"""llm-gateway 每日自检。用法：python scripts/verify.py [--base URL] [--hb 2]

任何时候跑，结果只有三种：
  OK   = 通过了
  TODO = 还没做到这一关（按计划是第几天的事），不是失败
  FAIL = 该做但没通过
"""

import argparse
import sys
import time

import httpx

FAILS, TODOS, OKS = [], [], []


def ok(name, extra=""):
    OKS.append(name)
    print(f"  [OK]   {name}{'  ' + extra if extra else ''}")


def todo(name, when):
    TODOS.append(name)
    print(f"  [TODO] {name}   -> 计划在 {when} 做")


def bad(name, expect, actual):
    FAILS.append(name)
    print(f"  [FAIL] {name}")
    print(f"         期望: {expect}")
    print(f"         实际: {actual}")


def jbody(r):
    try:
        return r.json()
    except Exception:
        return {"<非JSON>": r.text[:200]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8000")
    ap.add_argument("--hb", type=int, default=2, help="心跳间隔秒数，跟 app/main.py 里的 HB 一致")
    a = ap.parse_args()
    B = a.base.rstrip("/")

    print(f"\n=== 关卡1：服务能起来，三个接口能回话  ({B}) ===")
    try:
        r = httpx.get(B + "/health", timeout=30)
    except Exception as e:
        bad("/health 能连上", "200", f"{type(e).__name__}: {e}")
        summary()
        return

    if r.status_code != 200:
        bad("/health 状态码", "200", r.status_code)
    else:
        ok("/health 状态码 200")

    h = jbody(r)
    if "data" in h and isinstance(h.get("data"), dict) and "status" in h["data"]:
        if h["data"]["status"] in ("ok", "degraded", "unavailable"):
            ok("/health 的 data.status 取值合法（三个值之一）", h["data"]["status"])
        else:
            bad("/health 的 data.status 取值", "ok/degraded/unavailable", h["data"]["status"])
    elif "ok" in h:
        todo("/health 用 data.status（现在还是 {ok: 模型名}）", "12.10")
    else:
        bad("/health 响应形状", "含 data.status", h)

    r = httpx.get(B + "/version", timeout=30)
    ok("/version 能回话") if r.status_code == 200 else bad("/version", "200", r.status_code)

    print("\n=== 关卡2：统一信封 {code,message,data,requestId} + X-Request-Id ===")
    keys = {"code", "message", "data", "requestId"}
    for payload in [
        {"messages": [{"role": "user", "content": "说三个字"}]},
        {"messages": [{"role": "user", "content": ""}]},
    ]:
        r = httpx.post(B + "/chat", json=payload, timeout=120)
        b = jbody(r)
        if keys <= set(b.keys()):
            ok(f"/chat ({r.status_code}) 是信封格式")
        else:
            todo("/chat 是信封格式（现在是 FastAPI 默认形状）", "12.11")
            break

    r = httpx.post(B + "/chat", json={"messages": [{"role": "user", "content": "说三个字"}]}, timeout=120)
    rid_header = r.headers.get("x-request-id")
    rid_body = jbody(r).get("requestId")
    if rid_header:
        if rid_header == rid_body:
            ok("响应头 X-Request-Id 与 body.requestId 一致", rid_header)
        else:
            bad("响应头与 body 的 requestId 一致", rid_header, rid_body)
    else:
        todo("响应头 X-Request-Id", "12.11")

    print("\n=== 关卡3：校验真的在拦（422）===")
    cases = [
        ("5001 字", {"messages": [{"role": "user", "content": "字" * 5001}]}, "string_too_long"),
        ("空 content", {"messages": [{"role": "user", "content": ""}]}, "string_too_short"),
        ("30 条消息", {"messages": [{"role": "user", "content": "hi"}] * 30}, "too_long"),
        ("role 拼错", {"messages": [{"role": "assitant", "content": "hi"}]}, "literal_error"),
    ]
    for name, body, reason in cases:
        r = httpx.post(B + "/chat", json=body, timeout=120)
        b = jbody(r)
        got = b.get("data", {}).get("reason") if isinstance(b.get("data"), dict) else None
        if r.status_code != 422:
            bad(f"{name} 应被拦", "422", r.status_code)
        elif got is None:
            todo(f"{name} 拦住了，但 detail 里没有可读的 reason", "12.11")
        elif got == reason:
            ok(f"{name} -> 422 {reason}", b["data"].get("field", ""))
        else:
            bad(f"{name} 的 reason", reason, got)

    print("\n=== 关卡4：流式真的是一帧一帧来的 ===")
    t0 = time.perf_counter()
    first_delta, frames, heartbeats, got_done, err = None, 0, 0, False, None
    try:
        with httpx.stream(
            "POST", B + "/chat/stream",
            json={"messages": [{"role": "user", "content": "用200字介绍什么是反向代理"}]},
            timeout=120,
        ) as r:
            ct = r.headers.get("content-type", "")
            if "text/event-stream" not in ct:
                bad("Content-Type 是 text/event-stream", "text/event-stream; charset=utf-8", ct)
            else:
                ok("Content-Type 是 text/event-stream", ct)
            if r.headers.get("x-accel-buffering") == "no":
                ok("响应头带 X-Accel-Buffering: no")
            else:
                todo("响应头带 X-Accel-Buffering: no", "12.13/12.14")
            for line in r.iter_lines():
                if line.startswith(": hb") or line.startswith(":hb"):
                    heartbeats += 1
                elif line == "event: delta":
                    frames += 1
                    if first_delta is None:
                        first_delta = time.perf_counter() - t0
                elif line == "event: done":
                    got_done = True
                elif line.startswith("event: error"):
                    err = line
    except Exception as e:
        bad("SSE 能连上", "正常流", f"{type(e).__name__}: {e}")

    total = time.perf_counter() - t0
    if err:
        bad("流内不该出现 error 事件", "无 error", err)
    if first_delta is None:
        bad("收到至少一个 delta 帧", ">=1", 0)
    else:
        ok(f"首帧 {first_delta:.2f}s", f"共 {frames} 帧 / {total:.2f}s")
        if heartbeats > 0:
            ok(f"心跳 {heartbeats} 次（间隔约 {a.hb}s）")
        else:
            todo("心跳注释帧（`: hb`）", "12.16")
        if got_done:
            ok("收到 done 终态帧")
        else:
            bad("收到 done 终态帧", "event: done", "没有")

    summary()


def summary():
    print("\n" + "=" * 56)
    print(f"通过 {len(OKS)} 项 | 待做 {len(TODOS)} 项 | 失败 {len(FAILS)} 项")
    if FAILS:
        print("\n失败项：")
        for f in FAILS:
            print("  - " + f)
    if TODOS:
        print("\n待做项（按计划逐天补上，不是错误）：")
        for t in TODOS:
            print("  - " + t)
    print("=" * 56)
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()