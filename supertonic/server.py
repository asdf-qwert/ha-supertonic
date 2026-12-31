"""Wyoming TTS for Supertonic 3. No network downloads at runtime."""
import asyncio
import json
import logging
import os
import signal
import subprocess
import sys
from functools import partial
from pathlib import Path

from wyoming.audio import AudioStart, AudioChunk, AudioStop
from wyoming.error import Error
from wyoming.info import Attribution, Describe, Info, TtsProgram, TtsVoice
from wyoming.server import AsyncEventHandler, AsyncServer
from wyoming.tts import Synthesize

from discovery import PORT
from spoken import spoken

LANGUAGES = "cs en sk de pl fr es it pt nl ar bg da el et fi hi hr hu id ja ko lt lv ro ru sl sv tr uk vi".split()
VOICES = "F1 F2 F3 F4 F5 M1 M2 M3 M4 M5".split()
META = dict(installed=True, version="3", attribution=Attribution(
    name="Supertone", url="https://huggingface.co/Supertone/supertonic-3"))
INFO = Info(tts=[TtsProgram(
    name="Supertonic 3", description="Local multilingual speech", **META,
    voices=[TtsVoice(name=f"{lang}-{style}", description=style, languages=[lang], **META)
            for lang in LANGUAGES for style in VOICES])])


def resolve(voice, options):
    """HA can send only the voice name. Bind it to a language in the catalogue."""
    lang = (voice.language if voice else None) or options["language"]
    name = (voice.name if voice else None) or options["voice"]
    if "-" in name:
        lang, name = name.rsplit("-", 1)
    lang = lang.lower().replace("_", "-").split("-")[0]
    if lang not in LANGUAGES or name not in VOICES:
        raise ValueError("Unsupported voice or language")
    return lang, name


class Engine:
    def __init__(self, path, options):
        import numpy as np
        from supertonic import TTS

        self.options = options
        self.np = np
        self.model = TTS(model_dir=path, auto_download=False,
                         intra_op_num_threads=options["threads"], inter_op_num_threads=1)
        self.styles = {name: self.model.get_voice_style(voice_name=name) for name in VOICES}
        self.rate = self.model.sample_rate
        self.lock = asyncio.Lock()

    def render(self, text, lang, name):
        if lang == "cs" and self.options["czech_numbers"]:
            text = spoken(text)
        samples, _ = self.model.synthesize(
            text, voice_style=self.styles[name], lang=lang,
            total_steps=self.options["steps"], speed=self.options["speed"],
            max_chunk_length=180)
        return (self.np.clip(samples.reshape(-1), -1, 1)*32767).astype("<i2").tobytes()


class Handler(AsyncEventHandler):
    def __init__(self, engine, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.engine = engine

    async def handle_event(self, event):
        if Describe.is_type(event.type):
            await self.write_event(INFO.event())
            return True
        if not Synthesize.is_type(event.type):
            return True
        try:
            request = Synthesize.from_event(event)
            text = request.text.strip()
            if not 0 < len(text) <= 4000:
                raise ValueError
            lang, name = resolve(request.voice, self.engine.options)
        except (ValueError, KeyError, TypeError, AttributeError):
            await self.write_event(Error(text="Invalid text, language or voice", code="invalid").event())
            return False
        try:
            async with self.engine.lock:
                audio = await asyncio.to_thread(self.engine.render, text, lang, name)
            if not audio:
                raise ValueError
        except Exception as exc:
            logging.error("Synthesis failed (%s)", type(exc).__name__)
            await self.write_event(Error(text="Synthesis failed", code="tts").event())
            return False
        rate = self.engine.rate
        await self.write_event(AudioStart(rate, 2, 1).event())
        for pos in range(0, len(audio), 8192):
            await self.write_event(AudioChunk(rate, 2, 1, audio[pos:pos+8192]).event())
        await self.write_event(AudioStop().event())
        return False


async def serve(engine, helper):
    listener = AsyncServer.from_uri(f"tcp://0.0.0.0:{PORT}")
    await listener.start(partial(Handler, engine))
    logging.info("Wyoming ready on port %d", PORT)
    stopped = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGTERM, signal.SIGINT):
        loop.add_signal_handler(sig, stopped.set)
    try:
        if helper is not None:
            await asyncio.to_thread(helper.communicate, input=b"1")
            if helper.returncode:
                logging.warning("Discovery failed, Wyoming remains available")
        await stopped.wait()
    finally:
        await listener.stop()


def main():
    logging.basicConfig(level=logging.INFO)
    opts = json.loads(Path("/data/options.json").read_text(encoding="utf-8"))
    resolve(None, opts)
    helper = None
    if os.environ.get("SUPERVISOR_TOKEN"):
        # The Supervisor socket may only be accessible to the initial UID.
        helper = subprocess.Popen(
            [sys.executable, "-I", str(Path(__file__).with_name("discovery.py"))],
            stdin=subprocess.PIPE, close_fds=True)
    for key in ("SUPERVISOR_TOKEN", "SUPERVISOR_SOCKET", "HASSIO_TOKEN"):
        os.environ.pop(key, None)
    if os.getuid() == 0:
        os.setgroups([])
        os.setgid(65534)
        os.setuid(65534)
        os.environ["HOME"] = "/tmp"
    asyncio.run(serve(Engine(Path("/app/model"), opts), helper))


if __name__ == "__main__":
    main()
