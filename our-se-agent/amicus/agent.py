"""
Main Agent class implementing the ReAct loop
"""

import json
import subprocess
import time
from pathlib import Path
from typing import Dict, List, Optional

import openai
import toml

from .utils import parse_bash_command, parse_thought, is_finished


class Agent:
    """
    ReAct Agent that executes bash commands based on instructions
    """
    
    def __init__(self, config_path: str = "config.toml"):
        """
        Initialize the agent with configuration
        
        Args:
            config_path: Path to the configuration file
        """
        self.config = self._load_config(config_path)
        self.client = openai.OpenAI()  # Uses OPENAI_API_KEY env var
        self.chat_history: List[Dict] = []
        
    def _load_config(self, config_path: str) -> Dict:
        """Load configuration from TOML file"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return toml.load(f)
        except FileNotFoundError:
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
    
    def _save_trace(self):
        """Save chat history to trace file"""
        trace_file = self.config.get('logging', {}).get('trace_file', './last_run_trace.json')
        
        with open(trace_file, 'w', encoding='utf-8') as f:
            json.dump({
                'timestamp': time.time(),
                'chat_history': self.chat_history,
                'config': self.config
            }, f, indent=2, ensure_ascii=False)
    
    def _execute_command(self, command: str) -> Dict:
        """
        Execute a bash command and return the result
        
        Args:
            command: The bash command to execute
            
        Returns:
            Dictionary containing command output and metadata
        """
        timeout = self.config.get('execution', {}).get('timeout', 30)
        
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            return {
                'command': command,
                'returncode': result.returncode,
                'stdout': result.stdout,
                'stderr': result.stderr,
                'success': result.returncode == 0
            }
            
        except subprocess.TimeoutExpired:
            return {
                'command': command,
                'returncode': -1,
                'stdout': '',
                'stderr': f'Command timed out after {timeout} seconds',
                'success': False
            }
        except Exception as e:
            return {
                'command': command,
                'returncode': -1,
                'stdout': '',
                'stderr': str(e),
                'success': False
            }
    
    def _call_llm(self, messages: List[Dict]) -> str:
        """
        Call the LLM with the given messages
        
        Args:
            messages: List of message dictionaries
            
        Returns:
            LLM response content
        """
        model = self.config.get('agent', {}).get('model', 'gpt-4')
        
        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.1
            )
            return response.choices[0].message.content
        except Exception as e:
            raise RuntimeError(f"LLM call failed: {str(e)}")
    
    def run(self, instruction_file: str) -> bool:
        """
        Main execution loop
        
        Args:
            instruction_file: Path to the instruction markdown file
            
        Returns:
            True if execution completed successfully, False otherwise
        """
        # Read instruction file
        try:
            with open(instruction_file, 'r', encoding='utf-8') as f:
                instruction_content = f.read()
        except FileNotFoundError:
            print(f"Error: Instruction file not found: {instruction_file}")
            return False
        
        # Initialize chat history with system prompt and instruction
        system_prompt = self.config.get('agent', {}).get('system_prompt', '')
        self.chat_history = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Please help me with the following instruction:\n\n{instruction_content}"}
        ]
        
        max_iterations = self.config.get('agent', {}).get('max_iterations', 10)
        
        print(f"Starting Amicus agent with instruction: {instruction_file}")
        print("="*50)
        print(f"Instruction content:\n{instruction_content}")
        print("="*50)
        
        """
        1. 读 instruction.md
        2. 调 agent.run()
        3. **Loop:**
            - LLM Response （包含 <thought></thought> 和 <action></action> ）
            - Parse <action> 中的 bash command
            - 执行 subprocess.run`, 将执行结果反馈给 Agent
            - 重复直到 Agent 输出 <finished> 或达到 max_iterations
        """

        # Main logic
        for iteration in range(max_iterations):
            print(f"\n--- Iteration {iteration + 1}/{max_iterations} ---")
            
            try:
                # Call LLM
                response = self._call_llm(self.chat_history)
                self.chat_history.append({"role": "assistant", "content": response})
                print(f"Agent response:\n{response}")

                # Check if finished
                if is_finished(response):
                    print("\n✅ Task completed successfully!")
                    self._save_trace()
                    return True
                
                # Parse and execute command
                command = parse_bash_command(response)
                if command:
                    print(f"\n🔧 Executing command: {command}")
                    
                    result = self._execute_command(command)
                    
                    # Format result for display
                    if result['success']:
                        print(f"✅ Command succeeded (exit code: {result['returncode']})")
                    else:
                        print(f"❌ Command failed (exit code: {result['returncode']})")
                    
                    if result['stdout']:
                        print(f"📤 stdout:\n{result['stdout']}")
                    if result['stderr']:
                        print(f"📤 stderr:\n{result['stderr']}")
                    
                    # Add result to chat history
                    result_message = f"Command: {command}\n"
                    result_message += f"Exit code: {result['returncode']}\n"
                    if result['stdout']:
                        result_message += f"stdout:\n{result['stdout']}\n"
                    if result['stderr']:
                        result_message += f"stderr:\n{result['stderr']}\n"
                    
                    self.chat_history.append({"role": "user", "content": result_message})
                else:
                    print("⚠️  No command found in response")
                    # Still add a message to continue the conversation
                    self.chat_history.append({
                        "role": "user", 
                        "content": "No command was found in your response. Please provide a command to execute or indicate if the task is finished."
                    })
                
            except Exception as e:
                print(f"❌ Error in iteration {iteration + 1}: {str(e)}")
                self._save_trace()
                return False
        
        print(f"\n⚠️  Maximum iterations ({max_iterations}) reached. Stopping execution.")
        self._save_trace()
        return False
