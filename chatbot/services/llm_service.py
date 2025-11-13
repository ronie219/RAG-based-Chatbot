"""
LLM service for generating responses using open-source models.
Supports GPT-Neo, GPT-J, and Bloom models via HuggingFace Transformers.
"""
import os
import logging
from typing import Optional, List
import torch

from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    pipeline
)

logger = logging.getLogger(__name__)


class LLMService:
    """Service for managing LLM operations."""
    
    def __init__(self, model_name: Optional[str] = None, device: Optional[str] = None):
        """
        Initialize the LLM service.
        
        Args:
            model_name: HuggingFace model name (default: gpt2 for faster loading)
            device: Device to run the model on ('cuda', 'cpu', or None for auto)
        """
        self.model_name = model_name or os.environ.get(
            'LLM_MODEL_NAME',
            'gpt2'  # Using GPT-2 as default for faster loading, can be changed to gpt-neo-1.3B or gpt-j-6B
        )
        device_env = os.environ.get('DEVICE', None)
        self.device = device or device_env or ('cuda' if torch.cuda.is_available() else 'cpu')
        self.tokenizer = None
        self.model = None
        self.generator = None
        self._load_model()
    
    def _load_model(self):
        """Load the LLM model and tokenizer."""
        try:
            logger.info(f"Loading LLM model: {self.model_name} on device: {self.device}")
            
            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            
            # Set padding token if not present
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            # Load model
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                torch_dtype=torch.float16 if self.device == 'cuda' else torch.float32,
                device_map='auto' if self.device == 'cuda' else None,
                low_cpu_mem_usage=True
            )
            
            if self.device == 'cpu':
                self.model = self.model.to(self.device)
            
            # Create text generation pipeline
            self.generator = pipeline(
                'text-generation',
                model=self.model,
                tokenizer=self.tokenizer,
                device=0 if self.device == 'cuda' else -1,
                return_full_text=False
            )
            
            logger.info("LLM model loaded successfully")
            
        except Exception as e:
            logger.error(f"Error loading LLM model: {str(e)}")
            # Fallback to a simpler model if the specified one fails
            if self.model_name != 'gpt2':
                logger.info("Falling back to GPT-2 model")
                self.model_name = 'gpt2'
                self._load_model()
            else:
                raise
    
    def generate(self, prompt: str, max_length: int = 200, 
                 temperature: float = 0.7, top_p: float = 0.9,
                 do_sample: bool = True) -> str:
        """
        Generate text from a prompt.
        
        Args:
            prompt: Input prompt
            max_length: Maximum length of generated text
            temperature: Sampling temperature
            top_p: Nucleus sampling parameter
            do_sample: Whether to use sampling
            
        Returns:
            Generated text
        """
        try:
            if self.generator is None:
                logger.error("LLM generator not initialized")
                return "I apologize, but the language model is not available."
            
            # Generate text
            results = self.generator(
                prompt,
                max_length=max_length,
                temperature=temperature,
                top_p=top_p,
                do_sample=do_sample,
                num_return_sequences=1,
                pad_token_id=self.tokenizer.eos_token_id
            )
            
            generated_text = results[0]['generated_text'].strip()
            logger.info(f"Generated response of length {len(generated_text)}")
            
            return generated_text
            
        except Exception as e:
            logger.error(f"Error generating text: {str(e)}")
            return f"I encountered an error while generating a response: {str(e)}"
    
    def generate_with_context(self, query: str, context: List[str], 
                             max_length: int = 300) -> str:
        """
        Generate a response using the query and retrieved context.
        
        Args:
            query: User query
            context: List of context strings from retrieval
            max_length: Maximum length of generated text
            
        Returns:
            Generated response
        """
        try:
            # Build prompt with context
            context_text = "\n\n".join([
                f"Context {i+1}: {ctx}" 
                for i, ctx in enumerate(context[:3])  # Use top 3 contexts
            ])
            
            prompt = f"""Based on the following context, please answer the question. If the context doesn't contain enough information, provide a general answer.

{context_text}

Question: {query}

Answer:"""
            
            # Generate response
            response = self.generate(
                prompt,
                max_length=max_length,
                temperature=0.7,
                top_p=0.9
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error generating response with context: {str(e)}")
            return f"I encountered an error while processing your question: {str(e)}"

