# Getting started

Mantra has a hosted browser app and a separate Ableton Live integration. You do not install a
second copy of the frontend.

## First use

1. Install the Remote Script from the app's install popup, following the
   [installation guide](INSTALLATION.md).
2. In Ableton Live, enable **Mantra** as a Control Surface using the
   [Ableton Live connection guide](ABLETON_LIVE.md).
3. Open [mantra.taoflowaudio.com](https://mantra.taoflowaudio.com) in a supported desktop browser.
4. Allow microphone access if you want voice input. You can also use text input and the available
   MIDI/workflow controls.
5. Pair the app with Live when prompted, then check that the app shows a Live connection and
   synchronized session state before issuing a command.

## Voice and privacy choices

- **Web Speech** uses the browser's built-in SpeechRecognition API when supported. Audio handling
  and recognition may involve a browser-selected service; check that browser's privacy settings
  and policies.
- **Local Whisper** runs the selected Whisper model in the browser on your device. The model and
  matching WebAssembly runtime are downloaded from external model/CDN services when needed and may
  be cached by the browser. Downloading model files is not the same as sending recorded audio to a
  remote inference API.
- **Wake-word detection** is provided by the frontend's Bumblebee package. It listens to
  microphone audio while enabled. The separate `mantra-wakeword` research repository is not wired
  into the current frontend.
- **Text-to-speech feedback** uses the browser's `speechSynthesis` API.
- **Accessible feedback** can be set to none, minimal, or detailed and delivered through browser
  speech or an ARIA live region for a screen reader. These preferences are saved in browser local
  storage.

Microphone permissions, browser support, network access for the hosted app and optional model
downloads, and available local compute all affect which choices work on a particular device.
See [speech, NLP, and privacy](ECOSYSTEM.md#speech-nlp-and-privacy).

## What a command does

The browser captures input and gets a transcript (if spoken). Mantra Engine parses the text using
rules, synchronized Live state, and context. If the command is understood, it validates an intent
against MIP and sends it over WebSocket to the Remote Script on the same computer. Live performs
the action; the script sends a result and fresh state back to the app.

Mantra does not send an intent if parsing or validation fails. A request outside the currently
implemented grammar may need a clearer phrase or may not be supported yet.

## Suggested first checks

- Start with a simple transport command such as **play** or **stop**.
- Confirm that the app received a fresh Live session snapshot before asking for a track/device
  action that needs context.
- For speech recognition or wake-word trouble, try typed input to separate recognition issues from
  connection issues.
- Try [Troubleshooting](TROUBLESHOOTING.md) if Live appears disconnected.

Each workflow action may execute separately. An interrupted or timed-out workflow does not roll
back earlier successful actions; check the Live set before retrying.
