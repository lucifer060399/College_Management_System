"""Small reusable display helpers."""


def format_percentage(value, decimals=2):
    """Format a numeric percentage consistently for reports."""
    return f"{float(value):.{decimals}f}%"


def print_section(title, width=60):
    """Print a consistently formatted console section heading."""
    print("\n" + "=" * width)
    print(str(title).center(width))
    print("=" * width)
