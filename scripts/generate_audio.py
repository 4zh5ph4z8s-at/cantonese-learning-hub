#!/usr/bin/env python3
"""
Reliable, hard-timeout batch generator for Hong Kong Cantonese MP3s
using Microsoft Neural Cantonese voices via edge-tts CLI:
  - hiumaan: zh-HK-HiuMaanNeural (曉曼，溫柔老師女聲 — 預設)
  - hiugaai: zh-HK-HiuGaaiNeural (曉佳，清脆活潑女聲)
"""
import argparse
import concurrent.futures
import importlib.metadata
import json
import os
import re
import subprocess
import time

VOICES = {
    "hiumaan": {
        "voice": "zh-HK-HiuMaanNeural",
        "rate": "-10%",
        "test_text": "你好呀！我係曉曼姐姐，用純正香港廣東話陪你玩打機學中文！",
    },
    "hiugaai": {
        "voice": "zh-HK-HiuGaaiNeural",
        "rate": "-10%",
        "test_text": "你好呀！我係曉佳姐姐，用純正香港廣東話陪你玩打機學中文！",
    },
}


def clean_tts(text: str) -> str:
    s = re.sub(r"[「」『』✨🌟]", "", text)
    s = s.replace("！！", "！").replace("11 個", "十一個").replace("18 個", "十八個")
    return s.strip()


def build_jobs(data: dict, voice_key: str) -> list[tuple[str, str]]:
    out_dir = os.path.join("audio", voice_key)
    os.makedirs(out_dir, exist_ok=True)
    jobs: list[tuple[str, str]] = [
        (os.path.join(out_dir, "sys_welcome.mp3"), "歡迎嚟到打機學中文！今日想玩邊個遊戲呀。"),
        (os.path.join(out_dir, "sys_correct_1.mp3"), "答啱喇！"),
        (os.path.join(out_dir, "sys_correct_2.mp3"), "好叻女呀！"),
        (os.path.join(out_dir, "sys_correct_3.mp3"), "啱晒喎！"),
        (os.path.join(out_dir, "sys_retry.mp3"), "爭少少喎，再試多次啦！"),
        (os.path.join(out_dir, "sys_test.mp3"), VOICES[voice_key]["test_text"]),
        (os.path.join(out_dir, "sys_match_win.mp3"), "搵啱朋友喇！"),
        (os.path.join(out_dir, "sys_train_retry.mp3"), "咦，未砌到一齊喎，再試下啦。"),
        (os.path.join(out_dir, "sys_remote_wrong.mp3"), "咦，變咗相反嗰邊喎，再試下撳隔離嗰粒字啦。"),
    ]
    for s in data.get("stickers", []):
        jobs.append((
            os.path.join(out_dir, f"stk_{s['id']}.mp3"),
            f"嘩！你已經解鎖咗{s['name']}貼紙，叻叻豬！",
        ))
    for w in data.get("words", []):
        jobs.append((os.path.join(out_dir, f"{w['id']}.mp3"), clean_tts(w["phrase"])))
        q_text = clean_tts(w["qPrompt"]) if w.get("qPrompt") else f"邊個係{w['char']}呀。"
        jobs.append((os.path.join(out_dir, f"q_{w['id']}.mp3"), q_text))
        if w.get("sentence"):
            jobs.append((os.path.join(out_dir, f"ex_{w['id']}.mp3"), clean_tts(w["sentence"])))
    for p in data.get("compoundParts", []):
        jobs.append((os.path.join(out_dir, f"part_{p['id']}.mp3"), f"{p['char']}。"))
    for cw in data.get("compoundWords", []):
        # Replace em-dash pause with comma pause so edge-tts reads smoothly in Cantonese
        spoken = clean_tts(cw["phrase"]).replace("——", "，")
        jobs.append((os.path.join(out_dir, f"cmp_{cw['id']}.mp3"), spoken))
    for st in data.get("scenarioTasks", []):
        tid = st["targetId"]
        jobs.append((os.path.join(out_dir, f"scn_{tid}.mp3"), clean_tts(st["prompt"])))
        jobs.append((os.path.join(out_dir, f"scn_win_{tid}.mp3"), clean_tts(st["winLine"])))
        jobs.append((os.path.join(out_dir, f"scn_wrong_{tid}.mp3"), clean_tts(st["wrongLine"])))
    for rp in data.get("remotePairs", []):
        for it in rp.get("items", []):
            rid = it["id"]
            jobs.append((os.path.join(out_dir, f"rmt_act_{rid}.mp3"), clean_tts(it["actionLine"])))
            jobs.append((os.path.join(out_dir, f"rmt_q_{rid}.mp3"), clean_tts(it["promptLine"])))
            jobs.append((os.path.join(out_dir, f"rmt_win_{rid}.mp3"), clean_tts(it["winLine"])))
            for lv_key, line in sorted(it.get("boostLines", {}).items()):
                jobs.append((os.path.join(out_dir, f"rmt_act_{rid}_lv{lv_key}.mp3"), clean_tts(line)))
    # Safety checks: prevent duplicate MP3 filenames & Cantonese pitch shift (呀？ -> 吖)
    seen_paths: set[str] = set()
    for path, text in jobs:
        if path in seen_paths:
            raise ValueError(f"Duplicate MP3 output path: {path}")
        seen_paths.add(path)
        if "呀？" in text or "呀?" in text:
            raise ValueError(f"Unsafe Cantonese question mark after '呀' in {path}: {text}")
    return jobs


def synth_one(job: tuple[str, str, str, str, bool]) -> tuple[str, str, str | None]:
    path, text, voice, rate, force = job
    if not force and os.path.isfile(path) and os.path.getsize(path) > 512:
        return (path, "skipped", None)
    last_err = None
    for attempt in range(3):
        try:
            res = subprocess.run(
                ["edge-tts", "--voice", voice, f"--rate={rate}", "--text", text, "--write-media", path],
                capture_output=True,
                text=True,
                timeout=15,
            )
            if res.returncode == 0 and os.path.isfile(path) and os.path.getsize(path) > 512:
                return (path, "generated", None)
            last_err = (res.stderr or res.stdout or f"exit {res.returncode}").strip()[-300:]
        except subprocess.TimeoutExpired:
            last_err = "TimeoutExpired(15s)"
        except Exception as e:
            last_err = f"{type(e).__name__}: {e}"
        time.sleep(1.0 * (attempt + 1))
    if os.path.isfile(path) and os.path.getsize(path) <= 512:
        try:
            os.remove(path)
        except OSError:
            pass
    return (path, "failed", last_err)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--only-questions", action="store_true", help="Force-regenerate only q_*.mp3 and sys_welcome.mp3")
    parser.add_argument("--only-files", default="", help="Comma-separated paths like audio/hiumaan/sys_welcome.mp3 to force-regenerate")
    args = parser.parse_args()

    only_set = {x.strip() for x in args.only_files.split(",") if x.strip()}

    with open("data/words.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    ver = "unknown"
    try:
        ver = importlib.metadata.version("edge-tts")
    except Exception:
        pass

    t0 = time.time()
    status = {"edge_tts_version": ver, "elapsed_sec": 0, "voices": {}, "aborted": False, "errors": []}

    for key, cfg in VOICES.items():
        jobs = build_jobs(data, key)
        work = []
        for p, t in jobs:
            base = os.path.basename(p)
            is_q = base.startswith("q_") or base == "sys_welcome.mp3"
            force_this = args.force or (args.only_questions and is_q) or (p in only_set)
            work.append((p, t, cfg["voice"], cfg["rate"], force_this))
        gen, skip, fail = 0, 0, 0
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
            for path, outcome, err in ex.map(synth_one, work):
                if outcome == "generated":
                    gen += 1
                elif outcome == "skipped":
                    skip += 1
                else:
                    fail += 1
                    if len(status["errors"]) < 10:
                        status["errors"].append({"path": path, "error": err})
        status["voices"][key] = {"total": len(jobs), "generated": gen, "skipped": skip, "failed": fail}
        print(f"Voice {key}: generated={gen}, skipped={skip}, failed={fail}", flush=True)

    status["elapsed_sec"] = round(time.time() - t0, 1)
    os.makedirs("audio", exist_ok=True)
    with open("audio/status.json", "w", encoding="utf-8") as f:
        json.dump(status, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("Done:", json.dumps(status, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
