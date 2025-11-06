"""
Database'ni yangilash skrip
Yangi ustunlarni qo'shish
"""
import sqlite3
import os

DB_PATH = "data/products.db"

def update_database():
    """Database'ga yangi ustunlar qo'shish"""
    if not os.path.exists(DB_PATH):
        print("❌ Database topilmadi!")
        return
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # previous_price ustunini qo'shish
        cursor.execute("ALTER TABLE products ADD COLUMN previous_price REAL DEFAULT 0")
        print("✅ previous_price ustuni qo'shildi")
    except Exception as e:
        print(f"⚠️ previous_price: {e}")
    
    try:
        # cheapest_price ustunini qo'shish
        cursor.execute("ALTER TABLE products ADD COLUMN cheapest_price REAL DEFAULT 0")
        print("✅ cheapest_price ustuni qo'shildi")
    except Exception as e:
        print(f"⚠️ cheapest_price: {e}")
    
    try:
        # switch_price ustunini qo'shish
        cursor.execute("ALTER TABLE products ADD COLUMN switch_price REAL DEFAULT 0")
        print("✅ switch_price ustuni qo'shildi")
    except Exception as e:
        print(f"⚠️ switch_price: {e}")
    
    conn.commit()
    conn.close()
    
    print("\n✅ Database muvaffaqiyatli yangilandi!")

if __name__ == "__main__":
    update_database()