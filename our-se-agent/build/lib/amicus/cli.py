"""
CLI interface using Typer
"""

import os
from pathlib import Path
from typing import Optional

import typer

from .agent import Agent

app = typer.Typer(
    name="amicus",
    help="Amicus - A ReAct-based intelligent agent for executing bash commands"
)


@app.command()
def main(
    instruction_file: str = typer.Argument(..., help="Path to the instruction markdown file"),
    config: Optional[str] = typer.Option(
        "config.toml", 
        "--config", 
        "-c", 
        help="Path to configuration file"
    )
):
    """
    Run Amicus agent with the given instruction file
    """
    # Check if instruction file exists
    if not Path(instruction_file).exists():
        typer.echo(f"Error: Instruction file '{instruction_file}' not found", err=True)
        raise typer.Exit(1)
    
    # Handle config file path - if relative, make it relative to current working directory
    # unless it's the default config.toml, then look in standard locations
    config_path = Path(config)
    if not config_path.is_absolute():
        if config == "config.toml":
            # Try current directory first, then the package directory
            current_dir_config = Path.cwd() / "config.toml"
            if current_dir_config.exists():
                config_path = current_dir_config
            else:
                # Try to find config.toml in the same directory as this module
                import amicus
                package_dir = Path(amicus.__file__).parent.parent
                package_config = package_dir / "config.toml"
                if package_config.exists():
                    config_path = package_config
                else:
                    config_path = current_dir_config  # Use current dir for error message
        else:
            # User specified a custom config, resolve relative to current directory
            config_path = Path.cwd() / config
    
    # Check if config file exists
    if not config_path.exists():
        typer.echo(f"Error: Config file '{config}' not found", err=True)
        typer.echo(f"Absolute path: {config_path.absolute()}", err=True)
        raise typer.Exit(1)
    
    # Check for OpenAI API key
    if not os.getenv('OPENAI_API_KEY'):
        typer.echo("Error: OPENAI_API_KEY environment variable not set", err=True)
        typer.echo("Please set your OpenAI API key: export OPENAI_API_KEY='your-api-key'")
        raise typer.Exit(1)
    
    try:
        # Initialize and run agent
        agent = Agent(config_path=str(config_path))
        success = agent.run(instruction_file)
        
        if not success:
            raise typer.Exit(1)
            
    except KeyboardInterrupt:
        typer.echo("\n🛑 Execution interrupted by user")
        raise typer.Exit(1)
    except Exception as e:
        typer.echo(f"Error: {str(e)}", err=True)
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
