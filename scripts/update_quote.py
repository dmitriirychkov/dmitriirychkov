"""Rotate original engineering aphorisms without repetition within a cycle."""
from datetime import datetime, timezone
from pathlib import Path
import random
import re
import sys

QUOTES = [
    'A passing test is evidence, not a guarantee.',
    'Security starts where assumptions end.',
    'Every input is a question your code must answer safely.',
    'Trust belongs in the design, not in the default settings.',
    'A smaller attack surface is a simpler system to defend.',
    'Test the boundary, not just the happy path.',
    'A secret in a repository is no longer a secret.',
    'A secure default is a decision made before the incident.',
    'Read the code. Question the assumptions. Verify the behavior.',
    'Least privilege turns trust into an explicit decision.',
    'A vulnerability fixed at design time never reaches production.',
    'Authorization is a promise that every request must keep.',
    'Useful logs explain what happened without exposing what is private.',
    'Automate the repeatable; investigate the unexpected.',
    'A test suite should illuminate risk, not merely count assertions.',
    'A dependency is part of your security boundary.',
    'Secure development begins before the first line of code.',
    'The best error message helps without revealing too much.',
    'An API contract is also a contract about trust.',
    'Complexity deserves scrutiny before it deserves more features.',
    'Measure the behavior you actually need to protect.',
    'Threat modeling makes hidden assumptions visible.',
    'A reproducible failure is a practical opportunity to learn.',
    'Good automation makes quality easier to repeat.',
    'A patch is complete when the fix has been verified.',
    'Security controls need tests as much as features do.',
    'Authentication identifies; authorization decides.',
    'The absence of alerts is not evidence of safety.',
    'Review the code that handles failure, not only success.',
    'Defend the data across its entire lifecycle.',
    'Good engineering makes the safe path the easy path.',
    'An undocumented assumption is an untested requirement.',
    'A meaningful test tells you exactly what failed.',
    'A secure system makes permissions explicit and accountable.',
    'Every external integration introduces a new trust decision.',
    'Validation belongs at the boundary where trust changes.',
    'Testing reveals uncertainty; engineering reduces it.',
    'A reliable build is the foundation of a reliable release.',
    'A security review is a conversation about risk, not blame.',
    'Treat configuration as code and review it accordingly.',
    'An effective alert points toward an actionable decision.',
    'A good rollback plan is part of a good deployment plan.',
    'Protect credentials before you protect the dashboard.',
    'The quality of a test depends on the question it asks.',
    'Make security requirements as concrete as functional requirements.',
    'Observe production carefully; learn from it responsibly.',
    'Prefer verifiable controls to reassuring assumptions.',
    'Software resilience is built through deliberate failure handling.',
    'A code review should uncover risk, not just formatting issues.',
    'The right abstraction makes security easier to reason about.',
    'A useful regression test remembers a lesson the team learned.',
    'Secure delivery requires attention from commit to deployment.',
    'Avoid collecting data you do not need to protect.',
    'Security improves when ownership is clear.',
    'Document the reason for a control, not just its existence.',
    'A well-defined interface reduces room for misunderstanding.',
    'Treat unexpected behavior as a reason to investigate.',
    'The strongest engineering habits survive changing tools.',
    'A trustworthy system can explain its important decisions.',
    'Build systems that fail safely and recover predictably.',
]
# Stable shuffled sequence, first item reserved for initial publication.
rest = QUOTES[1:]
random.Random(674).shuffle(rest)
deck = [QUOTES[0], *rest]
assert len(deck) == len(set(deck)) == 60

from xml.sax.saxutils import escape
import textwrap

quote_file = Path(__file__).resolve().parents[1] / 'panels' / 'quote.svg'
TERMINAL_BG = '<defs><linearGradient id="terminal-fade" gradientUnits="userSpaceOnUse" x1="740" y1="0" x2="985" y2="0"><stop stop-color="#69efb5" stop-opacity=".06"/><stop offset=".40" stop-color="#69efb5" stop-opacity=".24"/><stop offset="1" stop-color="#69efb5" stop-opacity=".42"/></linearGradient><clipPath id="terminal-clip"><rect x="740" y="78" width="245" height="73" rx="3"/></clipPath></defs><g clip-path="url(#terminal-clip)" font-family="DejaVu Sans Mono, monospace" font-size="10" fill="url(#terminal-fade)"><text x="740" y="87">CONTAINER ID   IMAGE       STATUS</text><text x="740" y="99">a1b2c3d4e5f6   postgres:16 Up 3 hours</text><text x="740" y="111">b7c8d9e0f1a2   redis:7     Up 3 hours</text><text x="740" y="123">c2d3e4f5a6b7   nginx      Up 3 hours</text><text x="740" y="135">127.0.0.1:8080-&gt;80/tcp</text><text x="740" y="147">127.0.0.1:5432-&gt;5432/tcp</text></g>'

def render(index, date):
    quote = deck[index]
    lines = textwrap.wrap(quote, width=46)
    height = 126 + 36 * len(lines)
    body = ''.join(f'<text x="56" y="{112 + i*36}" font-family="DejaVu Sans, Arial, sans-serif" font-size="27" font-style="italic" fill="#69efb5">{escape(line)}</text>' for i, line in enumerate(lines))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" viewBox="0 0 1000 {height}" role="img"><title>{escape(quote)}</title><!-- QUOTE:STATE {index} {date} --><rect x="1" y="1" width="998" height="{height-2}" rx="14" fill="#101820" stroke="#243b3d" stroke-width="2"/>{TERMINAL_BG}<rect x="28" y="24" width="5" height="34" rx="2.5" fill="#69efb5"/><text x="48" y="50" font-family="DejaVu Sans, Arial, sans-serif" font-size="23" font-weight="700" fill="#69efb5">06</text><text x="102" y="51" font-family="DejaVu Sans, Arial, sans-serif" font-size="29" font-weight="700" fill="#69efb5">Random Dev Quote</text><path d="M28 73H972" stroke="#243b3d" stroke-width="2"/><rect x="30" y="91" width="5" height="{len(lines)*36}" rx="2.5" fill="#69efb5"/>{body}</svg>'

if __name__ == '__main__':
    today = sys.argv[1] if len(sys.argv) > 1 else datetime.now(timezone.utc).date().isoformat()
    state = re.search(r'<!-- QUOTE:STATE (\d+) (\d{4}-\d{2}-\d{2}) -->', quote_file.read_text(encoding='utf-8'))
    if not state:
        raise SystemExit('Quote state missing.')
    index, previous = int(state.group(1)), state.group(2)
    if previous != today:
        quote_file.write_text(render((index + 1) % len(deck), today), encoding='utf-8')
