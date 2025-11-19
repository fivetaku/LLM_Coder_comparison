#!/usr/bin/env python3
"""
site-scout: A beautiful CLI tool for website health monitoring
"""

import asyncio
import random
import sys
from datetime import datetime
from typing import List, Optional
from urllib.parse import urljoin, urlparse

import httpx
import typer
from rich.console import Console
from rich.live import Live
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.table import Table
from rich.text import Text

app = typer.Typer(add_completion=False)
console = Console()


class SiteResult:
    """Data class for site check results"""
    def __init__(self, url: str, status: Optional[int], response_time: Optional[float], error: Optional[str] = None):
        self.url = url
        self.status = status
        self.response_time = response_time
        self.error = error
        self.timestamp = datetime.now()


def create_header() -> Panel:
    """Create the fancy header banner"""
    header_text = Text()
    header_text.append("SITE", style="bold cyan")
    header_text.append(" ", style="white")
    header_text.append("SCOUT", style="bold magenta")
    header_text.append("\n", style="white")
    header_text.append("━" * 40, style="dim cyan")
    header_text.append("\n", style="white")
    header_text.append("Website Health Monitor & Crawler", style="italic dim white")

    return Panel(
        header_text,
        border_style="bright_cyan",
        padding=(1, 2),
    )


def create_results_table(results: List[SiteResult]) -> Table:
    """Create a styled table of results"""
    table = Table(
        title="[bold cyan]Scan Results[/bold cyan]",
        show_header=True,
        header_style="bold magenta",
        border_style="cyan",
        title_style="bold cyan"
    )

    table.add_column("URL", style="white", no_wrap=False, overflow="fold")
    table.add_column("Status", justify="center", style="white", width=10)
    table.add_column("Time (ms)", justify="right", style="white", width=12)
    table.add_column("Health", justify="center", style="white", width=10)

    for result in results:
        if result.error:
            table.add_row(
                result.url,
                "[red]ERROR[/red]",
                "[dim]—[/dim]",
                "[red]✗[/red]"
            )
        else:
            # Color-code status
            if 200 <= result.status < 300:
                status_style = "green"
                health = "[green]✓[/green]"
            elif 300 <= result.status < 400:
                status_style = "yellow"
                health = "[yellow]↻[/yellow]"
            else:
                status_style = "red"
                health = "[red]✗[/red]"

            # Color-code response time
            time_ms = result.response_time * 1000
            if time_ms < 200:
                time_style = "green"
            elif time_ms < 500:
                time_style = "yellow"
            else:
                time_style = "red"

            table.add_row(
                result.url,
                f"[{status_style}]{result.status}[/{status_style}]",
                f"[{time_style}]{time_ms:.0f}[/{time_style}]",
                health
            )

    return table


def create_summary_panel(results: List[SiteResult]) -> Panel:
    """Create summary statistics panel"""
    total = len(results)
    successful = sum(1 for r in results if r.status and 200 <= r.status < 300)
    errors = sum(1 for r in results if r.error or (r.status and r.status >= 400))
    avg_time = sum(r.response_time for r in results if r.response_time) / max(1, sum(1 for r in results if r.response_time))

    summary_text = Text()
    summary_text.append("Total Scanned: ", style="bold white")
    summary_text.append(f"{total}", style="cyan")
    summary_text.append(" │ ", style="dim white")
    summary_text.append("Healthy: ", style="bold white")
    summary_text.append(f"{successful}", style="green")
    summary_text.append(" │ ", style="dim white")
    summary_text.append("Errors: ", style="bold white")
    summary_text.append(f"{errors}", style="red")
    summary_text.append(" │ ", style="dim white")
    summary_text.append("Avg Time: ", style="bold white")
    summary_text.append(f"{avg_time*1000:.0f}ms", style="yellow")

    return Panel(
        summary_text,
        border_style="green" if errors == 0 else "yellow",
        padding=(0, 2),
        title="[bold]Summary[/bold]",
        title_align="left"
    )


async def check_url(url: str, client: httpx.AsyncClient) -> SiteResult:
    """Asynchronously check a single URL"""
    try:
        # Add random delay to simulate real network variance
        await asyncio.sleep(random.uniform(0.3, 1.5))

        start_time = asyncio.get_event_loop().time()
        response = await client.get(url, follow_redirects=True, timeout=10.0)
        end_time = asyncio.get_event_loop().time()

        return SiteResult(
            url=url,
            status=response.status_code,
            response_time=end_time - start_time
        )
    except httpx.TimeoutException:
        return SiteResult(url=url, status=None, response_time=None, error="Timeout")
    except httpx.ConnectError:
        return SiteResult(url=url, status=None, response_time=None, error="Connection failed")
    except Exception as e:
        return SiteResult(url=url, status=None, response_time=None, error=str(e))


def generate_subpages(base_url: str) -> List[str]:
    """Generate mock sub-pages to crawl"""
    common_paths = [
        "/about",
        "/contact",
        "/blog",
        "/products",
        "/services"
    ]

    return [urljoin(base_url, path) for path in common_paths]


async def scan_site(base_url: str) -> List[SiteResult]:
    """Main scanning logic with progress display"""
    results = []

    # Generate URLs to check
    urls = [base_url] + generate_subpages(base_url)

    # Create progress display
    progress = Progress(
        SpinnerColumn(spinner_name="dots", style="cyan"),
        TextColumn("[bold cyan]{task.description}"),
        BarColumn(complete_style="cyan", finished_style="green"),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        TimeElapsedColumn(),
        console=console,
        transient=False
    )

    # Create initial table
    table = Table(
        title="[bold cyan]Scan Results[/bold cyan]",
        show_header=True,
        header_style="bold magenta",
        border_style="cyan",
    )
    table.add_column("URL", style="white", no_wrap=False)
    table.add_column("Status", justify="center", style="white", width=10)
    table.add_column("Time (ms)", justify="right", style="white", width=12)
    table.add_column("Health", justify="center", style="white", width=10)

    async with httpx.AsyncClient() as client:
        with Live(
            Panel(
                progress,
                title="[bold cyan]Scanning in Progress[/bold cyan]",
                border_style="cyan",
                padding=(1, 2)
            ),
            console=console,
            refresh_per_second=10
        ) as live:
            task = progress.add_task(f"[cyan]Scanning {len(urls)} URLs...", total=len(urls))

            for url in urls:
                # Update progress description
                short_url = url if len(url) < 50 else url[:47] + "..."
                progress.update(task, description=f"[cyan]Checking: [white]{short_url}")

                # Check the URL
                result = await check_url(url, client)
                results.append(result)

                # Update progress
                progress.update(task, advance=1)

                # Update live table
                current_table = create_results_table(results)
                live.update(
                    Panel(
                        current_table,
                        title="[bold cyan]Live Results[/bold cyan]",
                        border_style="cyan",
                        padding=(1, 2)
                    )
                )

                # Small delay for visual effect
                await asyncio.sleep(0.1)

    return results


def validate_url(url: str) -> str:
    """Validate and normalize URL"""
    # Add scheme if missing
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url

    # Parse and validate
    try:
        parsed = urlparse(url)
        if not parsed.netloc:
            raise ValueError("Invalid URL format")
        return url
    except Exception:
        raise ValueError(f"Invalid URL: {url}")


@app.command()
def main(
    url: str = typer.Argument(..., help="Target URL to scan"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable verbose output")
):
    """
    🔍 Site Scout - Professional website health monitoring tool

    Scans a website and its sub-pages, checking health status and response times.
    """

    try:
        # Display header
        console.print()
        console.print(create_header())
        console.print()

        # Validate URL
        try:
            validated_url = validate_url(url)
        except ValueError as e:
            console.print(Panel(
                f"[red bold]✗[/red bold] [red]{str(e)}[/red]\n\n"
                f"[dim]Please provide a valid URL (e.g., example.com or https://example.com)[/dim]",
                title="[red bold]Invalid URL[/red bold]",
                border_style="red",
                padding=(1, 2)
            ))
            raise typer.Exit(code=1)

        # Show starting message
        console.print(
            f"[cyan]→[/cyan] Target: [bold white]{validated_url}[/bold white]",
            style="dim"
        )
        console.print()

        # Run the scan
        results = asyncio.run(scan_site(validated_url))

        # Display final results
        console.print()
        console.print(create_results_table(results))
        console.print()
        console.print(create_summary_panel(results))
        console.print()

        # Exit with appropriate code
        errors = sum(1 for r in results if r.error or (r.status and r.status >= 400))
        if errors > 0:
            raise typer.Exit(code=1)

    except KeyboardInterrupt:
        console.print("\n")
        console.print(Panel(
            "[yellow]Scan interrupted by user[/yellow]",
            title="[yellow]⚠ Cancelled[/yellow]",
            border_style="yellow",
            padding=(0, 2)
        ))
        raise typer.Exit(code=130)

    except Exception as e:
        if verbose:
            console.print_exception()
        else:
            console.print()
            console.print(Panel(
                f"[red bold]✗[/red bold] [red]{str(e)}[/red]\n\n"
                f"[dim]Run with --verbose for more details[/dim]",
                title="[red bold]Error[/red bold]",
                border_style="red",
                padding=(1, 2)
            ))
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
