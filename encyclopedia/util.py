import re
from pathlib import Path


ENTRY_DIR = Path(__file__).resolve().parent.parent / 'entries'




def list_entries():
    """Return a list of all names of encyclopedia entries."""
    if not ENTRY_DIR.exists():
        return []
    files = [p.name for p in ENTRY_DIR.iterdir() if p.suffix == '.md']
    # Strip .md extension
    return sorted([re.sub(r'\.md$', '', f) for f in files])


def save_entry(title: str, content: str) -> None:
    """Save an encyclopedia entry, given its title and Markdown content.

    If an existing entry with the same title (case-insensitive) exists, it will be overwritten.
    """
    ENTRY_DIR.mkdir(parents=True, exist_ok=True)
    filename = ENTRY_DIR / f"{title}.md"
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)



def autolink_content(content: str) -> str:
    """Convert wiki-style shorthand links like [Python] into
    explicit markdown links [Python](/wiki/Python) when an entry
    with that title exists (case-insensitive).

    This leaves existing markdown links (e.g. [text](url)) unchanged.
    """
    entries = list_entries()

    # regex: match [label] that is NOT immediately followed by (
    pattern = re.compile(r"\[([^\]]+)\](?!\()")

    def repl(match):
        label = match.group(1)
        # find case-insensitive match in entries
        for e in entries:
            if e.lower() == label.lower():
                # Use the stored entry name for the URL to preserve original casing/spaces
                return f'[{label}](/wiki/{e})'
        # no match, leave unchanged
        return match.group(0)

    return pattern.sub(repl, content)


def get_entry(title: str):
    """Retrieve an encyclopedia entry by its title. If no such entry exists, return None."""
    if not ENTRY_DIR.exists():
        return None
    # Case-insensitive search for the file
    for p in ENTRY_DIR.iterdir():
        if p.suffix == '.md' and p.stem.lower() == title.lower():
            return p.read_text(encoding='utf-8')
    return None