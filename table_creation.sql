DROP DATABASE IF EXISTS A02;
CREATE DATABASE A02;
USE A02;

CREATE TABLE students (
	id CHAR(36) PRIMARY KEY,
    name VARCHAR(255),
    age INT,
    gender VARCHAR(8)
);

CREATE TABLE math_results(
	id CHAR(36) PRIMARY KEY,
    math_score INT
);

CREATE TABLE lit_results(
	id CHAR(36) PRIMARY KEY,
    reading_score INT,
    writing_score INT
);
