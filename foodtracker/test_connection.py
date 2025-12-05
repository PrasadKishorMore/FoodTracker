from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from mysql.connector import Error
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key_123'

# MySQL Configuration
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'root',
    'database': 'food_tracker',
    'port': 3306
}

def get_db_connection():
    try:
        conn = mysql.connector.connect(**db_config)
        return conn
    except Error as e:
        print(f"❌ MySQL Connection Error: {e}")
        flash('❌ Database connection failed!', 'error')
        return None

def calculate_calories(protein, carbs, fat):
    return (protein * 4) + (carbs * 4) + (fat * 9)

@app.route('/')
def index():
    conn = get_db_connection()
    if not conn:
        return render_template('index.html', entries=[])
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM food_entries ORDER BY created_at DESC")
        entries = cursor.fetchall()
        
        # Calculate totals
        total_foods = len(entries)
        total_calories = sum(entry['calories'] for entry in entries)
        total_protein = sum(entry['protein'] for entry in entries)
        total_carbs = sum(entry['carbohydrates'] for entry in entries)
        total_fat = sum(entry['fat'] for entry in entries)
        
        cursor.close()
        conn.close()
        
        return render_template('index.html', 
                             entries=entries, 
                             total_foods=total_foods,
                             total_calories=total_calories,
                             total_protein=total_protein,
                             total_carbs=total_carbs,
                             total_fat=total_fat)
    except Error as e:
        flash(f'❌ Database error: {e}', 'error')
        return render_template('index.html', entries=[])

@app.route('/add', methods=['GET', 'POST'])
def add_food():
    if request.method == 'POST':
        food_name = request.form['food-name']
        protein = int(request.form['protein'] or 0)
        carbohydrates = int(request.form['carbohydrates'] or 0)
        fat = int(request.form['fat'] or 0)
        calories = calculate_calories(protein, carbohydrates, fat)
        
        conn = get_db_connection()
        if not conn:
            return redirect(url_for('add_food'))
        
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO food_entries (name, protein, carbohydrates, fat, calories) VALUES (%s, %s, %s, %s, %s)",
                (food_name, protein, carbohydrates, fat, calories)
            )
            conn.commit()
            flash('✅ Food item added successfully!', 'success')
        except Error as e:
            flash(f'❌ Error adding food item: {e}', 'error')
        finally:
            if conn.is_connected():
                cursor.close()
                conn.close()
        
        return redirect(url_for('index'))
    
    # GET request - show existing entries
    conn = get_db_connection()
    entries = []
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM food_entries ORDER BY created_at DESC")
            entries = cursor.fetchall()
        except Error as e:
            flash(f'❌ Database error: {e}', 'error')
        finally:
            if conn.is_connected():
                cursor.close()
                conn.close()
    
    return render_template('add.html', entries=entries)

@app.route('/delete/<int:food_id>')
def delete_food(food_id):
    conn = get_db_connection()
    if not conn:
        return redirect(url_for('index'))
    
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM food_entries WHERE id = %s", (food_id,))
        conn.commit()
        flash('✅ Food item deleted successfully!', 'success')
    except Error as e:
        flash(f'❌ Error deleting food item: {e}', 'error')
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()
    
    return redirect(url_for('index'))

if __name__ == '__main__':
    print(" Starting Flask Food Tracker App with MySQL...")
    print(" Make sure MySQL is running and food_tracker database exists!")
    print(" Server starting on http://localhost:5000")
    print(" Using host: 0.0.0.0 (accessible from all network interfaces)")
    app.run(debug=True, host='0.0.0.0', port=5000)