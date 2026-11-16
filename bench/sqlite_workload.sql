.bail on
.output /dev/null

PRAGMA journal_mode = OFF;
PRAGMA synchronous = OFF;
PRAGMA temp_store = MEMORY;
PRAGMA cache_size = -65536;

CREATE TABLE t (
  id INTEGER PRIMARY KEY,
  a  INTEGER NOT NULL,
  b  INTEGER NOT NULL,
  c  TEXT NOT NULL
);

WITH RECURSIVE seq(x) AS (
  SELECT 1
  UNION ALL
  SELECT x + 1 FROM seq WHERE x < 500000
)
INSERT INTO t
SELECT x, x % 1000, (x * 17) % 100000, printf('row-%08d', x)
FROM seq;

CREATE INDEX idx_t_b ON t(b);
CREATE INDEX idx_t_a ON t(a);

SELECT count(*), sum(b), sum(length(c)) FROM t;
SELECT b, count(*) FROM t GROUP BY b ORDER BY count(*) DESC LIMIT 20;
SELECT sum(a), avg(b), max(c) FROM t WHERE a BETWEEN 100 AND 900;
SELECT count(*) FROM t WHERE b % 97 = 0;
SELECT count(*) FROM t x JOIN t y ON x.b = y.b WHERE x.a < 10 AND y.a < 10;

.output stdout
SELECT 'sqlite workload done';
