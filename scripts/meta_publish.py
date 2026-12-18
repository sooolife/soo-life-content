"""인스타그램·스레드 공식 API로 예약 글을 올린다 (Metricool 없이).

queue/*.json 에서 status 가 "pending" 이고 publish_at(한국 시간)이 지난 글을 올리고,
결과를 같은 파일에 적는다. GitHub Actions 가 1시간마다 실행한다.

환경 변수 (GitHub Secrets):
  IG_TOKEN       인스타그램 (Instagram 로그인 방식 API)
  THREADS_TOKEN  스레드
  (계정 ID는 토큰 주인을 뜻하는 "me" 로 대신한다)
  DRY_RUN=1                       실제로 올리지 않고 무엇을 올릴지만 출력

표준 라이브러리만 쓴다.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

KST = timezone(timedelta(hours=9))
ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / "queue"
IMAGE_BASE = "https://sooolife.github.io/soo-life-content/"
IG_API = "https://graph.instagram.com/v21.0"
TH_API = "https://graph.threads.net/v1.0"
DRY_RUN = os.environ.get("DRY_RUN") == "1"


def call(method, url, params):
    data = urllib.parse.urlencode(params).encode()
    if method == "GET":
        req = urllib.request.Request(url + "?" + data.decode())
    else:
        req = urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        raise RuntimeError(f"HTTP {e.code}: {body[:500]}") from None


def wait_ready(status_url, token, field="status_code"):
    """컨테이너 처리가 끝날 때까지 기다린다 (최대 약 2분)."""
    for _ in range(12):
        info = call("GET", status_url, {"fields": field, "access_token": token})
        code = info.get(field)
        if code in ("FINISHED", "PUBLISHED"):
            return
        if code in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"미디어 처리 실패: {info}")
        time.sleep(10)
    raise RuntimeError("미디어 처리 시간 초과")


def post_instagram(item):
    uid, token = "me", os.environ["IG_TOKEN"]
    urls = [IMAGE_BASE + p for p in item["images"]]
    if not urls:
        raise RuntimeError("인스타 글에 사진이 없습니다")
    if len(urls) == 1:
        c = call("POST", f"{IG_API}/{uid}/media",
                 {"image_url": urls[0], "caption": item["text"], "access_token": token})
    else:
        children = []
        for u in urls:
            ch = call("POST", f"{IG_API}/{uid}/media",
                      {"image_url": u, "is_carousel_item": "true", "access_token": token})
            wait_ready(f"{IG_API}/{ch['id']}", token)
            children.append(ch["id"])
        c = call("POST", f"{IG_API}/{uid}/media",
                 {"media_type": "CAROUSEL", "children": ",".join(children),
                  "caption": item["text"], "access_token": token})
    wait_ready(f"{IG_API}/{c['id']}", token)
    pub = call("POST", f"{IG_API}/{uid}/media_publish",
               {"creation_id": c["id"], "access_token": token})
    return pub["id"]


def post_threads(item):
    uid, token = "me", os.environ["THREADS_TOKEN"]
    if len(item["text"]) > 500:
        raise RuntimeError(f"스레드 글이 500자를 넘습니다 ({len(item['text'])}자)")
    params = {"media_type": "TEXT", "text": item["text"], "access_token": token}
    if item.get("images"):
        params.update(media_type="IMAGE", image_url=IMAGE_BASE + item["images"][0])
    c = call("POST", f"{TH_API}/{uid}/threads", params)
    time.sleep(30)  # 메타 권장: 게시 전 잠깐 대기
    pub = call("POST", f"{TH_API}/{uid}/threads_publish",
               {"creation_id": c["id"], "access_token": token})
    return pub["id"]


def reply_threads(post_id, text):
    """방금 올린 스레드 글에 첫 댓글(답글)을 단다. threads_manage_replies 권한 필요."""
    uid, token = "me", os.environ["THREADS_TOKEN"]
    if len(text) > 500:
        raise RuntimeError(f"첫 댓글이 500자를 넘습니다 ({len(text)}자)")
    c = call("POST", f"{TH_API}/{uid}/threads",
             {"media_type": "TEXT", "text": text, "reply_to_id": post_id, "access_token": token})
    time.sleep(30)
    pub = call("POST", f"{TH_API}/{uid}/threads_publish",
               {"creation_id": c["id"], "access_token": token})
    return pub["id"]


def main():
    ready = {"instagram": bool(os.environ.get("IG_TOKEN")),
             "threads": bool(os.environ.get("THREADS_TOKEN"))}
    if DRY_RUN:  # 시험 실행: 토큰이 살아 있는지만 확인 (아무것도 올리지 않음)
        for name, api, key in (("인스타", IG_API, "IG_TOKEN"), ("스레드", TH_API, "THREADS_TOKEN")):
            if not os.environ.get(key):
                print(f"[연결 확인] {name}: 토큰 없음")
                continue
            try:
                me = call("GET", f"{api}/me", {"fields": "username", "access_token": os.environ[key]})
                print(f"[연결 확인] {name}: OK (@{me.get('username')})")
            except Exception as e:
                print(f"[연결 확인] {name}: 실패 {e}")
    now = datetime.now(KST)
    done = failed = 0
    for path in sorted(QUEUE.glob("*.json")):
        item = json.loads(path.read_text(encoding="utf-8"))
        if item.get("status") != "pending":
            continue
        if not DRY_RUN and not ready.get(item["channel"]):
            continue  # 그 채널 토큰이 아직 없으면 손대지 않고 기다린다
        due = datetime.fromisoformat(item["publish_at"]).replace(tzinfo=KST)
        if due > now:
            continue
        if now - due > timedelta(hours=12):
            # PC·서버 문제로 한참 늦었으면 엉뚱한 날 올라가지 않게 건너뛴다
            item.update(status="skipped", note="예약 시각에서 12시간 넘게 지나 건너뜀")
            path.write_text(json.dumps(item, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"[건너뜀] {path.name}")
            continue
        print(f"[게시] {path.name} ({item['channel']})")
        if DRY_RUN:
            print(item["text"][:80].replace("\n", " "), "…", item.get("images", []))
            if item.get("first_comment"):
                print("  첫 댓글:", item["first_comment"][:80])
            continue
        try:
            post_id = post_instagram(item) if item["channel"] == "instagram" else post_threads(item)
            item.update(status="published", post_id=post_id,
                        published_at=datetime.now(KST).isoformat(timespec="minutes"))
            done += 1
        except Exception as e:  # 한 건 실패해도 나머지는 계속
            item.update(status="error", error=str(e)[:500])
            failed += 1
            print(f"  실패: {e}", file=sys.stderr)
        if (item.get("status") == "published" and item["channel"] == "threads"
                and item.get("first_comment") and not item.get("first_comment_id")):
            # 본문은 이미 올라갔으므로 댓글이 실패해도 글 상태는 그대로 둔다
            try:
                item["first_comment_id"] = reply_threads(item["post_id"], item["first_comment"])
                print("  첫 댓글 달림")
            except Exception as e:
                item["first_comment_error"] = str(e)[:500]
                print(f"  첫 댓글 실패: {e}", file=sys.stderr)
        path.write_text(json.dumps(item, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"완료: 게시 {done}건, 실패 {failed}건")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
