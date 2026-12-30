"""Guard the compatibility copy of the native parser, dates and RSS.
The source stays visible and reviewable in both experimental implementations."""
from pathlib import Path
root=Path(__file__).resolve().parent.parent
orig=(root/'blood-port/main.blood').read_text()
expected=orig[:orig.index('priv fn copy_tree')]+orig[orig.index('priv fn template'):orig.index('// Substitute only tokens')]+orig[orig.index('priv fn long_date'):orig.index('priv fn article')]+orig[orig.index('priv fn rss'):orig.index('priv fn generate')]
assert (root/'blood-web-port/shared.blood').read_text()==expected,"Shared parser changed: review the native and framework versions together before rebuilding."
print("Shared parser, dates and RSS match the native reference.")
