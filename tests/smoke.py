"""Check pinned artifacts and run all languages and styles through local Wyoming."""
import asyncio
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, "/app" if sys.argv[1:2] == ["--container"] else
                str(Path(__file__).resolve().parents[1] / "supertonic"))
from download import FILES
from server import Engine, Handler, LANGUAGES, VOICES
from wyoming.audio import AudioStart, AudioChunk, AudioStop
from wyoming.event import async_read_event, async_write_event
from wyoming.info import Describe, Info
from wyoming.tts import Synthesize, SynthesizeVoice

TEXTS = {
    "cs": "Teplota je 21,5 °C.", "en": "It is sunny today.", "sk": "Dnes je pekný deň.",
    "de": "Das Licht ist an.", "pl": "Dzień dobry.", "fr": "Bonjour tout le monde.",
    "es": "Buenos días.", "it": "La luce è accesa.", "pt": "Bom dia.",
    "nl": "Het licht is aan.", "ar": "صباح الخير", "bg": "Добро утро.", "da": "Godmorgen.",
    "el": "Καλημέρα σας.", "et": "Tere hommikust.", "fi": "Hyvää huomenta.",
    "hi": "सुप्रभात।", "hr": "Dobro jutro.", "hu": "Jó reggelt.", "id": "Selamat pagi.",
    "ja": "おはようございます。", "ko": "안녕하세요.", "lt": "Labas rytas.",
    "lv": "Labrīt.", "ro": "Bună dimineața.", "ru": "Доброе утро.",
    "sl": "Dobro jutro.", "sv": "God morgon.", "tr": "Günaydın.", "uk": "Доброго ранку.",
    "vi": "Chào buổi sáng."
}


async def request(port, event):
    reader, writer = await asyncio.open_connection("127.0.0.1", port)
    try:
        await async_write_event(event, writer)
        while True:
            result = await asyncio.wait_for(async_read_event(reader), timeout=90)
            assert result is not None
            yield result
            if AudioStop.is_type(result.type) or Info.is_type(result.type):
                break
    finally:
        writer.close()
        await writer.wait_closed()


async def check(port):
    for_info = [e async for e in request(port, Describe().event())]
    catalogue = Info.from_event(for_info[0]).tts[0].voices
    assert {v.name for v in catalogue} == {f"{l}-{n}" for l in TEXTS for n in VOICES}
    assert set(TEXTS) == set(LANGUAGES)
    for lang in LANGUAGES:
        for style in (VOICES if lang == "cs" else ["F1"]):
            name = f"{lang}-{style}"
            event = Synthesize(TEXTS[lang], SynthesizeVoice(name=name)).event()
            frames = [e async for e in request(port, event)]
            assert AudioStart.is_type(frames[0].type), (name, frames[0].type)
            start = AudioStart.from_event(frames[0])
            assert start.width == 2 and start.channels == 1 and start.rate > 0
            assert AudioStop.is_type(frames[-1].type)
            audio = b"".join(AudioChunk.from_event(e).audio for e in frames[1:-1])
            assert len(audio) > start.rate // 5 and len(audio) % 2 == 0 and any(audio)
            print(name, len(audio), flush=True)


async def main(model):
    if model == "--container":
        await check(10209)
        return
    root = Path(model)
    for file, digest in FILES.items():
        if file == "LICENSE" and not (root/file).exists():
            continue  # optional when testing an existing local model cache
        with (root/file).open("rb") as src:
            assert hashlib.file_digest(src, "sha256").hexdigest().upper() == digest, file
    opts = dict(threads=2, speed=1.0, steps=6, czech_numbers=True, language="cs", voice="F1")
    engine = Engine(root, opts)

    async def accept(reader, writer):
        await Handler(engine, reader, writer).run()

    async with await asyncio.start_server(accept, "127.0.0.1", 0) as listener:
        await check(listener.sockets[0].getsockname()[1])


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
