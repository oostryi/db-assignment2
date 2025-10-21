# Report

## Original unoptimised query

```sql
USE A02; 

EXPLAIN ANALYZE

SELECT
sub_s.id,
sub_s.name,
sub_s.age,
sub_s.gender,
sub_m.math_score,
sub_l.reading_score,
sub_l.writing_score
FROM
(SELECT * FROM students) AS sub_s
JOIN
(SELECT * FROM math_results) AS sub_m
ON sub_s.id = sub_m.id
JOIN
(SELECT * FROM lit_results) AS sub_l
ON sub_s.id = sub_l.id
ORDER BY sub_s.name;
```

```
-> Nested loop inner join  (cost=2.45e+6 rows=1.17e+6) (actual time=3549..23061 rows=1.2e+6 loops=1)
    -> Nested loop inner join  (cost=1.21e+6 rows=1.17e+6) (actual time=3549..13280 rows=1.2e+6 loops=1)
        -> Sort: name  (cost=125538 rows=1.17e+6) (actual time=3546..3725 rows=1.2e+6 loops=1)
            -> Table scan on students  (cost=125538 rows=1.17e+6) (actual time=1.08..1525 rows=1.2e+6 loops=1)
        -> Single-row index lookup on lit_results using PRIMARY (id=students.id)  (cost=0.821 rows=1) (actual time=0.00776..0.00779 rows=1 loops=1.2e+6)
    -> Single-row index lookup on math_results using PRIMARY (id=students.id)  (cost=0.961 rows=1) (actual time=0.00795..0.00798 rows=1 loops=1.2e+6)
```

Total runtime: 23.061 seconds.

## Query optimisation 1

For this optimisation I created indexes on the math_score from math_results. I also rewrote the query a little bit so it doesn't seem to be that messy and doesn't select the whole table everytime it tries to join it.

```sql
USE A02;

CREATE INDEX idx_math ON math_results(math_score);

EXPLAIN ANALYZE

SELECT 
    s.id,
    s.name,
    s.age,
    s.gender,
    m.math_score,
    l.reading_score,
    l.writing_score
FROM students AS s
JOIN math_results AS m USE INDEX (idx_math) ON s.id = m.id
JOIN lit_results AS l ON s.id = l.id
ORDER BY m.math_score;
```

```
-> Nested loop inner join  (cost=2.48e+6 rows=1.26e+6) (actual time=1.79..15503 rows=1.2e+6 loops=1)
    -> Nested loop inner join  (cost=1.36e+6 rows=1.26e+6) (actual time=0.764..7376 rows=1.2e+6 loops=1)
        -> Covering index scan on m using idx_math  (cost=133729 rows=1.26e+6) (actual time=0.598..314 rows=1.2e+6 loops=1)
        -> Single-row index lookup on l using PRIMARY (id=m.id)  (cost=0.868 rows=1) (actual time=0.00568..0.00571 rows=1 loops=1.2e+6)
    -> Single-row index lookup on s using PRIMARY (id=m.id)  (cost=0.786 rows=1) (actual time=0.00657..0.0066 rows=1 loops=1.2e+6)

```

Total runtime: 15.503 seconds.

## Query optimisation 2

This time I tried to tinker with the join sequence and added two CTEs. Also used USE INDEX.

```sql
USE A02;

CREATE INDEX idx_math ON math_results(math_score);

EXPLAIN ANALYZE

WITH 
math_lit_results AS (
	SELECT
		m.id,
		m.math_score,
		l.reading_score,
		l.writing_score
	FROM math_results AS m USE INDEX (idx_math)
    JOIN lit_results AS l ON m.id = l.id
),
student_info AS (
	SELECT 
		s.id,
		s.name,
		s.age,
		s.gender
	FROM students s
)

SELECT 
    si.id,
    si.name,
    si.age,
    si.gender,
    ml.math_score,
    ml.reading_score,
    ml.writing_score
FROM student_info AS si
JOIN math_lit_results AS ml USE INDEX (idx_math) ON si.id = ml.id
ORDER BY ml.math_score;
```

```
-> Nested loop inner join  (cost=2.11e+6 rows=1.26e+6) (actual time=3.89..18483 rows=1.2e+6 loops=1)
    -> Nested loop inner join  (cost=1.15e+6 rows=1.26e+6) (actual time=3.14..9286 rows=1.2e+6 loops=1)
        -> Covering index scan on m using idx_math  (cost=133729 rows=1.26e+6) (actual time=2.58..327 rows=1.2e+6 loops=1)
        -> Single-row index lookup on l using PRIMARY (id=m.id)  (cost=0.706 rows=1) (actual time=0.00727..0.0073 rows=1 loops=1.2e+6)
    -> Single-row index lookup on s using PRIMARY (id=m.id)  (cost=0.657 rows=1) (actual time=0.00747..0.0075 rows=1 loops=1.2e+6)

```

Total time: 18.483 seconds.

The version with USE INDEX seems to slow things down. Here's the result of a query without USE INDEX:

```sql
USE A02;

CREATE INDEX idx_math ON math_results(math_score);

EXPLAIN ANALYZE

WITH 
math_lit_results AS (
	SELECT
		m.id,
		m.math_score,
		l.reading_score,
		l.writing_score
	FROM math_results AS m
    JOIN lit_results AS l ON m.id = l.id
),
student_info AS (
	SELECT 
		s.id,
		s.name,
		s.age,
		s.gender
	FROM students s
)

SELECT 
    si.id,
    si.name,
    si.age,
    si.gender,
    ml.math_score,
    ml.reading_score,
    ml.writing_score
FROM student_info AS si
JOIN math_lit_results AS ml ON si.id = ml.id
ORDER BY ml.math_score;
```

```
-> Nested loop inner join  (cost=2.06e+6 rows=1.26e+6) (actual time=2.34..14493 rows=1.2e+6 loops=1)
    -> Nested loop inner join  (cost=1.13e+6 rows=1.26e+6) (actual time=2.17..7330 rows=1.2e+6 loops=1)
        -> Covering index scan on m using idx_math  (cost=133729 rows=1.26e+6) (actual time=1.95..349 rows=1.2e+6 loops=1)
        -> Single-row index lookup on l using PRIMARY (id=m.id)  (cost=0.688 rows=1) (actual time=0.00562..0.00565 rows=1 loops=1.2e+6)
    -> Single-row index lookup on s using PRIMARY (id=m.id)  (cost=0.636 rows=1) (actual time=0.00577..0.0058 rows=1 loops=1.2e+6)

```

The total time of this query is 14.493 seconds