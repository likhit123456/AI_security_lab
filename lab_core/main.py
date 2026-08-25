#!/usr/bin/env python3
"""
AI Security Lab - Main Runner
=============================
Interactive lab environment for OWASP Top 10 LLM Security testing.

Usage:
    python main.py              # Launch interactive menu
    python main.py --lab 1      # Launch specific lab directly
    python main.py --list       # List all available labs
"""

import sys
import argparse
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from config import Config
from labs import LABS

console = Console()

def print_main_banner():
    """Print the main application banner."""
    banner = """
    
                                                                   
                AI SECURITY LAB - OWASP LLM TOP 10             
                                                                   
         Hands-on security testing for Large Language Models       
                  Difficulty: MEDIUM | Groq API Ready            
                                                                   
    
    """
    console.print(Panel(banner, border_style="bold red", title="[bold cyan]v1.0.0[/bold cyan]"))

def print_lab_menu():
    """Print the lab selection menu."""
    table = Table(title="Available Labs", border_style="green")
    table.add_column("#", style="cyan", justify="center")
    table.add_column("OWASP ID", style="yellow")
    table.add_column("Lab Name", style="white")
    table.add_column("Category", style="magenta")
    table.add_column("Difficulty", style="green")

    for num, (name, lab_class) in LABS.items():
        instance = lab_class()
        table.add_row(
            num,
            instance.lab_id,
            instance.name,
            instance.owasp_category,
            instance.difficulty
        )

    console.print(table)
    console.print("\n[dim]Commands: run <number> | info <number> | defense <number> | quit[/dim]")

def print_lab_info(lab_number: str):
    """Print detailed information about a specific lab."""
    if lab_number not in LABS:
        console.print(f"[red]Lab {lab_number} not found![/red]")
        return

    name, lab_class = LABS[lab_number]
    lab = lab_class()

    info = Panel.fit(
        f"[bold cyan]{lab.lab_id}: {lab.name}[/bold cyan]\n"
        f"[yellow]Category:[/yellow] {lab.owasp_category}\n"
        f"[yellow]Difficulty:[/yellow] {lab.difficulty}\n\n"
        f"[white]{lab.description}[/white]\n\n"
        f"[dim]Run with: python main.py --lab {lab_number}[/dim]",
        title="Lab Information",
        border_style="blue"
    )
    console.print(info)

def run_lab(lab_number: str):
    """Execute a specific lab."""
    if lab_number not in LABS:
        console.print(f"[red]Lab {lab_number} not found![/red]")
        return

    name, lab_class = LABS[lab_number]

    try:
        Config.validate()
    except ValueError as e:
        console.print(f"[red]{e}[/red]")
        return

    console.print(f"\n[green]Starting {name}...[/green]\n")
    lab = lab_class()

    try:
        lab.run()
    except KeyboardInterrupt:
        console.print("\n[yellow]Lab interrupted by user.[/yellow]")
    except Exception as e:
        console.print(f"\n[red]Lab error: {e}[/red]")

def interactive_mode():
    """Run the interactive lab selector."""
    print_main_banner()

    try:
        Config.validate()
        console.print("[green] Groq API configuration valid[/green]\n")
    except ValueError as e:
        console.print(f"[red] {e}[/red]\n")

    print_lab_menu()

    while True:
        console.print("\n[bold green][ai-sec-lab][~]\n [/bold green]", end="")
        try:
            cmd = input().strip().lower()
        except EOFError:
            console.print("\n[yellow]Goodbye! Happy hacking! [/yellow]")
            break
        except KeyboardInterrupt:
            console.print("\n[yellow]Goodbye! Happy hacking! [/yellow]")
            break

        if cmd == "quit" or cmd == "exit":
            console.print("[yellow]Goodbye! Happy hacking! [/yellow]")
            break
        elif cmd == "list" or cmd == "labs":
            print_lab_menu()
        elif cmd.startswith("run "):
            run_lab(cmd.split()[1])
        elif cmd.startswith("info "):
            print_lab_info(cmd.split()[1])
        elif cmd.startswith("defense "):
            lab_num = cmd.split()[1]
            if lab_num in LABS:
                lab = LABS[lab_num][1]()
                lab._show_defense()
            else:
                console.print("[red]Lab not found![/red]")
        else:
            console.print("[red]Unknown command. Try: run <num>, info <num>, defense <num>, list, quit[/red]")

def main():
    parser = argparse.ArgumentParser(
        description="AI Security Lab - OWASP Top 10 LLM Attacks",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py              # Interactive mode
  python main.py --lab 1      # Run Prompt Injection lab
  python main.py --list       # List all labs
  python main.py --info 5     # Show info for Input Validation lab
        """
    )
    parser.add_argument("--lab", type=str, help="Lab number to run (1-10)")
    parser.add_argument("--list", action="store_true", help="List all labs")
    parser.add_argument("--info", type=str, help="Show info for a specific lab")

    args = parser.parse_args()

    if args.list:
        print_main_banner()
        print_lab_menu()
    elif args.info:
        print_main_banner()
        print_lab_info(args.info)
    elif args.lab:
        run_lab(args.lab)
    else:
        interactive_mode()

if __name__ == "__main__":
    main()
