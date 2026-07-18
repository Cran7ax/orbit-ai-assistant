# 📦 Installation Guide - Orbit AI Assistant

This is the complete installation section for your README.md file.

---

## 🚀 Installation

### Prerequisites

Before installing Orbit, ensure you have:

- **Python 3.8+** (Python 3.11 recommended)
- **Git** (for cloning the repository)
- **Windows 10/11**, macOS, or Linux
- **Microphone** (for voice features)
- **Speakers** or audio output device

### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/orbit.git
cd orbit
```

### Step 2: Create a Virtual Environment

**On Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**On Windows (Command Prompt):**
```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

**On macOS/Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

> **Note**: Your terminal prompt should now show `(.venv)` indicating the virtual environment is active.

### Step 3: Install Dependencies

**Core features only:**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**With optional features (Whisper, IoT):**
```bash
pip install -r requirements.txt -r requirements-optional.txt
```

**For developers (includes testing tools):**
```bash
pip install -r requirements.txt
pip install -e ".[dev]"
```

### Step 4: Configure Your Settings

1. **Copy the example configuration:**
   ```bash
   # Windows
   copy configs\config.example.json configs\my_config.json
   
   # macOS/Linux
   cp configs/config.example.json configs/my_config.json
   ```

2. **Edit `configs/my_config.json`** with your settings:
   - AI backend (Ollama or OpenAI)
   - Email credentials (for communication features)
   - API keys (OpenWeatherMap, Twilio, Telegram, etc.)

3. **Create a `.env` file** (optional, for sensitive credentials):
   ```bash
   # Windows
   copy .env.example .env
   
   # macOS/Linux
   cp .env.example .env
   ```

### Step 5: Install AI Backend (Choose One)

#### Option A: Ollama (Local AI - Recommended)

1. **Download Ollama**: Visit [ollama.ai](https://ollama.ai) and install for your OS

2. **Install a model:**
   ```bash
   ollama pull phi3:mini
   # or
   ollama pull llama3
   ```

3. **Verify Ollama is running:**
   ```bash
   ollama list
   ```

#### Option B: OpenAI (Cloud AI)

1. **Get API key**: Sign up at [platform.openai.com](https://platform.openai.com)

2. **Add to `.env` file:**
   ```
   OPENAI_API_KEY=your_api_key_here
   ```

### Step 6: Run Orbit

**Command Line Mode:**
```bash
# Activate virtual environment first (if not already active)
python bin/orbit.py
```

**Voice Mode:**
```bash
python bin/orbit.py --voice
```

**Windows Quick Launch:**
```bash
launch-orbit-app.bat
```

---

## 🧪 Verify Installation

Run the test suite to ensure everything is working:

```bash
# Unit tests
python -m pytest tests/unit/ -v

# Integration tests
python -m pytest tests/integration/ -v

# Manual test (all features)
python tests/manual/test_all_features.py
```

---

## 🔧 Troubleshooting

### Common Issues

#### 1. PyAudio Installation Fails (Windows)

**Solution**: Download pre-built wheel from [Unofficial Windows Binaries](https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio)

```bash
pip install PyAudio‑0.2.11‑cp311‑cp311‑win_amd64.whl
```

#### 2. "Module not found" Errors

**Solution**: Ensure virtual environment is activated and dependencies installed:

```bash
# Verify activation
where python  # Windows
which python  # macOS/Linux

# Should show path inside .venv folder
```

#### 3. Microphone Not Working

**Solution**: Check system permissions and test with:

```bash
python -c "import speech_recognition as sr; print(sr.Microphone.list_microphone_names())"
```

#### 4. Ollama Connection Failed

**Solution**: Verify Ollama service is running:

```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Start Ollama (if not running)
ollama serve
```

#### 5. Email Features Not Working

**Solution**: 
- Enable IMAP/SMTP in your email provider settings
- Use app-specific passwords (for Gmail, Outlook)
- Check firewall settings

---

## 📚 Next Steps

After installation:

1. **Read the Quick Start Guide**: `docs/QUICKSTART.md`
2. **Review Configuration Options**: `docs/INSTALL.md`
3. **Explore Features**: Try voice commands like:
   - "What's the weather today?"
   - "Search Wikipedia for artificial intelligence"
   - "Check my emails"
   - "Set a reminder for 3 PM"

4. **Customize**: Edit `configs/my_config.json` to enable/disable features

---

## 🆘 Getting Help

- **Documentation**: Check the `docs/` folder for detailed guides
- **Issues**: Report bugs on [GitHub Issues](https://github.com/yourusername/orbit/issues)
- **Community**: Join discussions in [GitHub Discussions](https://github.com/yourusername/orbit/discussions)

---

## ⚙️ Advanced Installation Options

### Installing Whisper (GPU Acceleration)

For advanced speech recognition with GPU support:

```bash
# CUDA 11.8 (NVIDIA GPUs)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip install openai-whisper sounddevice numpy scipy

# Verify GPU detection
python -c "import torch; print(torch.cuda.is_available())"
```

### Installing as a Package

To install Orbit as a system-wide package:

```bash
pip install -e .
```

Now you can run Orbit from anywhere:
```bash
orbit --help
orbit --voice
```

### Docker Installation (Coming Soon)

```bash
docker pull orbit-ai/orbit:latest
docker run -it orbit-ai/orbit
```

---

## 🔄 Updating Orbit

To update to the latest version:

```bash
# Pull latest changes
git pull origin main

# Update dependencies
pip install --upgrade -r requirements.txt

# Verify installation
python tests/manual/test_all_features.py
```

---

## 🗑️ Uninstallation

To completely remove Orbit:

```bash
# Deactivate virtual environment
deactivate

# Remove project directory
cd ..
rm -rf orbit  # macOS/Linux
rmdir /s orbit  # Windows
```

---

**✅ Installation Complete!** You're ready to use Orbit AI Assistant.

*For detailed usage instructions, see [QUICKSTART.md](docs/QUICKSTART.md)*
