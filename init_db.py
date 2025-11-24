import mysql.connector
import os

def init_db():
    try:
        # Connect to MySQL server (assuming localhost and default port)
        # First connect without database to create it
        mydb = mysql.connector.connect(
            host="localhost",
            user="gleca",
            password="Gle1245!"
        )
        cursor = mydb.cursor()
        
        # Read schema file
        with open('schema.sql', 'r') as f:
            schema = f.read()
            
        # Execute schema commands
        # Split by semicolon to execute individual statements
        commands = schema.split(';')
        for command in commands:
            if command.strip():
                cursor.execute(command)
                
        mydb.commit()
        print("Database initialized successfully.")
        
    except mysql.connector.Error as err:
        print(f"Error: {err}")
    finally:
        if 'mydb' in locals() and mydb.is_connected():
            cursor.close()
            mydb.close()

if __name__ == "__main__":
    init_db()
