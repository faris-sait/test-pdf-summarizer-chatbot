"""
Text Summarization Module
Handles model loading, text chunking, and summarization using Hugging Face transformers
"""

import torch
from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM
from typing import List, Optional
import re
from langdetect import detect, LangDetectException


class TextSummarizer:
    """
    A class to handle text summarization using pre-trained models from Hugging Face.
    Supports BART and T5 models with efficient text chunking for long documents.
    """
    
    # Model configurations
    MODELS = {
        'bart': 'facebook/bart-large-cnn',
        't5': 't5-base',
        't5-small': 't5-small'
    }
    
    # Summary length presets (bonus feature)
    LENGTH_PRESETS = {
        'short': {'min_length': 50, 'max_length': 150},
        'medium': {'min_length': 150, 'max_length': 300},
        'long': {'min_length': 300, 'max_length': 500}
    }
    
    def __init__(self, model_name: str = 'bart', device: Optional[str] = None):
        """
        Initialize the summarizer with a specified model.
        
        Args:
            model_name: Name of the model to use ('bart', 't5', or 't5-small')
            device: Device to run the model on ('cuda' or 'cpu'). Auto-detects if None.
        """
        self.model_name = model_name
        
        # Auto-detect device if not specified
        if device is None:
            self.device = 0 if torch.cuda.is_available() else -1
        else:
            self.device = 0 if device == 'cuda' else -1
        
        # Load model
        print(f"Loading {model_name} model...")
        model_path = self.MODELS.get(model_name, self.MODELS['bart'])
        
        try:
            # Load tokenizer and model for better control
            self.tokenizer = AutoTokenizer.from_pretrained(model_path)
            self.model = AutoModelForSeq2SeqLM.from_pretrained(model_path)
            
            # Move model to appropriate device
            if self.device == 0:
                self.model = self.model.cuda()
            
            # Create pipeline
            self.summarizer = pipeline(
                "summarization",
                model=self.model,
                tokenizer=self.tokenizer,
                device=self.device,
                num_beams=2,  # Faster beam search
                early_stopping=True
            )
            
            # Set max input length based on model
            self.max_chunk_length = 512 if model_name == 'bart' else 512
            
            print(f"Model loaded successfully on {'GPU' if self.device == 0 else 'CPU'}")
            
        except Exception as e:
            print(f"Error loading model: {e}")
            raise
    
    def detect_language(self, text: str) -> str:
        """
        Detect the language of the input text (bonus feature).
        
        Args:
            text: Input text to detect language
            
        Returns:
            ISO 639-1 language code (e.g., 'en', 'es', 'fr')
        """
        try:
            # Use first 1000 characters for language detection
            sample = text[:1000]
            lang = detect(sample)
            return lang
        except LangDetectException:
            return 'unknown'
    
    def clean_text(self, text: str) -> str:
        """
        Clean and preprocess text before summarization.
        
        Args:
            text: Raw input text
            
        Returns:
            Cleaned text
        """
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep punctuation
        text = re.sub(r'[^\w\s.,!?;:\-\'\"]', '', text)
        
        return text.strip()
    
    def chunk_text(self, text: str, max_length: int = None) -> List[str]:
        """
        Split long text into manageable chunks for the model.
        Uses sentence boundaries to avoid cutting mid-sentence.
        
        Args:
            text: Input text to chunk
            max_length: Maximum length per chunk (in tokens)
            
        Returns:
            List of text chunks
        """
        if max_length is None:
            max_length = self.max_chunk_length
        
        # Split by sentences (simple approach)
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        chunks = []
        current_chunk = []
        current_length = 0
        
        for sentence in sentences:
            # Estimate token count (rough approximation: 1 word ≈ 1.3 tokens)
            sentence_tokens = len(sentence.split()) * 1.3
            
            if current_length + sentence_tokens > max_length and current_chunk:
                # Save current chunk and start new one
                chunks.append(' '.join(current_chunk))
                current_chunk = [sentence]
                current_length = sentence_tokens
            else:
                current_chunk.append(sentence)
                current_length += sentence_tokens
        
        # Add remaining chunk
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks
    
    def summarize(
        self,
        text: str,
        length: str = 'medium',
        min_length: Optional[int] = None,
        max_length: Optional[int] = None,
        do_sample: bool = False
    ) -> dict:
        """
        Summarize input text.
        
        Args:
            text: Input text to summarize
            length: Preset length option ('short', 'medium', 'long')
            min_length: Custom minimum summary length (overrides preset)
            max_length: Custom maximum summary length (overrides preset)
            do_sample: Whether to use sampling for generation
            
        Returns:
            Dictionary containing summary and metadata
        """
        # Clean text
        text = self.clean_text(text)
        
        # Detect language (bonus feature)
        language = self.detect_language(text)
        
        # Get length parameters
        if min_length is None or max_length is None:
            length_params = self.LENGTH_PRESETS.get(length, self.LENGTH_PRESETS['medium'])
            min_length = min_length or length_params['min_length']
            max_length = max_length or length_params['max_length']
        
        # Count words
        word_count = len(text.split())
        
        # Check if text is too short
        if word_count < 50:
            return {
                'summary': text,
                'original_length': word_count,
                'summary_length': word_count,
                'language': language,
                'chunks_processed': 0,
                'warning': 'Text too short to summarize effectively'
            }
        
        # Check if text needs chunking
        if word_count > 1000:  # Lower threshold for faster processing
            chunks = self.chunk_text(text)
            summaries = []
            
            # Summarize each chunk
            for chunk in chunks:
                try:
                    result = self.summarizer(
                        chunk,
                        min_length=min(min_length, len(chunk.split()) // 2),
                        max_length=min(max_length, len(chunk.split())),
                        do_sample=False,
                        truncation=True,
                        num_beams=2
                    )
                    summaries.append(result[0]['summary_text'])
                except Exception as e:
                    print(f"Warning: Error summarizing chunk: {e}")
                    continue
            
            # Combine chunk summaries
            combined_summary = ' '.join(summaries)
            
            # If combined summary is still too long, summarize again
            if len(combined_summary.split()) > max_length:
                final_result = self.summarizer(
                    combined_summary,
                    min_length=min_length,
                    max_length=max_length,
                    do_sample=False,
                    truncation=True,
                    num_beams=2
                )
                final_summary = final_result[0]['summary_text']
            else:
                final_summary = combined_summary
            
            chunks_processed = len(chunks)
        else:
            # Summarize directly
            try:
                result = self.summarizer(
                    text,
                    min_length=min_length,
                    max_length=max_length,
                    do_sample=False,
                    truncation=True,
                    num_beams=2
                )
                final_summary = result[0]['summary_text']
                chunks_processed = 1
            except Exception as e:
                print(f"Error during summarization: {e}")
                print(f"Text length: {len(text)} chars, {word_count} words")
                print(f"Min/Max length: {min_length}/{max_length}")
                return {
                    'summary': '',
                    'original_length': word_count,
                    'summary_length': 0,
                    'language': language,
                    'chunks_processed': 0,
                    'error': f'Summarization failed: {str(e)}'
                }
        
        # Return summary with metadata
        return {
            'summary': final_summary,
            'original_length': word_count,
            'summary_length': len(final_summary.split()),
            'language': language,
            'chunks_processed': chunks_processed
        }
    
    def summarize_batch(
        self,
        texts: List[str],
        length: str = 'medium',
        **kwargs
    ) -> List[dict]:
        """
        Summarize multiple texts in batch (bonus feature).
        
        Args:
            texts: List of texts to summarize
            length: Summary length preset
            **kwargs: Additional arguments passed to summarize()
            
        Returns:
            List of summary dictionaries
        """
        results = []
        
        for i, text in enumerate(texts):
            print(f"Processing document {i+1}/{len(texts)}...")
            result = self.summarize(text, length=length, **kwargs)
            results.append(result)
        
        return results


def get_available_models() -> List[str]:
    """Get list of available model names."""
    return list(TextSummarizer.MODELS.keys())


def get_length_options() -> List[str]:
    """Get list of available length presets."""
    return list(TextSummarizer.LENGTH_PRESETS.keys())
