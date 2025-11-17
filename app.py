"""
Gradio Web Interface for Text Summarization Chatbot
Provides an interactive web UI for easy text summarization (Bonus Feature)
"""

import gradio as gr
from summarizer import TextSummarizer, get_available_models, get_length_options
from pathlib import Path
import os
try:
    from PyPDF2 import PdfReader
    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False


# Initialize global summarizer (will be set in launch function)
summarizer = None


def summarize_text(text, length, model_name, min_length, max_length, progress=gr.Progress()):
    """
    Callback function for text summarization.
    
    Args:
        text: Input text to summarize
        length: Length preset
        model_name: Model to use
        min_length: Custom min length
        max_length: Custom max length
        progress: Progress tracker
        
    Returns:
        Tuple of (summary, metadata_html)
    """
    global summarizer
    
    # Reinitialize if model changed
    if summarizer is None or summarizer.model_name != model_name:
        progress(0, desc=f"Loading {model_name} model...")
        summarizer = TextSummarizer(model_name=model_name)
    
    if not text or not text.strip():
        return "Please provide text to summarize.", ""
    
    progress(0.3, desc="Analyzing text...")
    
    # Use custom lengths if provided, otherwise use preset
    kwargs = {'length': length}
    if min_length and min_length > 0:
        kwargs['min_length'] = min_length
    if max_length and max_length > 0:
        kwargs['max_length'] = max_length
    
    progress(0.5, desc="Generating summary...")
    # Generate summary
    result = summarizer.summarize(text, **kwargs)
    progress(1.0, desc="Complete!")
    
    # Check for errors
    if 'error' in result:
        return f"Error: {result['error']}", ""
    
    # Build metadata HTML
    metadata_html = f"""
    <div style='background-color: #f0f0f0; padding: 15px; border-radius: 5px; margin-bottom: 10px;'>
        <h3 style='margin-top: 0;'>Summary Statistics</h3>
        <table style='width: 100%;'>
            <tr><td><b>Original Length:</b></td><td>{result['original_length']} words</td></tr>
            <tr><td><b>Summary Length:</b></td><td>{result['summary_length']} words</td></tr>
            <tr><td><b>Compression Ratio:</b></td><td>{result['original_length'] / max(result['summary_length'], 1):.1f}x</td></tr>
            <tr><td><b>Language Detected:</b></td><td>{result['language'].upper()}</td></tr>
            <tr><td><b>Chunks Processed:</b></td><td>{result['chunks_processed']}</td></tr>
        </table>
    </div>
    """
    
    if 'warning' in result:
        metadata_html += f"<div style='background-color: #fff3cd; padding: 10px; border-radius: 5px;'><b>⚠ Warning:</b> {result['warning']}</div>"
    
    return result['summary'], metadata_html


def summarize_file(file, length, model_name, min_length, max_length, progress=gr.Progress()):
    """
    Callback function for file upload summarization.
    
    Args:
        file: Uploaded file object
        length: Length preset
        model_name: Model to use
        min_length: Custom min length
        max_length: Custom max length
        progress: Progress tracker
        
    Returns:
        Tuple of (summary, metadata_html)
    """
    if file is None:
        return "Please upload a file.", ""
    
    progress(0.1, desc="Reading file...")
    
    try:
        file_path = Path(file.name)
        
        # Handle PDF files
        if file_path.suffix.lower() == '.pdf':
            if not PDF_SUPPORT:
                return "PDF support not available. Please install PyPDF2: pip install PyPDF2", ""
            
            try:
                reader = PdfReader(file.name)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
                
                if not text.strip():
                    return "Could not extract text from PDF. The file might be scanned or protected.", ""
                    
            except Exception as e:
                return f"Error reading PDF: {str(e)}", ""
        
        # Handle text files
        else:
            with open(file.name, 'r', encoding='utf-8') as f:
                text = f.read()
        
        progress(0.2, desc="Processing...")
        return summarize_text(text, length, model_name, min_length, max_length, progress)
    
    except Exception as e:
        return f"Error reading file: {str(e)}", ""


def batch_summarize_files(files, length, model_name, progress=gr.Progress()):
    """
    Callback function for batch file processing.
    
    Args:
        files: List of uploaded files
        length: Length preset
        model_name: Model to use
        progress: Progress tracker
        
    Returns:
        HTML report of batch processing results
    """
    global summarizer
    
    if not files or len(files) == 0:
        return "<p>Please upload files to process.</p>"
    
    progress(0, desc="Initializing...")
    
    # Reinitialize if model changed
    if summarizer is None or summarizer.model_name != model_name:
        summarizer = TextSummarizer(model_name=model_name)
    
    results_html = "<div style='font-family: Arial, sans-serif;'>"
    results_html += f"<h2>Batch Processing Results ({len(files)} files)</h2>"
    
    for i, file in enumerate(files):
        try:
            progress((i) / len(files), desc=f"Processing file {i+1}/{len(files)}...")
            file_path = Path(file.name)
            
            # Read file based on type
            if file_path.suffix.lower() == '.pdf':
                if not PDF_SUPPORT:
                    raise Exception("PDF support not available")
                reader = PdfReader(file.name)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
                if not text.strip():
                    raise Exception("Could not extract text from PDF")
            else:
                with open(file.name, 'r', encoding='utf-8') as f:
                    text = f.read()
            
            # Summarize
            result = summarizer.summarize(text, length=length)
            
            # Check if summary is empty
            if not result.get('summary') or result.get('summary_length', 0) == 0:
                if 'error' in result:
                    raise Exception(result['error'])
                elif 'warning' in result:
                    # Show warning but display the result
                    pass
                else:
                    raise Exception("Failed to generate summary")
            
            # Add to results
            filename = Path(file.name).name
            summary_text = result.get('summary', 'No summary generated')
            results_html += f"""
            <div style='background-color: #f9f9f9; padding: 15px; margin-bottom: 15px; border-radius: 5px; border-left: 4px solid #4CAF50;'>
                <h3 style='margin-top: 0;'>{i+1}. {filename}</h3>
                <p><b>Original:</b> {result['original_length']} words | 
                   <b>Summary:</b> {result['summary_length']} words | 
                   <b>Language:</b> {result['language'].upper()}</p>
                <div style='background-color: white; padding: 10px; border-radius: 3px;'>
                    <p style='margin: 0;'>{summary_text}</p>
                </div>
            </div>
            """
            
        except Exception as e:
            filename = Path(file.name).name if hasattr(file, 'name') else f"File {i+1}"
            results_html += f"""
            <div style='background-color: #ffebee; padding: 15px; margin-bottom: 15px; border-radius: 5px; border-left: 4px solid #f44336;'>
                <h3 style='margin-top: 0;'>{i+1}. {filename}</h3>
                <p style='color: #c62828;'><b>Error:</b> {str(e)}</p>
            </div>
            """
    
    results_html += "</div>"
    return results_html


def create_interface():
    """
    Create and configure the Gradio interface.
    
    Returns:
        Gradio Blocks interface
    """
    # Custom CSS for better styling
    custom_css = """
    .gradio-container {
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    .output-text {
        font-size: 16px;
        line-height: 1.6;
    }
    """
    
    with gr.Blocks(css=custom_css, title="Text Summarization Chatbot") as interface:
        gr.Markdown("""
        # 📝 Text Summarization Chatbot
        
        Powered by Hugging Face Transformers (BART & T5 models)
        
        Summarize long articles, documents, and texts efficiently with state-of-the-art NLP models.
        """)
        
        with gr.Tabs():
            # Tab 1: Text Input
            with gr.TabItem("📄 Text Input"):
                gr.Markdown("### Paste or type your text below")
                
                with gr.Row():
                    with gr.Column(scale=2):
                        text_input = gr.Textbox(
                            label="Input Text",
                            placeholder="Paste your article or document here...",
                            lines=15,
                            max_lines=20
                        )
                    
                    with gr.Column(scale=1):
                        model_select_1 = gr.Dropdown(
                            choices=get_available_models(),
                            value='bart',
                            label="Model",
                            info="BART: Best quality (slower) | T5: Balanced | T5-small: Fastest"
                        )
                        
                        length_select_1 = gr.Radio(
                            choices=get_length_options(),
                            value='medium',
                            label="Summary Length",
                            info="Preset length options"
                        )
                        
                        with gr.Accordion("Advanced Options", open=False):
                            min_length_1 = gr.Slider(
                                minimum=0,
                                maximum=500,
                                value=0,
                                step=10,
                                label="Custom Min Length (0 = use preset)",
                                info="Minimum words in summary"
                            )
                            
                            max_length_1 = gr.Slider(
                                minimum=0,
                                maximum=1000,
                                value=0,
                                step=10,
                                label="Custom Max Length (0 = use preset)",
                                info="Maximum words in summary"
                            )
                        
                        summarize_btn_1 = gr.Button("✨ Generate Summary", variant="primary", size="lg")
                
                metadata_output_1 = gr.HTML(label="Statistics")
                summary_output_1 = gr.Textbox(
                    label="Summary",
                    lines=10,
                    max_lines=15,
                    elem_classes=["output-text"]
                )
                
                summarize_btn_1.click(
                    fn=summarize_text,
                    inputs=[text_input, length_select_1, model_select_1, min_length_1, max_length_1],
                    outputs=[summary_output_1, metadata_output_1]
                )
                
                # Example texts
                gr.Markdown("### 📚 Try Example Texts")
                gr.Examples(
                    examples=[
                        ["Artificial intelligence (AI) is intelligence demonstrated by machines, as opposed to natural intelligence displayed by animals including humans. AI research has been defined as the field of study of intelligent agents, which refers to any system that perceives its environment and takes actions that maximize its chance of achieving its goals. The term artificial intelligence had previously been used to describe machines that mimic and display human cognitive skills that are associated with the human mind, such as learning and problem-solving. This definition has since been rejected by major AI researchers who now describe AI in terms of rationality and acting rationally, which does not limit how intelligence can be articulated."],
                        ["Climate change refers to long-term shifts in temperatures and weather patterns. Such shifts can be natural, due to changes in the sun's activity or large volcanic eruptions. But since the 1800s, human activities have been the main driver of climate change, primarily due to the burning of fossil fuels like coal, oil and gas. Burning fossil fuels generates greenhouse gas emissions that act like a blanket wrapped around the Earth, trapping the sun's heat and raising temperatures. The main greenhouse gases that are causing climate change include carbon dioxide and methane."]
                    ],
                    inputs=[text_input]
                )
            
            # Tab 2: File Upload
            with gr.TabItem("📁 File Upload"):
                gr.Markdown("### Upload a text file to summarize")
                
                with gr.Row():
                    with gr.Column(scale=2):
                        file_input = gr.File(
                            label="Upload Text File or PDF",
                            file_types=['.txt', '.md', '.pdf'],
                            type="filepath"
                        )
                    
                    with gr.Column(scale=1):
                        model_select_2 = gr.Dropdown(
                            choices=get_available_models(),
                            value='bart',
                            label="Model"
                        )
                        
                        length_select_2 = gr.Radio(
                            choices=get_length_options(),
                            value='medium',
                            label="Summary Length"
                        )
                        
                        with gr.Accordion("Advanced Options", open=False):
                            min_length_2 = gr.Slider(
                                minimum=0,
                                maximum=500,
                                value=0,
                                step=10,
                                label="Custom Min Length (0 = use preset)"
                            )
                            
                            max_length_2 = gr.Slider(
                                minimum=0,
                                maximum=1000,
                                value=0,
                                step=10,
                                label="Custom Max Length (0 = use preset)"
                            )
                        
                        summarize_btn_2 = gr.Button("✨ Generate Summary", variant="primary", size="lg")
                
                metadata_output_2 = gr.HTML(label="Statistics")
                summary_output_2 = gr.Textbox(
                    label="Summary",
                    lines=10,
                    max_lines=15,
                    elem_classes=["output-text"]
                )
                
                summarize_btn_2.click(
                    fn=summarize_file,
                    inputs=[file_input, length_select_2, model_select_2, min_length_2, max_length_2],
                    outputs=[summary_output_2, metadata_output_2]
                )
            
            # Tab 3: Batch Processing
            with gr.TabItem("📚 Batch Processing"):
                gr.Markdown("### Upload multiple files for batch summarization")
                
                with gr.Row():
                    with gr.Column(scale=2):
                        batch_files = gr.File(
                            label="Upload Multiple Text Files or PDFs",
                            file_count="multiple",
                            file_types=['.txt', '.md', '.pdf'],
                            type="filepath"
                        )
                    
                    with gr.Column(scale=1):
                        model_select_3 = gr.Dropdown(
                            choices=get_available_models(),
                            value='bart',
                            label="Model"
                        )
                        
                        length_select_3 = gr.Radio(
                            choices=get_length_options(),
                            value='medium',
                            label="Summary Length"
                        )
                        
                        batch_btn = gr.Button("✨ Process Batch", variant="primary", size="lg")
                
                batch_output = gr.HTML(label="Batch Results")
                
                batch_btn.click(
                    fn=batch_summarize_files,
                    inputs=[batch_files, length_select_3, model_select_3],
                    outputs=[batch_output]
                )
        
        # Footer
        gr.Markdown("""
        ---
        ### ℹ️ About
        
        **Features:**
        - 🤖 Multiple pre-trained models (BART, T5)
        - 🌍 Automatic language detection
        - 📏 Flexible summary length options
        - 📦 Batch processing capability
        - 🔄 Efficient text chunking for long documents
        
        **Models:**
        - **BART**: Optimized for summarization tasks, great for news articles
        - **T5**: Versatile text-to-text model, good for various document types
        
        Built with [Hugging Face Transformers](https://huggingface.co/transformers/) and [Gradio](https://gradio.app/)
        """)
    
    return interface


def launch(share=False, server_port=7860):
    """
    Launch the Gradio web interface.
    
    Args:
        share: Whether to create a public link
        server_port: Port to run the server on
    """
    global summarizer
    
    # Initialize default summarizer
    print("Initializing summarizer...")
    summarizer = TextSummarizer(model_name='bart')
    
    # Create and launch interface
    interface = create_interface()
    
    print("\n" + "=" * 70)
    print("Starting Gradio Web Interface...")
    print("=" * 70)
    
    interface.launch(
        share=share,
        server_port=server_port,
        server_name="0.0.0.0",
        inbrowser=True
    )


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Launch Text Summarization Web Interface')
    parser.add_argument('--share', action='store_true', help='Create a public link')
    parser.add_argument('--port', type=int, default=7860, help='Port to run server on')
    
    args = parser.parse_args()
    
    launch(share=args.share, server_port=args.port)
