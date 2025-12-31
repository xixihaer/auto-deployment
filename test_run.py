import sqlite3
import os
from agent import DeploymentAgent

def setup_db():
    db_file = "test_db.sqlite"
    if os.path.exists(db_file):
        os.remove(db_file)
        
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, email TEXT)")
    cursor.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER, amount REAL)")
    
    # Insert data
    cursor.execute("INSERT INTO users (id, name, email) VALUES (1, 'Alice', 'alice@example.com')")
    cursor.execute("INSERT INTO users (id, name, email) VALUES (2, 'Bob', 'bob@example.com')")
    cursor.execute("INSERT INTO orders (id, user_id, amount) VALUES (101, 1, 50.0)")
    cursor.execute("INSERT INTO orders (id, user_id, amount) VALUES (102, 1, 75.0)")
    cursor.execute("INSERT INTO orders (id, user_id, amount) VALUES (103, 2, 20.0)")
    
    conn.commit()
    conn.close()
    print("Test database setup complete.")

def run_test():
    setup_db()
    
    print("\nRunning Agent Test...")
    # Use config_test.yaml
    agent = DeploymentAgent("config_test.yaml")
    
    # Simulate user input
    # The MockLLM is now hardcoded to return 1=1 for users and orders
    user_input = "Deploy all data for users and orders"
    
    script = agent.generate_deployment_script(user_input)
    print("\nGenerated Script:")
    print(script)
    
    # Verification
    # Should export all users (2 rows) and all orders (3 rows)
    assert "INSERT INTO `users`" in script
    assert "'Alice'" in script
    assert "'Bob'" in script
    assert "INSERT INTO `orders`" in script
    assert "50.0" in script
    assert "20.0" in script
    print("\nTest Passed!")

if __name__ == "__main__":
    run_test()
