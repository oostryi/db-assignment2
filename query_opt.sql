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