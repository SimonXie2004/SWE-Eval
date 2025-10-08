"""
Utility functions for parsing LLM output and extracting bash commands
"""

import re
from typing import Optional


def parse_bash_command(llm_output: str) -> Optional[str]:
    """
    解析LLM输出，提取<action></action>标签中的单个bash命令
    
    Args:
        llm_output: LLM的原始输出文本
        
    Returns:
        提取的bash命令，如果没有找到则返回None
    """
    # 使用正则表达式提取<action></action>标签中的内容
    action_pattern = r'<action>\s*(.*?)\s*</action>'
    match = re.search(action_pattern, llm_output, re.DOTALL | re.IGNORECASE)
    
    if match:
        command = match.group(1).strip()
        return command if command else None
    
    return None


def parse_thought(llm_output: str) -> Optional[str]:
    """
    解析LLM输出，提取<thought></thought>标签中的思考过程
    
    Args:
        llm_output: LLM的原始输出文本
        
    Returns:
        提取的思考内容，如果没有找到则返回None
    """
    thought_pattern = r'<thought>\s*(.*?)\s*</thought>'
    match = re.search(thought_pattern, llm_output, re.DOTALL | re.IGNORECASE)
    
    if match:
        thought = match.group(1).strip()
        return thought if thought else None
    
    return None


def is_finished(llm_output: str) -> bool:
    """
    检查LLM输出是否包含<finished>标记
    
    Args:
        llm_output: LLM的原始输出文本
        
    Returns:
        如果包含finished标记则返回True
    """
    return '<finished>' in llm_output.lower()
