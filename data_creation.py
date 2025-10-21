import random
import uuid
import mysql.connector
from faker import Faker


def generate_student_record(fake: Faker) -> tuple:
    """Generate a single student record with UUID id."""
    student_id = str(uuid.uuid4())  # generate UUID string
    name = fake.name()
    age = random.randint(15, 22)
    gender = random.choice(["Male", "Female"])
    math_score = random.randint(0, 100)
    reading_score = random.randint(0, 100)
    writing_score = random.randint(0, 100)

    student_row = (student_id, name, age, gender)
    math_row = (student_id, math_score)
    reading_row = (student_id, reading_score, writing_score)

    return student_row, math_row, reading_row


def insert_students(
    host: str,
    user: str,
    password: str,
    database: str,
    total_rows: int = 3_000_000,
    batch_size: int = 100_000
) -> None:
    """
    Generate and insert synthetic student performance data into MySQL.

    Args:
        host (str): MySQL host
        user (str): MySQL user
        password (str): MySQL password
        database (str): Database name
        total_rows (int): Number of rows to insert
        batch_size (int): Rows per batch insert
    """
    connection = mysql.connector.connect(
        host=host,
        user=user,
        password=password,
        database=database
    )
    cursor = connection.cursor()

    fake = Faker()

    insert_info = """
        INSERT INTO students
        (id, name, age, gender)
        VALUES (%s, %s, %s, %s)
    """

    insert_math = """
            INSERT INTO math_results
            (id, math_score)
            VALUES (%s, %s)
        """

    insert_lit = """
            INSERT INTO lit_results
            (id, reading_score, writing_score)
            VALUES (%s, %s, %s)
        """

    for i in range(0, total_rows, batch_size):
        info_batch = []
        math_batch = []
        lit_batch = []

        for _ in range(batch_size):
            info_row, math_row, lit_row = generate_student_record(fake)
            info_batch.append(info_row)
            math_batch.append(math_row)
            lit_batch.append(lit_row)

        cursor.executemany(insert_info, info_batch)
        cursor.executemany(insert_math, math_batch)
        cursor.executemany(insert_lit, lit_batch)
        connection.commit()

        print(f"Inserted {min(i + batch_size, total_rows)} / {total_rows} rows")

    cursor.close()
    connection.close()
    print("✅ Data insertion complete!")


if __name__ == "__main__":
    insert_students(
        host="127.0.0.1",
        user="root",
        password="MySQL_Student123",
        database="A02",
        total_rows=1_200_000,  # Change here if needed
        batch_size=100_000
    )
