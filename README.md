# DeepSeek-Ollama Chat Application

A Python Windows desktop application for chatting with AI models through both DeepSeek API and local Ollama instances.

## Features

- 🤖 **Dual Model Support**: Chat with both DeepSeek API and local Ollama models
- 💬 **Real-time Chat**: Smooth, responsive chat interface
- 📚 **Chat History**: Persistent conversation storage
- 🔄 **Model Switching**: Switch between different models during conversation
- 🎨 **Modern UI**: Clean, intuitive user interface
- 💾 **Export/Import**: Save and load chat conversations

## Quick Start

### Prerequisites

- Python 3.8+ installed on Windows
- Ollama installed locally (optional, for local models)
- DeepSeek API key (optional, for DeepSeek models)

### Installation

1. **Clone or download this project**
   ```bash
   cd deepseek-ollama-chat
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   copy .env.example .env
   # Edit .env file with your API keys and settings
   ```

5. **Run the application**
   ```bash
   python test_gui.py
   ```

## Configuration

Copy `.env.example` to `.env` and configure:

- `DEEPSEEK_API_KEY`: Your DeepSeek API key
- `OLLAMA_HOST`: Ollama server URL (default: http://localhost:11434)
- Other settings as needed

## Project Structure

```
deepseek-ollama-chat/
├── src/
│   ├── main.py                 # Application entry point
│   ├── config/                 # Configuration management
│   ├── models/                 # AI model clients
│   ├── ui/                     # User interface components
│   ├── utils/                  # Utility functions
│   └── data/                   # Data persistence
├── tests/                      # Unit tests
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Usage

1. Launch the application
2. Select your preferred model (DeepSeek or Ollama)
3. Start chatting!
4. Use the settings menu to configure models and preferences

## Building Executable

To create a Windows executable:

```bash
python build_scripts/build_exe.py
```

## Features Highlight

### 🎯 **Response Quality Enhancement**
This application includes intelligent response processing that handles reasoning models (like DeepSeek-R1) by extracting clean answers from thinking tags, ensuring high-quality responses comparable to API services.

### 🔧 **Enhanced Logging**
Comprehensive logging system with:
- Structured application logs
- Chat history persistence  
- Debug and error tracking
- Configurable log levels

### 🧪 **Comprehensive Testing**
Full test suite including:
- Unit tests for all components
- Integration testing
- Response quality validation
- Debug utilities for troubleshooting

## Recent Improvements

- ✅ **v1.3**: Intelligent response cleaning for reasoning models
- ✅ **v1.2**: Enhanced logging system with GUI integration  
- ✅ **v1.1**: Modern GUI with settings dialog
- ✅ **v1.0**: Core chat functionality with dual model support

## Troubleshooting

### Launching the Application
If you have trouble starting the app:
1. **Use the working command**: `python test_gui.py`
2. **Ensure you're in the project directory**: `cd deepseek-ollama-chat`
3. **Check virtual environment is active**: You should see `(venv)` in your prompt
4. **Verify dependencies**: Run `pip install -r requirements.txt`

### Response Quality Issues
If you're getting incomplete responses from Ollama (especially with reasoning models):
1. The app automatically handles `<think>` tag extraction
2. Check logs in `logs/` directory for debugging
3. Use `debug_ollama_responses.py` for testing

### Connection Issues  
- **Ollama**: Ensure Ollama is running on localhost:11434
- **DeepSeek**: Verify API key in settings
- Check connection status in the GUI toolbar

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome! This project uses:
- Python 3.8+ with asyncio
- tkinter for GUI
- Comprehensive testing with pytest
- Clean code structure with type hints

Please feel free to submit issues and enhancement requests!
