# Tunnel Watch

A junior analyst flags a spike in DNS queries to `swvendor.io` --
dozens of lookups an hour from one workstation, all short, all
boring: `check`, `ping`, `poll`, `v2`. It's the software update
client. It's always been noisy. It's not the story.

The story is sitting three rows further down the same log, from the
same workstation, to a domain nobody in IT recognizes: queries for
subdomains that look like nothing a human would ever type -- twenty
characters of uppercase letters and digits, no two the same, one
after another, seconds apart.

DNS wasn't built to carry data out of a network. It was built to carry
names. Somebody found a gap between those two facts and has been
walking a file out through it, one query at a time, since before your
shift started.

Northbeacon's job isn't just to notice the gap. It's to read every
query closely enough to rebuild what went through it.
