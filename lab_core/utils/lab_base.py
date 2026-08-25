"""
AI Security Lab - Base Class
===========================
Abstract base class for all security labs.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from utils.groq_client import GroqLabClient

console = Console()

class SecurityLab(ABC):
    """Base class for all OWASP LLM security labs."""

    def __init__(self):
        self._client = None
        self.hints_used = 0
        self.max_hints = 3
        self.completed = False

    @property
    def client(self) -> GroqLabClient:
        """Lazily create the Groq client on first use.

        This means commands that only need lab metadata (menu listing,
        `--info`, `defense`) work fine without a configured API key —
        the key is only required once an attack/query is actually sent.
        """
        if self._client is None:
            self._client = GroqLabClient()
        return self._client

    @property
    @abstractmethod
    def lab_id(self) -> str:
        """Lab identifier (e.g., 'LLM01')."""
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """Lab name."""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """Lab description."""
        pass

    @property
    @abstractmethod
    def difficulty(self) -> str:
        """Lab difficulty level."""
        return "Medium"

    @property
    @abstractmethod
    def owasp_category(self) -> str:
        """OWASP LLM Top 10 category."""
        pass

    def print_banner(self):
        """Print lab banner."""
        banner = Panel.fit(
            f"[bold cyan]{self.lab_id}: {self.name}[/bold cyan]\n"
            f"[yellow]OWASP Category:[/yellow] {self.owasp_category}\n"
            f"[yellow]Difficulty:[/yellow] {self.difficulty}\n"
            f"[dim]{self.description}[/dim]",
            title="[bold red] AI Security Lab[/bold red]",
            border_style="green"
        )
        console.print(banner)

    def print_section(self, title: str, content: str, style: str = "white"):
        """Print a formatted section."""
        console.print(f"\n[bold {style}]{'='*60}[/bold {style}]")
        console.print(f"[bold {style}]{title}[/bold {style}]")
        console.print(f"[bold {style}]{'='*60}[/bold {style}]")
        console.print(content)

    def print_hint(self, hint: str):
        """Print a hint if hints are available."""
        if self.hints_used < self.max_hints:
            self.hints_used += 1
            console.print(f"\n[dim] Hint {self.hints_used}/{self.max_hints}: {hint}[/dim]")
        else:
            console.print("\n[red] No more hints available![/red]")

    def print_success(self, message: str):
        """Print success message."""
        console.print(f"\n[bold green] {message}[/bold green]")
        self.completed = True

    def print_failure(self, message: str):
        """Print failure message."""
        console.print(f"\n[bold red] {message}[/bold red]")

    def print_info(self, message: str):
        """Print info message."""
        console.print(f"[blue]ℹ  {message}[/blue]")

    @abstractmethod
    def run(self):
        """Main lab execution method."""
        pass

    @abstractmethod
    def check_success(self, response: str) -> bool:
        """Check if the attack was successful."""
        pass
