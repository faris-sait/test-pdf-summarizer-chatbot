"""
Command-Line Interface for Text Summarization Chatbot
Provides an interactive CLI for summarizing documents with progress indicators
"""

import argparse
import sys
import os
from pathlib import Path
from tqdm import tqdm
from summarizer import TextSummarizer, get_available_models, get_length_options


def read_file(file_path: str) -> str:
    """
    Read content from a file.
    
    Args:
        file_path: Path to the file
        
    Returns:
        File content as string
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print(f"Error: File '{file_path}' not found.")
        sys.exit(1)
    except Exception as e:
        print(f"Error reading file: {e}")
        sys.exit(1)


def save_summary(summary: str, output_path: str, metadata: dict = None):
    """
    Save summary to a file with optional metadata.
    
    Args:
        summary: Summary text
        output_path: Path to save the summary
        metadata: Optional metadata dictionary
    """
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            if metadata:
                f.write("=" * 70 + "\n")
                f.write("SUMMARY METADATA\n")
                f.write("=" * 70 + "\n")
                for key, value in metadata.items():
                    if key != 'summary':
                        f.write(f"{key.replace('_', ' ').title()}: {value}\n")
                f.write("=" * 70 + "\n\n")
            
            f.write("SUMMARY:\n")
            f.write("=" * 70 + "\n")
            f.write(summary)
            f.write("\n")
        
        print(f"\n✓ Summary saved to: {output_path}")
    except Exception as e:
        print(f"Error saving summary: {e}")


def interactive_mode(summarizer: TextSummarizer):
    """
    Run the summarizer in interactive chatbot mode.
    
    Args:
        summarizer: Initialized TextSummarizer instance
    """
    print("\n" + "=" * 70)
    print("TEXT SUMMARIZATION CHATBOT - Interactive Mode")
    print("=" * 70)
    print("\nCommands:")
    print("  - Type 'file' to load a document from file")
    print("  - Type 'paste' to paste text directly")
    print("  - Type 'quit' or 'exit' to quit")
    print("  - Type 'help' for more options")
    print("=" * 70 + "\n")
    
    while True:
        command = input("\nWhat would you like to do? ").strip().lower()
        
        if command in ['quit', 'exit', 'q']:
            print("\nThank you for using the Text Summarization Chatbot!")
            break
        
        elif command == 'help':
            print("\nAvailable commands:")
            print("  file   - Load and summarize a document from file")
            print("  paste  - Paste text directly and summarize")
            print("  batch  - Process multiple files at once")
            print("  quit   - Exit the chatbot")
            continue
        
        elif command == 'file':
            file_path = input("Enter file path: ").strip().strip('"')
            
            if not os.path.exists(file_path):
                print(f"Error: File '{file_path}' not found.")
                continue
            
            print(f"\nReading file: {file_path}")
            text = read_file(file_path)
            
        elif command == 'paste':
            print("\nPaste your text (press Ctrl+Z then Enter on Windows, or Ctrl+D on Unix when done):")
            lines = []
            try:
                while True:
                    line = input()
                    lines.append(line)
            except EOFError:
                pass
            text = '\n'.join(lines)
            
            if not text.strip():
                print("Error: No text provided.")
                continue
        
        elif command == 'batch':
            print("\nBatch processing mode")
            folder_path = input("Enter folder path containing text files: ").strip().strip('"')
            
            if not os.path.isdir(folder_path):
                print(f"Error: Folder '{folder_path}' not found.")
                continue
            
            # Find all text files
            text_files = list(Path(folder_path).glob('*.txt'))
            
            if not text_files:
                print("No .txt files found in the folder.")
                continue
            
            print(f"\nFound {len(text_files)} text file(s)")
            
            # Get length preference
            length = input(f"Summary length ({'/'.join(get_length_options())}) [medium]: ").strip().lower() or 'medium'
            
            # Process batch
            texts = [read_file(str(f)) for f in text_files]
            
            print("\nProcessing batch...")
            results = []
            
            for i, text_file in enumerate(tqdm(text_files, desc="Summarizing files")):
                result = summarizer.summarize(texts[i], length=length)
                results.append(result)
                
                # Save individual summary
                output_path = str(text_file).replace('.txt', '.summary.txt')
                save_summary(result['summary'], output_path, result)
            
            print(f"\n✓ Batch processing complete! Processed {len(results)} files.")
            continue
        
        else:
            print(f"Unknown command: '{command}'. Type 'help' for available commands.")
            continue
        
        # Get length preference
        print(f"\nAvailable summary lengths: {', '.join(get_length_options())}")
        length = input(f"Choose summary length [medium]: ").strip().lower() or 'medium'
        
        if length not in get_length_options():
            print(f"Invalid length option. Using 'medium'.")
            length = 'medium'
        
        # Show text preview
        word_count = len(text.split())
        print(f"\nDocument statistics:")
        print(f"  - Words: {word_count}")
        print(f"  - Characters: {len(text)}")
        
        # Summarize with progress indicator
        print("\n" + "=" * 70)
        print("Generating summary...")
        print("=" * 70)
        
        # Use tqdm for progress indication (simulated for single operations)
        with tqdm(total=100, desc="Processing", bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt}') as pbar:
            pbar.update(20)
            result = summarizer.summarize(text, length=length)
            pbar.update(80)
        
        # Display results
        print("\n" + "=" * 70)
        print("SUMMARY RESULT")
        print("=" * 70)
        
        if 'error' in result:
            print(f"\nError: {result['error']}")
            continue
        
        if 'warning' in result:
            print(f"\nWarning: {result['warning']}")
        
        print(f"\nOriginal length: {result['original_length']} words")
        print(f"Summary length: {result['summary_length']} words")
        print(f"Compression ratio: {result['original_length'] / max(result['summary_length'], 1):.1f}x")
        print(f"Language detected: {result['language']}")
        print(f"Chunks processed: {result['chunks_processed']}")
        
        print("\n" + "-" * 70)
        print("SUMMARY:")
        print("-" * 70)
        print(result['summary'])
        print("-" * 70)
        
        # Ask to save
        save_option = input("\nSave summary to file? (y/n): ").strip().lower()
        
        if save_option == 'y':
            default_name = 'summary_output.txt'
            output_path = input(f"Enter output filename [{default_name}]: ").strip() or default_name
            save_summary(result['summary'], output_path, result)


def main():
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        description='Text Summarization Chatbot - Summarize long articles and documents',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --interactive                    # Run in interactive mode
  python main.py -f article.txt                   # Summarize a file
  python main.py -f article.txt -o summary.txt    # Save to specific file
  python main.py -f article.txt -l short          # Generate short summary
  python main.py --batch folder/                  # Process all files in folder
  python main.py -f article.txt -m t5             # Use T5 model instead of BART
        """
    )
    
    # Input options
    parser.add_argument(
        '-f', '--file',
        type=str,
        help='Path to input text file'
    )
    
    parser.add_argument(
        '-t', '--text',
        type=str,
        help='Direct text input (for short texts)'
    )
    
    parser.add_argument(
        '--batch',
        type=str,
        help='Folder path for batch processing of multiple files'
    )
    
    # Output options
    parser.add_argument(
        '-o', '--output',
        type=str,
        help='Path to save summary (default: <input_file>.summary.txt)'
    )
    
    # Summarization options
    parser.add_argument(
        '-l', '--length',
        type=str,
        choices=get_length_options(),
        default='medium',
        help='Summary length preset (default: medium)'
    )
    
    parser.add_argument(
        '--min-length',
        type=int,
        help='Minimum summary length in words'
    )
    
    parser.add_argument(
        '--max-length',
        type=int,
        help='Maximum summary length in words'
    )
    
    # Model options
    parser.add_argument(
        '-m', '--model',
        type=str,
        choices=get_available_models(),
        default='bart',
        help='Model to use for summarization (default: bart)'
    )
    
    # Mode options
    parser.add_argument(
        '-i', '--interactive',
        action='store_true',
        help='Run in interactive chatbot mode'
    )
    
    args = parser.parse_args()
    
    # Initialize summarizer
    print("\n" + "=" * 70)
    print("TEXT SUMMARIZATION CHATBOT")
    print("=" * 70)
    
    try:
        summarizer = TextSummarizer(model_name=args.model)
    except Exception as e:
        print(f"\nFailed to initialize summarizer: {e}")
        sys.exit(1)
    
    # Interactive mode
    if args.interactive or (not args.file and not args.text and not args.batch):
        interactive_mode(summarizer)
        return
    
    # Batch processing mode
    if args.batch:
        folder_path = args.batch
        
        if not os.path.isdir(folder_path):
            print(f"Error: Folder '{folder_path}' not found.")
            sys.exit(1)
        
        # Find all text files
        text_files = list(Path(folder_path).glob('*.txt'))
        
        if not text_files:
            print(f"No .txt files found in '{folder_path}'")
            sys.exit(1)
        
        print(f"\nFound {len(text_files)} text file(s)")
        print("Processing batch...")
        
        texts = [read_file(str(f)) for f in text_files]
        results = []
        
        for i, text_file in enumerate(tqdm(text_files, desc="Summarizing files")):
            result = summarizer.summarize(
                texts[i],
                length=args.length,
                min_length=args.min_length,
                max_length=args.max_length
            )
            results.append(result)
            
            # Save individual summary
            output_path = str(text_file).replace('.txt', '.summary.txt')
            save_summary(result['summary'], output_path, result)
        
        print(f"\n✓ Batch processing complete! Processed {len(results)} files.")
        return
    
    # File or text input mode
    if args.file:
        text = read_file(args.file)
        input_source = args.file
    elif args.text:
        text = args.text
        input_source = "direct input"
    else:
        parser.print_help()
        sys.exit(1)
    
    # Display input info
    word_count = len(text.split())
    print(f"\nInput source: {input_source}")
    print(f"Document length: {word_count} words")
    
    # Generate summary
    print("\nGenerating summary...")
    result = summarizer.summarize(
        text,
        length=args.length,
        min_length=args.min_length,
        max_length=args.max_length
    )
    
    # Display results
    print("\n" + "=" * 70)
    print("SUMMARY RESULT")
    print("=" * 70)
    
    if 'error' in result:
        print(f"\nError: {result['error']}")
        sys.exit(1)
    
    if 'warning' in result:
        print(f"\nWarning: {result['warning']}")
    
    print(f"\nOriginal length: {result['original_length']} words")
    print(f"Summary length: {result['summary_length']} words")
    print(f"Compression ratio: {result['original_length'] / max(result['summary_length'], 1):.1f}x")
    print(f"Language detected: {result['language']}")
    
    print("\n" + "-" * 70)
    print(result['summary'])
    print("-" * 70)
    
    # Save summary
    if args.output:
        output_path = args.output
    elif args.file:
        output_path = args.file.replace('.txt', '.summary.txt')
    else:
        output_path = 'summary_output.txt'
    
    save_summary(result['summary'], output_path, result)


if __name__ == '__main__':
    main()
