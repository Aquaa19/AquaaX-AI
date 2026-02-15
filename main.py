# main.py
import os
import sys
from rich.console import Console
from rich.panel import Panel
from rich.live import Live
from rich.table import Table
from rich.markdown import Markdown
from agent.core import AquaaXAgent

console = Console()
agent = AquaaXAgent()

def run_cli():
    console.print(Panel("[bold blue]AquaaX Private Agent[/bold blue]\n[dim]Hardware: Lenovo LOQ | GPU: RTX 5060[/dim]", border_style="blue"))
    
    while True:
        try:
            user_input = console.input("\n[bold green]Aqua[/bold green] > ")
            if user_input.lower() in ["exit", "quit"]:
                break

            with console.status("[bold yellow]AquaaX is thinking...", spinner="dots"):
                final_answer = ""
                
                # Iterate through the logic chain
                for update in agent.handle_query_iterative(user_input):
                    if update["type"] == "step_update":
                        # Create a "Logic Step" box
                        step_table = Table(show_header=False, box=None)
                        step_table.add_row(f"[bold cyan]Step {update['step_num']}:[/bold cyan]", f"[italic]{update['system']}[/italic]")
                        
                        thought_panel = Panel(
                            f"[bold white]Thought:[/bold white] {update['thought']}\n"
                            f"[bold blue]Plan:[/bold blue] {', '.join(update['plan'])}",
                            title=f"Logic Chain",
                            border_style="cyan",
                            padding=(0, 1)
                        )
                        console.print(thought_panel)
                        console.print(step_table)
                        console.print("-" * 30)

                    elif update["type"] == "answer":
                        final_answer = update["content"]

            # Output the Final Result
            if final_answer:
                console.print("\n[bold magenta]AquaaX[/bold magenta] >")
                console.print(Markdown(final_answer))
                console.print("=" * 50)

        except KeyboardInterrupt:
            break

if __name__ == "__main__":
    run_cli()