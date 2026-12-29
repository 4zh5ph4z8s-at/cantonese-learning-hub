#!/usr/bin/env python3
"""
Batch-generate Hong Kong Cantonese MP3 audio files from data/words.json
using Microsoft Neural Cantonese voices:
  - hiumaan: zh-HK-HiuMaanNeural (曉曼，溫柔老師女聲 — 預設)
  - hiugaai: zh-HK-HiuGaaiNeural (曉佳，清脆活潑女聲)

Existing MP3 files are skipped unless --force is passed, so future word
additions only generate newly added entries.
"""
import argparse
import asyncio
import json
import os
import re
import sys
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
    # Strip CJK corner brackets so Neural TTS doesn't insert awkward pauses
    return re.sub(r"[「」『』]", "", text).strip()


def build_jobs(data: dict, voice_key: str) -> list[tuple[str, str]]:
    out_dir = os.path.join("audio", voice_key)
    os.makedirs(out_dir, exist_ok=True)
    jobs: list[tuple[str, str]] = []

    # System clips
    jobs.extend([
        (os.path.join(out_dir, "sys_welcome.mp3"), "歡迎嚟到粵語認字樂園！今日想玩邊個遊戲呀？"),
        (os.path.join(out_dir, "sys_correct_1.mp3"), "答啱喇！"),
        (os.path.join(out_dir, "sys_correct_2.mp3"), "好叻女呀！"),
        (os.path.join(out_dir, "sys_correct_3.mp3"), "啱晒喎！"),
        (os.path.join(out_dir, "sys_retry.mp3"), "爭少少喎，再試多次啦！"),
        (os.path.join(out_dir, "sys_test.mp3"), VOICES[voice_key]["test_text"]),
    ])

    # Sticker unlock clips
    for s in data.get("stickers", []):
        sid = s["id"]
        sname = s["name"]
        jobs.append((
            os.path.join(out_dir, f"stk_{sid}.mp3"),
            f"嘩！你已經解鎖咗{sname}貼紙，叻叻豬！",
        ))

    # All words: main phrase + quiz prompt
    for w in data.get("words", []):
        wid = w["id"]
        char = w["char"]
        phrase = clean_tts(w["phrase"])
        jobs.append((os.path.join(out_dir, f"{wid}.mp3"), phrase))
        jobs.append((os.path.join(out_dir, f"q_{wid}.mp3"), f"邊個係{char}呀？"))

    return jobs


async def synth_one(sem: asyncio.Semaphore, path: str, text: str, voice: str, rate: str, force: bool) -> bool:
    if not force and os.path.isfile(path) and os.path.getsize(path) > 512:
        return False
    async with sem:
        for attempt in range(3):
            try:
                comm = edge_tts.Communicate(text=text, voice=voice, rate=rate)
                await comm.save(path)
                if os.path.isfile(path) and os.path.getsize(path) > 512:
                    return True
            except Exception as e:
                if attempt == 2:
                    raise
                await asyncio.sleep(1.5 * (attempt + 1))
    return False


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true", help="Regenerate all MP3 files even if present")
    args = parser.parse_args()

    with open("data/words.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    sem = asyncio.Semaphore(4)
    total_generated = 0

    for key, cfg in VOICES.items():
        jobs = build_jobs(data, key)
        print(f"=== Voice: {key} ({cfg['voice']}) — {len(jobs)} clips ===")
        results = await asyncio.gather(*[
            synth_one(sem, path, text, cfg["voice"], cfg["rate"], args.force)
            for path, text in jobs
        ])
        count = sum(1 for r in results if r)
        total_generated += count
        print(f"Generated {count} new MP3 files in audio/{key}/")

    print(f"Done! Total newly generated MP3 files: {total_generated}")


if __name__ == "__main__":
    asyncio.run(main())
