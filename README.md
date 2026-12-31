# Supertonic 3 for Home Assistant

[Česky](README.cs.md) · [Setup & options](supertonic/DOCS.md) · [Tests](TESTING.md) · [Model terms](THIRD_PARTY.md)

Local speech synthesis over Wyoming for Home Assistant OS. One CPU model serves **31 languages × 10 voice styles**. Set a different voice for each Assist pipeline without restarting the server. Czech sensor readings have an optional speech-only conversion, so the dashboard still shows the original value.

| Input | Spoken in Czech |
| --- | --- |
| 2 °C | dva stupně |
| −1,5 °C | mínus jedna celá pět stupně |
| 45 % | čtyřicet pět procent |
| 2 kWh | dvě kilowatthodiny |

## Install

[Add repository to Home Assistant](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fasdf-qwert%2Fha-supertonic)

1. Read the [model license and restrictions](THIRD_PARTY.md). In Home Assistant open **Settings → Apps → App store → ⋮ → Repositories**. Add `https://github.com/asdf-qwert/ha-supertonic`.
2. Install and start **Supertonic 3**. The first build downloads packages, model files and voice styles. Later synthesis is local and works offline.
3. Confirm **Wyoming Protocol** in **Settings → Devices & services**. Leave the external port disabled. If necessary use the internal hostname from the app's Info page with port 10209.
4. Choose **Supertonic 3**, the language and a voice in your voice assistant's text-to-speech settings. Try F1 for Czech or M2 for English.

Targets are Linux **amd64** and **aarch64** (including Raspberry Pi with 64-bit Home Assistant OS). See the [validation status](TESTING.md) before deploying. Requires Supervisor for App Store installation. No GPU or cloud key is needed. The service does not handle wake words or speech recognition.

## Voice selection

F1–F5 and M1–M5 are available for each language. Select the voice explicitly in Assist. The Wyoming identifier includes the language, for example `cs-F1`, because clients may omit the language field. Only Czech requests run through the Czech converter.

`ar` · `bg` · `cs` · `da` · `de` · `el` · `en` · `es` · `et` · `fi` · `fr` · `hi` · `hr` · `hu` · `id` · `it` · `ja` · `ko` · `lt` · `lv` · `nl` · `pl` · `pt` · `ro` · `ru` · `sk` · `sl` · `sv` · `tr` · `uk` · `vi`

## Related projects

[HA-Supertonic-Addon](https://github.com/JulienDeveaux/HA-Supertonic-Addon) also offers multilingual Supertonic for Home Assistant. [wyoming_supertonic](https://github.com/mitrokun/wyoming_supertonic) includes German and Russian normalization. [ha-apps-tts](https://github.com/ThxGiving/ha-apps-tts) focuses on German voices. This project grew from a Czech app for local sensor announcements.

[MIT for original code](LICENSE) · [Separate model and dependency terms](THIRD_PARTY.md)
