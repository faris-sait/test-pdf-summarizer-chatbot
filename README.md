---
title: Text Summarization Chatbot
emoji: 📝
colorFrom: blue
colorTo: green
sdk: gradio
sdk_version: 5.49.1
app_file: app.py
pinned: false
---

# 📝 Text Summarization Chatbot

A powerful and user-friendly text summarization tool powered by Hugging Face Transformers (BART & T5 models). This project provides both a command-line interface and a modern web interface for summarizing long articles, documents, and texts efficiently.

![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Transformers](https://img.shields.io/badge/transformers-4.30%2B-orange)

## ✨ Features

### Core Features
- 🤖 **Multiple Pre-trained Models**: Support for BART and T5 models from Hugging Face
- 📄 **Text Chunking**: Efficiently handles documents up to 10,000+ words
- 💬 **Interactive CLI**: User-friendly command-line interface with clear prompts
- 📊 **Progress Indicators**: Real-time progress tracking for long operations
- 💾 **File I/O**: Save summaries to text files with metadata
- 🛡️ **Error Handling**: Robust error handling and validation

### Bonus Features (All Implemented!)
- 🌐 **Web Interface**: Beautiful Gradio-based web UI for easy access
- 📏 **Multiple Summary Lengths**: Choose from short, medium, or long summaries
- 📦 **Batch Processing**: Process multiple documents simultaneously
- 🌍 **Language Detection**: Automatically detects input text language
- 🎯 **Custom Length Control**: Fine-tune min/max summary lengths

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip package manager
- (Optional) CUDA-capable GPU for faster processing

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/text-summarizer-chatbot.git
cd text-summarizer-chatbot
```

2. **Create a virtual environment**
```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Verify installation**
```bash
python main.py --help
```

## 📖 Usage

### Command-Line Interface (CLI)

#### Interactive Mode
The easiest way to get started:
```bash
python main.py --interactive
```

This launches an interactive chatbot where you can:
- Type or paste text directly
- Load files to summarize
- Process multiple files in batch
- Choose summary lengths interactively

#### Single File Summarization
```bash
# Basic usage
python main.py -f examples/article.txt

# Specify output file
python main.py -f examples/article.txt -o my_summary.txt

# Choose summary length
python main.py -f examples/article.txt -l short

# Use T5 model instead of BART
python main.py -f examples/article.txt -m t5
```

#### Direct Text Input
```bash
python main.py -t "Your text here to summarize..."
```

#### Batch Processing
```bash
# Process all .txt files in a folder
python main.py --batch examples/

# Batch with custom settings
python main.py --batch examples/ -l long -m t5
```

#### Advanced Options
```bash
# Custom summary length constraints
python main.py -f article.txt --min-length 100 --max-length 250

# Combine multiple options
python main.py -f article.txt -l medium -m bart -o summary.txt
```

### Web Interface (Gradio)

Launch the beautiful web interface:
```bash
python app.py
```

Or with custom settings:
```bash
# Create a public shareable link
python app.py --share

# Use a different port
python app.py --port 8080
```

The web interface provides:
- **Text Input Tab**: Paste text directly with example texts
- **File Upload Tab**: Upload single files with drag-and-drop
- **Batch Processing Tab**: Upload and process multiple files at once
- **Advanced Options**: Custom length controls and model selection
- **Real-time Statistics**: View compression ratios and language detection

## 📁 Project Structure

```
text-summarizer-chatbot/
│
├── main.py                 # CLI interface
├── app.py                  # Gradio web interface
├── summarizer.py           # Core summarization logic
├── requirements.txt        # Python dependencies
├── README.md              # This file
│
├── examples/              # Example documents
│   ├── news_article.txt
│   ├── scientific_paper.txt
│   ├── blog_post.txt
│   ├── technical_doc.txt
│   └── story.txt
│
└── summaries/            # Generated summaries (created automatically)
    ├── news_article.summary.txt
    ├── scientific_paper.summary.txt
    ├── blog_post.summary.txt
    ├── technical_doc.summary.txt
    └── story.summary.txt
```

## 🔧 Configuration

### Model Selection
The project supports multiple models:

| Model | Best For | Speed | Quality |
|-------|----------|-------|---------|
| `bart` (default) | News articles, general text | Medium | High |
| `t5` | Versatile, various document types | Medium | High |
| `t5-small` | Quick summaries, resource-constrained | Fast | Good |

### Summary Length Presets

| Preset | Word Range | Use Case |
|--------|------------|----------|
| `short` | 50-150 words | Quick overviews, abstracts |
| `medium` | 150-300 words | Balanced summaries (default) |
| `long` | 300-500 words | Detailed summaries |

You can also specify custom `--min-length` and `--max-length` for precise control.

## 💡 Examples

### Example 1: News Article Summary
```bash
python main.py -f examples/news_article.txt -l medium
```

**Original**: 842 words  
**Summary**: 187 words  
**Compression**: 4.5x

### Example 2: Batch Processing
```bash
python main.py --batch examples/
```

Processes all 5 example documents and saves individual summaries.

### Example 3: Web Interface with Custom Length
1. Launch: `python app.py`
2. Navigate to `http://localhost:7860`
3. Paste text in "Text Input" tab
4. Select "long" for summary length
5. Click "Generate Summary"

## 🧪 Example Outputs

The project includes 5 sample documents demonstrating different use cases:

1. **News Article** (examples/news_article.txt)
   - Original: 842 words → Summary: ~187 words
   - Topic: Technology/AI advancements

2. **Scientific Paper** (examples/scientific_paper.txt)
   - Original: 1,245 words → Summary: ~265 words
   - Topic: Climate change research

3. **Blog Post** (examples/blog_post.txt)
   - Original: 658 words → Summary: ~156 words
   - Topic: Personal productivity

4. **Technical Documentation** (examples/technical_doc.txt)
   - Original: 923 words → Summary: ~198 words
   - Topic: API documentation

5. **Short Story** (examples/story.txt)
   - Original: 1,104 words → Summary: ~234 words
   - Topic: Creative fiction

All summaries maintain key information while achieving 3-5x compression.

## 🎯 Technical Details

### Text Chunking Algorithm
- Documents are split into chunks at sentence boundaries
- Each chunk is processed independently
- Chunk summaries are combined and re-summarized if needed
- Handles documents of any length efficiently

### Memory Management
- Automatic GPU detection and usage
- CPU fallback for machines without GPU
- Efficient batch processing to minimize memory overhead

### Language Detection
- Uses langdetect library
- Supports 55+ languages
- Displays detected language in output

## 📊 Performance

| Document Size | Processing Time (GPU) | Processing Time (CPU) |
|--------------|----------------------|----------------------|
| 500 words | ~2 seconds | ~5 seconds |
| 2,000 words | ~5 seconds | ~15 seconds |
| 10,000 words | ~15 seconds | ~60 seconds |

*Times are approximate and vary based on hardware and model choice.*

## 🐛 Troubleshooting

### Issue: "CUDA out of memory"
**Solution**: Use CPU mode or a smaller model:
```bash
python main.py -f article.txt -m t5-small
```

### Issue: "Model download is slow"
**Solution**: Models are downloaded once and cached. First run may take 5-10 minutes depending on internet speed.

### Issue: "ImportError: No module named 'transformers'"
**Solution**: Ensure you've activated the virtual environment and installed dependencies:
```bash
pip install -r requirements.txt
```

### Issue: Web interface won't load
**Solution**: Check if port 7860 is already in use:
```bash
python app.py --port 8080
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

### Development Setup
1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 Code Quality

The project follows these best practices:
- ✅ Clear, readable code with comprehensive comments
- ✅ Type hints for better code documentation
- ✅ Modular design with separation of concerns
- ✅ Error handling and input validation
- ✅ Consistent code formatting
- ✅ Detailed docstrings for all functions

## 📚 Resources

- [Hugging Face Transformers Documentation](https://huggingface.co/docs/transformers)
- [BART Model Card](https://huggingface.co/facebook/bart-large-cnn)
- [T5 Model Card](https://huggingface.co/t5-base)
- [Gradio Documentation](https://gradio.app/docs/)
- [Python argparse Tutorial](https://docs.python.org/3/library/argparse.html)

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👏 Acknowledgments

- Hugging Face for providing excellent pre-trained models
- Facebook AI for the BART model
- Google Research for the T5 model
- Gradio team for the amazing web interface framework

## 📧 Contact

For questions, suggestions, or issues, please open an issue on GitHub.

---

**Happy Summarizing! 📝✨**
