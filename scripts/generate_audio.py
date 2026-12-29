#!/usr/bin/env python3
"""
Batch-generate Hong Kong Cantonese MP3 audio files from data/words.json
using Microsoft Neural Cantonese voices:
  - hiumaan: zh-HK-HiuMaanNeural (曉曼，溫柔老師女聲 — 預設)
  - hiugaai: zh-HK-HiuGaaiNeural (曉佳，清脆活潑女聲)
"""
import argparse
import asyncio
import importlib.metadata
import json
import os
import re
import edge_tts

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


async def synth_one(path: str, text: str, voice: str, rate: str, force: bool) -> tuple[str, str | None]:
    if not force and os.path.isfile(path) and os.path.getsize(path) > 512:
        return ("skipped", None)
    last_err = None
    for attempt in range(2):
        try:
            comm = edge_tts.Communicate(text=text, voice=voice, rate=rate)
            await asyncio.wait_for(comm.save(path), timeout=12)
            if os.path.isfile(path) and os.path.getsize(path) > 512:
                return ("generated", None)
            last_err = "Empty audio file"
        except Exception as e:
            last_err = f"{type(e).__name__}: {e}"
        await asyncio.sleep(1.0)
    return ("failed", last_err)


async def main() -> None:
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

    status = {"edge_tts_version": ver, "voices": {}, "aborted": False, "errors": []}
    consecutive_fails = 0

    for key, cfg in VOICES.items():
        if status["aborted"]:
            break
        jobs = build_jobs(data, key)
        gen, skip, fail = 0, 0, 0
        print(f"=== Voice: {key} ({cfg['voice']}) — {len(jobs)} clips ===", flush=True)
        for path, text in jobs:
            outcome, err = await synth_one(path, text, cfg["voice"], cfg["rate"], args.force)
            if outcome == "generated":
                gen += 1
                consecutive_fails = 0
                await asyncio.sleep(0.08)
            elif outcome == "skipped":
                skip += 1
                consecutive_fails = 0
            else:
                fail += 1
                consecutive_fails += 1
                if len(status["errors"]) < 10:
                    status["errors"].append({"path": path, "error": err})
                if consecutive_fails >= 3:
                    status["aborted"] = True
                    break
        status["voices"][key] = {"total": len(jobs), "generated": gen, "skipped": skip, "failed": fail}
        print(f"Result {key}: generated={gen}, skipped={skip}, failed={fail}", flush=True)

    os.makedirs("audio", exist_ok=True)
    with open("audio/status.json", "w", encoding="utf-8") as f:
        json.dump(status, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print("Status summary:", json.dumps(status, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    asyncio.run(main())
