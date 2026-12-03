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

readme = Path(__file__).resolve().parents[1] / 'README.md'
source = readme.read_text(encoding='utf-8')
today = sys.argv[1] if len(sys.argv) > 1 else datetime.now(timezone.utc).date().isoformat()
pattern = r'<!-- QUOTE:START -->\n<!-- QUOTE:STATE (\d+) (\d{4}-\d{2}-\d{2}) -->\n.*?\n<!-- QUOTE:END -->'
match = re.search(pattern, source, flags=re.DOTALL)
if not match:
    raise SystemExit('Quote markers are missing.')
index, previous_date = int(match.group(1)), match.group(2)
if previous_date == today:
    print('Already updated today.')
    raise SystemExit(0)
index = (index + 1) % len(deck)
replacement = f'<!-- QUOTE:START -->\n<!-- QUOTE:STATE {index} {today} -->\n> *{deck[index]}*\n>\n> <sub>Application Security · Engineering mindset</sub>\n<!-- QUOTE:END -->'
readme.write_text(source[:match.start()] + replacement + source[match.end():], encoding='utf-8')
