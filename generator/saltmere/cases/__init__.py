"""One file per case, in the order they are played."""

from . import atlas, goose, ladder, storm, twins

CASES = (goose.CASE, storm.CASE, atlas.CASE, twins.CASE, ladder.CASE)
