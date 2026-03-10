import sqlite3

def execute_sql(sql_command):
    connection = sqlite3.connect(":memory:")  # In-memory database for testing
    cursor = connection.cursor()
    
    try:
        cursor.execute(sql_command)
        connection.commit()
        results = cursor.fetchall()
        return results
    except Exception as e:
        return str(e)
    finally:
        connection.close()

# Example usage
sql_command = """
CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT);
INSERT INTO users (name) VALUES ('Alice');
SELECT * FROM users;
"""
print(execute_sql(sql_command))
