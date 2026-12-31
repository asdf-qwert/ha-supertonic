# Using Supertonic 3

1. Install the app and start it. The initial local Docker build needs internet access to install dependencies and retrieve the pinned model and voice styles. Read the [model license](https://huggingface.co/Supertone/supertonic-3/blob/3cadd1ee6394adea1bd021217a0e650ede09a323/LICENSE) including Attachment A before installation.
2. Open **Settings → Devices & services**. Confirm the discovered **Wyoming Protocol** service. If discovery is delayed, check the app log for “Wyoming ready” and “Wyoming discovery registered”. Avoid adding a second entry for the same host and port.
3. If necessary, manually add **Wyoming Protocol** using the hostname on the app's Info page and port **10209**. Leave the external port disabled. Wyoming has no password.
4. Under **Settings → Voice assistants**, edit an assistant. Choose **Supertonic 3** under text-to-speech, then select the language and a voice. Keep the existing speech recognition provider.
5. Save and preview a short sentence. If using a service call, select the entity created by your installation. Pass an explicit voice such as `cs-F1` or `en-M2` in the TTS options.

## Options

| Option | Default | Behavior |
| --- | --- | --- |
| language | cs | Fallback when no language can be inferred |
| voice | F1 | Fallback style, F1–F5 or M1–M5 |
| steps | 6 | 2–10 synthesis steps |
| speed | 1.0 | Speech rate from 0.7 to 1.4 |
| threads | 2 | 1–4 CPU threads |
| czech_numbers | true | Expand selected units and numbers only in Czech |

Save and restart the app after editing options. A language-specific voice ID takes precedence over client language and defaults. An unqualified voice like F1 uses the supplied language or the app default. Explicitly select a voice for each assistant, as some clients omit the language.

## Troubleshooting

- Missing voices after an update: reload the existing Wyoming integration once the app is running.
- On a shared machine start with one or two threads. More synthesis steps cost CPU time.
- The service accepts plain text up to 4,000 characters and returns mono 16-bit PCM. Long input is synthesized before audio is returned. It does not accept microphone input.
- Czech expansion is a small rule set. It cannot infer all grammatical cases, dates or abbreviations. Turn it off if it conflicts with your wording.
- To roll back, first select your previous TTS engine. Stop this app and remove just its Wyoming entry if desired. The app does not migrate, remove or change other integrations.
