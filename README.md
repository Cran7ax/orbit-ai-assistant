<div align="center">

# Orbit

A modular Python desktop assistant for voice commands, local LLMs, and everyday PC automation.

`Python` · `Ollama` · `OpenAI` · `PyAutoGUI` · `SQLite` · `MIT`

</div>

---

Everyone tries building their own Jarvis at least once. Orbit is my take on it—a desktop assistant that runs local models through Ollama (or OpenAI-compatible APIs), responds to voice or text, and automates the repetitive stuff on your machine.

It started as a quick TTS and command script and slowly grew into app automation, file organizing, YouTube Music playback, email/comms hooks, and a desktop app wrapper.

### What it does

- **AI & voice:** Talk or type with wake-word activation, local Ollama models or OpenAI APIs, persistent memory, Wikipedia lookups, translation, and weather checks.
- **Desktop control:** Launch apps, manage windows, grab screenshots or screen recordings, run keyboard macros, and auto-sort downloads.
- **Productivity & comms:** Reminders, document summaries, CSV analysis, screen-time/break nudges, and Gmail integration.
- **Media:** Control YouTube Music playback, queues, playlists, and system volume without switching tabs.

### Run it locally

```bash
git clone [https://github.com/Cran7ax/orbit-ai-assistant.git](https://github.com/Cran7ax/orbit-ai-assistant.git)
cd orbit-ai-assistant

python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

pip install -r requirements.txt
# optional extras: pip install -r requirements-optional.txt
```

Start in text mode or voice mode:

```bash
python bin/orbit.py
python bin/orbit.py --voice
```

*(On Windows, you can also fire up the desktop wrapper with `launch-orbit-app.bat`. Full setup notes live in [`INSTALLATION.md`](./INSTALLATION.md) and [`VISUAL_GUIDE.md`](./VISUAL_GUIDE.md).)*

<details>
<summary><strong>Stack & project layout</strong></summary>

- **Core:** Python, SQLite
- **AI & Voice:** Ollama, OpenAI API, `SpeechRecognition`, `pyttsx3`
- **Automation & Media:** `PyAutoGUI`, `ytmusicapi`, `deep-translator`

```text
orbit-ai-assistant/
├── bin/                   # CLI & voice entry point (orbit.py)
├── Orbit_core/            # core assistant, memory, and personality modules
├── orbit-desktop-app/     # desktop UI wrapper
├── configs/               # assistant & model configuration
├── docs/                  # extra documentation
├── examples/              # usage examples
├── tests/                 # test suite (+ root feature/Gmail checks)
├── INSTALLATION.md        # detailed setup guide
└── VISUAL_GUIDE.md        # visual walkthrough
```

</details>

### Still on the list

- Clean plugin system for custom commands
- Mobile companion app
- Cloud sync across devices 👀

---

<div align="center">
  <sub>MIT License · Built in Python, survived a whole repo refactor and still mostly listens to me 🥀</sub>
</div>
