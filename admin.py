"""
O'zingizni admin qilish
"""
import sqlite3

# O'zingizning Telegram ID'ingiz
YOUR_USER_ID = 2511977  # BU YERNI O'ZGARTIRING!

db_path = "data/products.db"

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Admin qilish
cursor.execute("UPDATE users SET is_admin = 1 WHERE user_id = ?", (YOUR_USER_ID,))
conn.commit()

print(f"✅ User {YOUR_USER_ID} admin qilindi!")

# Tekshirish
cursor.execute("SELECT user_id, username, is_admin FROM users WHERE user_id = ?", (YOUR_USER_ID,))
user = cursor.fetchone()

if user:
    print(f"📊 User ID: {user[0]}")
    print(f"👤 Username: {user[1]}")
    print(f"👑 Admin: {'Ha' if user[2] else 'Yo\'q'}")
else:
    print("❌ User topilmadi! Avval botga /start buyrug'ini yuboring.")

conn.close()