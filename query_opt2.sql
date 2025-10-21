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