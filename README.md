# Tiny Checkers

A deterministic English draughts engine for the make.fun ladder. It uses bitboards and iterative-deepening alpha-beta search with a fixed node budget and forced-capture quiescence.

With `KIT` set to the unpacked competition kit, run the practice grade from this directory.

    node "$KIT/cli/makefun.mjs" grade-local --kit "$KIT" --bot "$PWD" --driver process --instances 1
