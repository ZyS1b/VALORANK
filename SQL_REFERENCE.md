# DuckDB SQL Reference for VALORANK Defense

The project uses DuckDB through Python's `duckdb` package. These queries can also be run in a DuckDB SQL editor after opening `data/vct_reference.duckdb`.

## 1. List tables
```sql
SHOW TABLES;
```

## 2. Inspect player-map schema
```sql
DESCRIBE player_map;
```

If the table name differs, use the table discovered by `SHOW TABLES`; the training script automatically searches for a table containing all required fields.

## 3. Preview selected rows
```sql
SELECT player_id, match_id, rating_all, acs_all, adr_all,
       kills_all, deaths_all, assists_all, kast_all, hs_pct_all,
       fk_all, fd_all
FROM player_map
LIMIT 10;
```

## 4. Inspect target distribution
```sql
SELECT COUNT(*) AS records,
       MIN(rating_all) AS min_rating,
       AVG(rating_all) AS mean_rating,
       MEDIAN(rating_all) AS median_rating,
       MAX(rating_all) AS max_rating
FROM player_map;
```

## 5. Count missing values in important fields
```sql
SELECT
  COUNT(*) AS total_rows,
  COUNT(*) FILTER (WHERE rating_all IS NULL) AS missing_target,
  COUNT(*) FILTER (WHERE acs_all IS NULL) AS missing_acs,
  COUNT(*) FILTER (WHERE adr_all IS NULL) AS missing_adr,
  COUNT(*) FILTER (WHERE kast_all IS NULL) AS missing_kast,
  COUNT(*) FILTER (WHERE hs_pct_all IS NULL) AS missing_headshot
FROM player_map;
```

## 6. Understand repeated players and matches
```sql
SELECT COUNT(DISTINCT player_id) AS unique_players,
       COUNT(DISTINCT match_id) AS unique_matches,
       COUNT(*) AS player_map_rows
FROM player_map;
```

**Defense note:** `player_map` is expected to contain one player-level record for a map in a match. `match_id` and `player_id` are grouping identifiers, not model features. They are used to construct a more realistic held-out evaluation split and are excluded from predictors.
