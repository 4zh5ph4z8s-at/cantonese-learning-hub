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
        "test_text": "你好呀！我係曉曼姐姐，用純正香港廣東話陪你玩粵語認字樂園！",
    },
    "hiugaai": {
        "voice": "zh-HK-HiuGaaiNeural",
        "rate": "-10%",
        "test_text": "你好呀！我係曉佳姐姐，用純正香港廣東話陪你玩粵語認字樂園！",
    },
}


def clean_tts(text: str) -> str:
    return re.sub(r"[「」『』]", "", text).strip()


def build_jobs(data: dict, voice_key: str) -> list[tuple[str, str]]:
    out_dir = os.path.join("audio", voice_key)
    os.makedirs(out_dir, exist_ok=True)
    jobs: list[tuple[str, str]] = [
        (os.path.join(out_dir, "sys_welcome.mp3"), "歡迎嚟到粵語認字樂園！今日想玩邊個遊戲呀？"),
        (os.path.join(out_dir, "sys_correct_1.mp3"), "答啱喇！"),
        (os.path.join(out_dir, "sys_correct_2.mp3"), "好叻女呀！"),
        (os.path.join(out_dir, "sys_correct_3.mp3"), "啱晒喎！"),
        (os.path.join(out_dir, "sys_retry.mp3"), "爭少少喎，再試多次啦！"),
        (os.path.join(out_dir, "sys_test.mp3"), VOICES[voice_key]["test_text"]),
    ]
    for s in data.get("stickers", []):
        jobs.append((
            os.path.join(out_dir, f"stk_{s['id']}.mp3"),
            f"嘩！你已經解鎖咗{s['name']}貼紙，叻叻豬！",
        ))
    for w in data.get("words", []):
        jobs.append((os.path.join(out_dir, f"{w['id']}.mp3"), clean_tts(w["phrase"])))
        jobs.append((os.path.join(out_dir, f"q_{w['id']}.mp3"), f"邊個係{w['char']}呀？"))
    return jobs


def synth_one(job: tuple[str, str, str, str, bool]) -> tuple[str, str, str | None]:
    path, text, voice, rate, force = job
    if not force and os.path.isfile(path) and os.path.getsize(path) > 512:
        return (path, "skipped", None)
    last_err = None
    for attempt in range(2):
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
        time.sleep(0.8)
    if os.path.isfile(path) and os.path.getsize(path) <= 512:
        try:
            os.remove(path)
        except OSError:
            pass
    return (path, "failed", last_err)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    with open("data/words.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    ver = "unknown"
    try:
        ver = importlib.metadata.version("edge-tts")
    except Exception:
        pass

    t0 = time.time()
    status = {"edge_tts_version": ver, "elapsed_sec": 0, "voices": {}, "aborted": False, "errors": []}

    # Quick 1-clip probe first so if endpoint is blocked we fail in <15s
    probe_path = os.path.join("audio", "hiumaan", "sys_test.mp3")
    os.makedirs(os.path.dirname(probe_path), exist_ok=True)
    _, probe_res, probe_err = synth_one((
        probe_path,
        VOICES["hiumaan"]["test_text"],
        VOICES["hiumaan"]["voice"],
        VOICES["hiumaan"]["rate"],
        args.force,
    ))
    print(f"Probe result: {probe_res} err={probe_err}", flush=True)
    if probe_res == "failed":
        status["aborted"] = True
        status["errors"].append({"path": probe_path, "error": probe_err})
    else:
        for key, cfg in VOICES.items():
            jobs = build_jobs(data, key)
            work = [(p, t, cfg["voice"], cfg["rate"], args.force) for p, t in jobs]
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
