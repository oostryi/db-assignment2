USE A02;

DROP INDEX idx_math ON math_results;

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