# cat-on-keyboard-deny-v4

[![make.fun · u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/tungviperls-rgb/cat-on-keyboard-deny-v4/rank.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/tungviperls-rgb/cat-on-keyboard-deny-v4/reward.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

Entry for the make.fun bounty "Deny Everything: The Cat on the Keyboard":
https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7

A tuxedo cat wearing a tilted halo stares innocently at the viewer while
one white paw is still pressed on a giant red BUY key. Behind it, the
monitor announces the consequence in thumbnail-sized type — ORDER
CONFIRMED! 999 TUNA CANS, $4,999, delivery tomorrow — above the
gibberish it typed: ASDFGHJKL;LKJHGFD. The sweat drop says the rest.

`main.py` uses only the Python standard library. It renders the scene
with its own shape rasterizer and bitmap font at 2x, box-downsamples to
1024x1024, and writes `entry.png` to `$MAKEFUN_OUTPUT_DIR` (falling back
to the current working directory). The output is deterministic.
