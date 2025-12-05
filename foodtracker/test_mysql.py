
import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_mysql_connection():
    print("🔍 Testing MySQL connection...")
    
    db_config = {
        'host': os.getenv('MYSQL_HOST', 'localhost'),
        'user': os.getenv('MYSQL_USER', 'root'),
        'password': os.getenv('MYSQL_PASSWORD', 'root'),
        'database': os.getenv('MYSQL_DATABASE', 'food_tracker')
    }
    
    print(f"📋 Connection details:")
    print(f"   Host: {db_config['host']}")
    print(f"   User: {db_config['user']}")
    print(f"   Database: {db_config['database']}")
    print(f"   Password: {'*' * len(db_config['password']) if db_config['password'] else 'Empty'}")
    
    try:
        # First try without database (to check if MySQL is running)
        test_config = db_config.copy()
        test_config.pop('database')
        
        print("\n🔗 Step 1: Testing basic MySQL connection...")
        conn = mysql.connector.connect(**test_config)
        print("✅ Basic MySQL connection successful!")
        
        # Check if database exists
        cursor = conn.cursor()
        cursor.execute("SHOW DATABASES LIKE 'food_tracker'")
        result = cursor.fetchone()
        
        if result:
            print("✅ Database 'food_tracker' exists!")
        else:
            print("❌ Database 'food_tracker' does not exist. Creating it...")
            cursor.execute("CREATE DATABASE food_tracker")
            print("✅ Database 'food_tracker' created!")
        
        cursor.close()
        conn.close()
        
        # Now test connection with database
        print("\n🔗 Step 2: Testing connection with database...")
        conn = mysql.connector.connect(**db_config)
        print("✅ Database connection successful!")
        conn.close()
        
        return True
        
    except Error as e:
        print(f"❌ MySQL Connection Error: {e}")
        print("\n🔧 Troubleshooting tips:")
        
        if "Access denied" in str(e):
            print("   • Wrong username or password")
            print("   • Check your MySQL credentials")
        elif "Can't connect" in str(e):
            print("   • MySQL service might not be running")
            print("   • Check if MySQL is installed and running")
        elif "Unknown database" in str(e):
            print("   • Database doesn't exist")
            print("   • Create the database in MySQL Workbench")
        
        return False

if __name__ == "__main__":
    test_mysql_connection()