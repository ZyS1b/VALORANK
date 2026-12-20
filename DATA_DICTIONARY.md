# VALORANK Data Dictionary

The scoring pipeline requires ACS, ADR, KAST, first kills, first deaths, and deaths. Kills and assists are retained as supporting fields for descriptive analysis.

- ACS: Average Combat Score.
- ADR: Average Damage per Round.
- KAST: percentage of rounds with a Kill, Assist, Survived, or was Traded.
- FK: First kills.
- FD: First deaths.
- Opening differential: FK − FD.
- Deaths: total player deaths in the map.
- VALORANK: weighted average of four empirical percentile dimensions, bounded by 0 and 1.

Percentiles are fitted on the VCT training partition and reused unchanged for held-out evaluation and Tracker.gg testing.
