"""
Utility functions for parsing LLM output and extracting bash commands
"""

import re
from typing import Optional


def parse_bash_command(llm_output: str) -> Optional[str]:
    """
    Parse LLM output and extract single bash command from <action></action> tags
    
    Args:
        llm_output: Raw output text from LLM
        
    Returns:
        Extracted bash command, or None if not found
    """
    # Use regex to extract content from <action></action> tags
    action_pattern = r'<action>\s*(.*?)\s*</action>'
    match = re.search(action_pattern, llm_output, re.DOTALL | re.IGNORECASE)
    
    if match:
        command = match.group(1).strip()
        return command if command else None
    
    return None


def parse_thought(llm_output: str) -> Optional[str]:
    """
    Parse LLM output and extract thinking process from <thought></thought> tags
    
    Args:
        llm_output: Raw output text from LLM
        
    Returns:
        Extracted thought content, or None if not found
    """
    thought_pattern = r'<thought>\s*(.*?)\s*</thought>'
    match = re.search(thought_pattern, llm_output, re.DOTALL | re.IGNORECASE)
    
    if match:
        thought = match.group(1).strip()
        return thought if thought else None
    
    return None


def is_finished(llm_output: str) -> bool:
    """
    Check if LLM output contains <finished> marker
    
    Args:
        llm_output: Raw output text from LLM
        
    Returns:
        True if contains finished marker
    """
    return '<finished>' in llm_output.lower()
