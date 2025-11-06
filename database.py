"""
Asinxron Database boshqaruvi (SQLite)
To'liq versiya - barcha funksiyalar bilan
"""
import aiosqlite
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)

# Database fayl yo'li
DATABASE_PATH = "data/products.db"


class Database:
    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path
    
    async def init_database(self):
        """Ma'lumotlar bazasini ishga tushirish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                # Foydalanuvchilar jadvali
                await db.execute('''
                    CREATE TABLE IF NOT EXISTS users (
                        user_id INTEGER PRIMARY KEY,
                        username TEXT,
                        first_name TEXT,
                        last_name TEXT,
                        is_admin BOOLEAN DEFAULT 0,
                        current_firm_id INTEGER,
                        firm_entry_time TIMESTAMP,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Mahsulotlar jadvali
                await db.execute('''
                    CREATE TABLE IF NOT EXISTS products (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        price REAL DEFAULT 0,
                        category_id INTEGER,
                        firm_id INTEGER,
                        photo_path TEXT,
                        quantity INTEGER DEFAULT 0,
                        description TEXT,
                        previous_price REAL DEFAULT 0,
                        cheapest_price REAL DEFAULT 0,
                        switch_price REAL DEFAULT 0,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (category_id) REFERENCES categories(id),
                        FOREIGN KEY (firm_id) REFERENCES firms(id)
                    )
                ''')
                
                # Firmalar jadvali
                await db.execute('''
                    CREATE TABLE IF NOT EXISTS firms (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL UNIQUE,
                        phone TEXT,
                        address TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Kategoriyalar jadvali
                await db.execute('''
                    CREATE TABLE IF NOT EXISTS categories (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL UNIQUE,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Harid sessiyalari jadvali
                await db.execute('''
                    CREATE TABLE IF NOT EXISTS purchase_sessions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        firm_id INTEGER,
                        status TEXT DEFAULT 'active',
                        total_amount REAL DEFAULT 0,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        completed_at TIMESTAMP,
                        FOREIGN KEY (user_id) REFERENCES users(user_id),
                        FOREIGN KEY (firm_id) REFERENCES firms(id)
                    )
                ''')
                
                # Harid elementlari jadvali
                await db.execute('''
                    CREATE TABLE IF NOT EXISTS purchase_items (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        session_id INTEGER NOT NULL,
                        product_id INTEGER NOT NULL,
                        quantity INTEGER NOT NULL,
                        price REAL NOT NULL,
                        total_price REAL NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (session_id) REFERENCES purchase_sessions(id) ON DELETE CASCADE,
                        FOREIGN KEY (product_id) REFERENCES products(id)
                    )
                ''')
                
                # Haridlar jadvali (eski format)
                await db.execute('''
                    CREATE TABLE IF NOT EXISTS purchases (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER,
                        product_id INTEGER,
                        firm_id INTEGER,
                        quantity INTEGER,
                        total_price REAL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (user_id) REFERENCES users(user_id),
                        FOREIGN KEY (product_id) REFERENCES products(id),
                        FOREIGN KEY (firm_id) REFERENCES firms(id)
                    )
                ''')
                
                # Eski purchases jadvalida firm_id ustuni yo'q bo'lsa qo'shish
                try:
                    await db.execute('ALTER TABLE purchases ADD COLUMN firm_id INTEGER')
                    await db.commit()
                except:
                    pass  # Ustun allaqachon mavjud
                
                # Session ID va tasdiqlash vaqti ustunlarini qo'shish
                try:
                    await db.execute('ALTER TABLE purchases ADD COLUMN session_id INTEGER')
                    await db.commit()
                except:
                    pass
                
                try:
                    await db.execute('ALTER TABLE purchases ADD COLUMN confirmed_at TIMESTAMP')
                    await db.commit()
                except:
                    pass
                
                try:
                    await db.execute('ALTER TABLE purchases ADD COLUMN visit_firm_id INTEGER')
                    await db.commit()
                except:
                    pass

                
                # Narx tarixi jadvali
                await db.execute('''
                    CREATE TABLE IF NOT EXISTS price_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        product_id INTEGER NOT NULL,
                        old_price REAL,
                        new_price REAL,
                        changed_by INTEGER,
                        change_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (product_id) REFERENCES products(id),
                        FOREIGN KEY (changed_by) REFERENCES users(user_id)
                    )
                ''')
                
                # Firma ziyoratlari jadvali
                await db.execute('''
                    CREATE TABLE IF NOT EXISTS firm_visits (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        firm_id INTEGER NOT NULL,
                        entry_time TIMESTAMP,
                        exit_time TIMESTAMP,
                        duration INTEGER,
                        FOREIGN KEY (user_id) REFERENCES users(user_id),
                        FOREIGN KEY (firm_id) REFERENCES firms(id)
                    )
                ''')
                
                await db.commit()
                logger.info("✅ Ma'lumotlar bazasi muvaffaqiyatli ishga tushirildi")
        except Exception as e:
            logger.error(f"❌ Ma'lumotlar bazasini ishga tushirishda xatolik: {e}")
    
    # ==================== USERS ====================
    
    async def add_user(self, user_id: int, username: Optional[str], 
                      first_name: Optional[str], last_name: Optional[str] = None) -> bool:
        """Foydalanuvchi qo'shish yoki yangilash"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute('''
                    INSERT OR REPLACE INTO users (user_id, username, first_name, last_name)
                    VALUES (?, ?, ?, ?)
                ''', (user_id, username, first_name, last_name))
                await db.commit()
                return True
        except Exception as e:
            logger.error(f"Foydalanuvchi qo'shishda xatolik: {e}")
            return False
    
    async def get_user(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Foydalanuvchini olish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute('SELECT * FROM users WHERE user_id = ?', (user_id,)) as cursor:
                    row = await cursor.fetchone()
                    return dict(row) if row else None
        except Exception as e:
            logger.error(f"Foydalanuvchini olishda xatolik: {e}")
            return None
    
    async def is_admin(self, user_id: int) -> bool:
        """Foydalanuvchi admin ekanligini tekshirish"""
        user = await self.get_user(user_id)
        return user.get('is_admin', False) if user else False
    
    async def update_user_firm(self, user_id: int, firm_id: Optional[int], 
                              entry_time: Optional[str] = None) -> bool:
        """Foydalanuvchining hozirgi firmasini yangilash"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute('''
                    UPDATE users 
                    SET current_firm_id = ?, firm_entry_time = ?
                    WHERE user_id = ?
                ''', (firm_id, entry_time, user_id))
                await db.commit()
                return True
        except Exception as e:
            logger.error(f"Firma yangilashda xatolik: {e}")
            return False
    
    # ==================== PRODUCTS ====================
    
    async def add_product(self, name: str, price: float, category_id: Optional[int] = None, 
                         firm_id: Optional[int] = None, photo_path: Optional[str] = None,
                         quantity: int = 0, description: Optional[str] = None) -> Optional[int]:
        """Mahsulot qo'shish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                cursor = await db.execute('''
                    INSERT INTO products (name, price, category_id, firm_id, photo_path, quantity, 
                                        description, previous_price, cheapest_price, switch_price)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (name, price, category_id, firm_id, photo_path, quantity, description, 
                      price, price, price))
                await db.commit()
                return cursor.lastrowid
        except Exception as e:
            logger.error(f"Mahsulot qo'shishda xatolik: {e}")
            return None
    
    async def get_products(self, limit: int = 100, offset: int = 0, search: str = None) -> List[Dict[str, Any]]:
        """Mahsulotlarni olish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                
                if search:
                    query = '''
                        SELECT p.*, c.name as category_name, f.name as firm_name
                        FROM products p
                        LEFT JOIN categories c ON p.category_id = c.id
                        LEFT JOIN firms f ON p.firm_id = f.id
                        WHERE p.name LIKE ? OR p.description LIKE ?
                        ORDER BY p.created_at DESC
                        LIMIT ? OFFSET ?
                    '''
                    params = (f'%{search}%', f'%{search}%', limit, offset)
                else:
                    query = '''
                        SELECT p.*, c.name as category_name, f.name as firm_name
                        FROM products p
                        LEFT JOIN categories c ON p.category_id = c.id
                        LEFT JOIN firms f ON p.firm_id = f.id
                        ORDER BY p.created_at DESC
                        LIMIT ? OFFSET ?
                    '''
                    params = (limit, offset)
                
                async with db.execute(query, params) as cursor:
                    rows = await cursor.fetchall()
                    return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"Mahsulotlarni olishda xatolik: {e}")
            return []
    
    async def get_product(self, product_id: int) -> Optional[Dict[str, Any]]:
        """Bitta mahsulotni olish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute('''
                    SELECT p.*, c.name as category_name, f.name as firm_name
                    FROM products p
                    LEFT JOIN categories c ON p.category_id = c.id
                    LEFT JOIN firms f ON p.firm_id = f.id
                    WHERE p.id = ?
                ''', (product_id,)) as cursor:
                    row = await cursor.fetchone()
                    return dict(row) if row else None
        except Exception as e:
            logger.error(f"Mahsulotni olishda xatolik: {e}")
            return None
    
    
    async def search_products(self, query: str, limit: int = 50, 
                             firm_id: Optional[int] = None, exact: bool = False) -> List[Dict[str, Any]]:
        """
        Mahsulotlarni qidirish
        
        Args:
            query: Qidiruv so'zi
            limit: Maksimal natijalar soni
            firm_id: Firma ID (ixtiyoriy) - ma'lum firmaning mahsulotlarini qidirish
            exact: Aniq qidiruv (True) yoki qisman qidiruv (False)
        
        Returns:
            Topilgan mahsulotlar ro'yxati
        """
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                
                # SQL so'rovni qurish
                sql = '''
                    SELECT p.*, c.name as category_name, f.name as firm_name
                    FROM products p
                    LEFT JOIN categories c ON p.category_id = c.id
                    LEFT JOIN firms f ON p.firm_id = f.id
                    WHERE 1=1
                '''
                params = []
                
                # Qidiruv sharti
                if query:
                    if exact:
                        # Aniq qidiruv
                        sql += ' AND (p.name = ? OR p.description = ?)'
                        params.extend([query, query])
                    else:
                        # Qisman qidiruv
                        search_pattern = f"%{query}%"
                        sql += ' AND (p.name LIKE ? OR p.description LIKE ?)'
                        params.extend([search_pattern, search_pattern])
                
                # Firma filtri
                if firm_id is not None:
                    sql += ' AND p.firm_id = ?'
                    params.append(firm_id)
                
                # Tartiblash va limit
                sql += ' ORDER BY p.created_at DESC LIMIT ?'
                params.append(limit)
                
                async with db.execute(sql, params) as cursor:
                    rows = await cursor.fetchall()
                    return [dict(row) for row in rows]
                    
        except Exception as e:
            logger.error(f"Mahsulotlarni qidirishda xatolik: {e}")
            return []
    
    async def update_product(self, product_id: int, **kwargs) -> bool:
        """Mahsulotni yangilash"""
        try:
            allowed_fields = ['name', 'price', 'category_id', 'firm_id', 'photo_path', 
                            'quantity', 'description', 'previous_price', 'cheapest_price', 'switch_price']
            updates = {k: v for k, v in kwargs.items() if k in allowed_fields}
            
            if not updates:
                return False
            
            set_clause = ', '.join([f"{k} = ?" for k in updates.keys()])
            values = list(updates.values()) + [product_id]
            
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute(f'''
                    UPDATE products 
                    SET {set_clause}, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', values)
                await db.commit()
                return True
        except Exception as e:
            logger.error(f"Mahsulotni yangilashda xatolik: {e}")
            return False
    
    async def update_product_price(self, product_id: int, new_price: float, 
                                   changed_by: int) -> bool:
        """Mahsulot narxini yangilash va tarixga yozish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                # Eski narxni olish
                async with db.execute('SELECT price FROM products WHERE id = ?', (product_id,)) as cursor:
                    row = await cursor.fetchone()
                    old_price = row[0] if row else 0
                
                # Narxni yangilash
                await db.execute('''
                    UPDATE products 
                    SET previous_price = price, price = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (new_price, product_id))
                
                # Tarixga yozish
                await db.execute('''
                    INSERT INTO price_history (product_id, old_price, new_price, changed_by)
                    VALUES (?, ?, ?, ?)
                ''', (product_id, old_price, new_price, changed_by))
                
                await db.commit()
                return True
        except Exception as e:
            logger.error(f"Narxni yangilashda xatolik: {e}")
            return False
    
    async def delete_product(self, product_id: int) -> bool:
        """Mahsulotni o'chirish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute('DELETE FROM products WHERE id = ?', (product_id,))
                await db.commit()
                return True
        except Exception as e:
            logger.error(f"Mahsulotni o'chirishda xatolik: {e}")
            return False
    
    async def get_products_by_category(self, category_id: int) -> List[Dict[str, Any]]:
        """Kategoriya bo'yicha mahsulotlarni olish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute('''
                    SELECT p.*, c.name as category_name, f.name as firm_name
                    FROM products p
                    LEFT JOIN categories c ON p.category_id = c.id
                    LEFT JOIN firms f ON p.firm_id = f.id
                    WHERE p.category_id = ?
                    ORDER BY p.name
                ''', (category_id,)) as cursor:
                    rows = await cursor.fetchall()
                    return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"Kategoriya mahsulotlarini olishda xatolik: {e}")
            return []
    
    # ==================== FIRMS ====================
    
    async def add_firm(self, name: str, phone: Optional[str] = None, 
                      address: Optional[str] = None) -> Optional[int]:
        """Firma qo'shish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                cursor = await db.execute('''
                    INSERT INTO firms (name, phone, address)
                    VALUES (?, ?, ?)
                ''', (name, phone, address))
                await db.commit()
                return cursor.lastrowid
        except Exception as e:
            logger.error(f"Firma qo'shishda xatolik: {e}")
            return None
    
    async def get_firms(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Firmalarni olish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute('SELECT * FROM firms ORDER BY name LIMIT ?', (limit,)) as cursor:
                    rows = await cursor.fetchall()
                    return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"Firmalarni olishda xatolik: {e}")
            return []
    
    async def get_firm(self, firm_id: int) -> Optional[Dict[str, Any]]:
        """Bitta firmani olish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute('SELECT * FROM firms WHERE id = ?', (firm_id,)) as cursor:
                    row = await cursor.fetchone()
                    return dict(row) if row else None
        except Exception as e:
            logger.error(f"Firmani olishda xatolik: {e}")
            return None
    
    async def search_firms(self, query: str) -> List[Dict[str, Any]]:
        """Firmalarni qidirish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                search_pattern = f"%{query}%"
                async with db.execute('''
                    SELECT * FROM firms 
                    WHERE name LIKE ? OR phone LIKE ? OR address LIKE ?
                    ORDER BY name
                ''', (search_pattern, search_pattern, search_pattern)) as cursor:
                    rows = await cursor.fetchall()
                    return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"Firmalarni qidirishda xatolik: {e}")
            return []
    
    # ==================== CATEGORIES ====================
    
    async def add_category(self, name: str) -> Optional[int]:
        """Kategoriya qo'shish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                cursor = await db.execute('INSERT INTO categories (name) VALUES (?)', (name,))
                await db.commit()
                return cursor.lastrowid
        except Exception as e:
            logger.error(f"Kategoriya qo'shishda xatolik: {e}")
            return None
    
    async def get_categories(self) -> List[Dict[str, Any]]:
        """Kategoriyalarni olish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute('SELECT * FROM categories ORDER BY name') as cursor:
                    rows = await cursor.fetchall()
                    return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"Kategoriyalarni olishda xatolik: {e}")
            return []
    
    # ==================== PURCHASE SESSIONS ====================
    
    async def create_purchase_session(self, user_id: int, firm_id: Optional[int] = None) -> Optional[int]:
        """Yangi harid sessiyasini yaratish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                cursor = await db.execute('''
                    INSERT INTO purchase_sessions (user_id, firm_id, status)
                    VALUES (?, ?, 'active')
                ''', (user_id, firm_id))
                await db.commit()
                return cursor.lastrowid
        except Exception as e:
            logger.error(f"Harid sessiyasi yaratishda xatolik: {e}")
            return None
    
    # ==================== PURCHASE SESSION METHODS ====================

    async def get_active_purchase_session(self, user_id: int) -> Optional[Dict[str, Any]]:
        """
        Foydalanuvchining faol harid sessiyasini olish
    
        Args:
            user_id: Foydalanuvchi ID
        
        Returns:
            Dict yoki None
        """
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute('''
                    SELECT * FROM purchase_sessions 
                    WHERE user_id = ? AND status = 'active'
                    ORDER BY created_at DESC 
                    LIMIT 1
                ''', (user_id,)) as cursor:
                    row = await cursor.fetchone()
                    return dict(row) if row else None
        except Exception as e:
            logger.error(f"Faol sessiyani olishda xato: {e}")
            return None


    async def get_purchase_session(self, session_id: int) -> Optional[Dict[str, Any]]:
        """
        Harid sessiyasini olish
    
        Args:
            session_id: Sessiya ID
        
        Returns:
            Dict yoki None
        """
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute(
                    'SELECT * FROM purchase_sessions WHERE id = ?', 
                    (session_id,)
                ) as cursor:
                    row = await cursor.fetchone()
                    return dict(row) if row else None
        except Exception as e:
            logger.error(f"Sessiyani olishda xato: {e}")
            return None


    async def cancel_purchase_session(self, session_id: int) -> bool:
        """
        Harid sessiyasini bekor qilish
    
        Args:
            session_id: Sessiya ID
        
        Returns:
            bool: Muvaffaqiyatli yoki yo'q
        """
        try:
            async with aiosqlite.connect(self.db_path) as db:
                # Avval itemlarni o'chirish
                await db.execute(
                    'DELETE FROM purchase_items WHERE session_id = ?', 
                    (session_id,)
                )
            
                # Keyin sessiyani o'chirish
                await db.execute(
                    'DELETE FROM purchase_sessions WHERE id = ?', 
                    (session_id,)
                )
            
                await db.commit()
                logger.info(f"Purchase session {session_id} bekor qilindi")
                return True
        except Exception as e:
            logger.error(f"Sessiyani bekor qilishda xato: {e}")
            return False

    async def get_purchase_session(self, session_id: int) -> Optional[Dict]:
        """Harid sessiyasini olish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute('SELECT * FROM purchase_sessions WHERE id = ?', (session_id,)) as cursor:
                    row = await cursor.fetchone()
                    return dict(row) if row else None
        except Exception as e:
            logger.error(f"Sessiyani olishda xato: {e}")
            return None
    
    async def add_purchase_item(self, session_id: int, product_id: int, 
                               quantity: int, price: float) -> Optional[int]:
        """Harid elementini qo'shish"""
        try:
            total_price = quantity * price
            async with aiosqlite.connect(self.db_path) as db:
                cursor = await db.execute('''
                    INSERT INTO purchase_items (session_id, product_id, quantity, price, total_price)
                    VALUES (?, ?, ?, ?, ?)
                ''', (session_id, product_id, quantity, price, total_price))
                
                item_id = cursor.lastrowid
                
                # Umumiy summani yangilash
                await db.execute('''
                    UPDATE purchase_sessions 
                    SET total_amount = (
                        SELECT SUM(total_price) FROM purchase_items WHERE session_id = ?
                    )
                    WHERE id = ?
                ''', (session_id, session_id))
                
                await db.commit()
                return item_id
        except Exception as e:
            logger.error(f"Harid elementi qo'shishda xatolik: {e}")
            return None
    
    async def get_purchase_items(self, session_id: int) -> List[Dict[str, Any]]:
        """Harid elementlarini olish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute('''
                    SELECT pi.*, p.name as product_name, p.price as current_price,
                           c.name as category_name
                    FROM purchase_items pi
                    JOIN products p ON pi.product_id = p.id
                    LEFT JOIN categories c ON p.category_id = c.id
                    WHERE pi.session_id = ?
                    ORDER BY pi.created_at
                ''', (session_id,)) as cursor:
                    rows = await cursor.fetchall()
                    return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"Harid elementlarini olishda xatolik: {e}")
            return []
    
    async def get_purchase_item(self, item_id: int) -> Optional[Dict[str, Any]]:
        """Bitta harid elementini olish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute('''
                    SELECT pi.*, p.name as product_name, p.price as current_price,
                           c.name as category_name, f.name as firm_name
                    FROM purchase_items pi
                    JOIN products p ON pi.product_id = p.id
                    LEFT JOIN categories c ON p.category_id = c.id
                    LEFT JOIN firms f ON p.firm_id = f.id
                    WHERE pi.id = ?
                ''', (item_id,)) as cursor:
                    row = await cursor.fetchone()
                    return dict(row) if row else None
        except Exception as e:
            logger.error(f"Harid elementini olishda xatolik: {e}")
            return None
    
    async def update_purchase_item_quantity(self, item_id: int, quantity: int) -> bool:
        """Harid elementi miqdorini yangilash"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                async with db.execute('SELECT price FROM purchase_items WHERE id = ?', (item_id,)) as cursor:
                    row = await cursor.fetchone()
                    price = row[0] if row else 0
                
                total_price = quantity * price
                
                await db.execute('''
                    UPDATE purchase_items 
                    SET quantity = ?, total_price = ?
                    WHERE id = ?
                ''', (quantity, total_price, item_id))
                await db.commit()
                return True
        except Exception as e:
            logger.error(f"Miqdorni yangilashda xatolik: {e}")
            return False
    
    async def remove_purchase_item(self, item_id: int) -> bool:
        """Harid elementini o'chirish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute('DELETE FROM purchase_items WHERE id = ?', (item_id,))
                await db.commit()
                return True
        except Exception as e:
            logger.error(f"Elementni o'chirishda xatolik: {e}")
            return False
    
    async def finish_purchase_session(self, session_id: int) -> bool:
        """Harid sessiyasini yakunlash"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute('''
                    UPDATE purchase_sessions 
                    SET status = 'completed', completed_at = datetime('now')
                    WHERE id = ?
                ''', (session_id,))
                await db.commit()
                return True
        except Exception as e:
            logger.error(f"Sessiyani yakunlashda xatolik: {e}")
            return False
    
    async def cancel_purchase_session(self, session_id: int) -> bool:
        """Harid sessiyasini bekor qilish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute('DELETE FROM purchase_items WHERE session_id = ?', (session_id,))
                await db.execute('DELETE FROM purchase_sessions WHERE id = ?', (session_id,))
                await db.commit()
                return True
        except Exception as e:
            logger.error(f"Sessiyani bekor qilishda xatolik: {e}")
            return False
    
    async def get_user_purchase_history(self, user_id: int, limit: int = 20) -> List[Dict[str, Any]]:
        """Foydalanuvchi harid tarixini olish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute('''
                    SELECT ps.*, f.name as firm_name,
                           (SELECT COUNT(*) FROM purchase_items WHERE session_id = ps.id) as items_count
                    FROM purchase_sessions ps
                    LEFT JOIN firms f ON ps.firm_id = f.id
                    WHERE ps.user_id = ? AND ps.status = 'completed'
                    ORDER BY ps.completed_at DESC
                    LIMIT ?
                ''', (user_id, limit)) as cursor:
                    rows = await cursor.fetchall()
                    return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"Harid tarixini olishda xatolik: {e}")
            return []
    
    # ==================== FIRM VISITS ====================
    
    async def add_firm_visit(self, user_id: int, firm_id: int, entry_time: str) -> Optional[int]:
        """Firmaga kirish yozuvi"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                cursor = await db.execute('''
                    INSERT INTO firm_visits (user_id, firm_id, entry_time)
                    VALUES (?, ?, ?)
                ''', (user_id, firm_id, entry_time))
                await db.commit()
                return cursor.lastrowid
        except Exception as e:
            logger.error(f"Kirish yozuvida xatolik: {e}")
            return None
    
    async def update_firm_visit_exit(self, visit_id: int, exit_time: str, duration: int) -> bool:
        """Firmadan chiqish vaqtini yozish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute('''
                    UPDATE firm_visits 
                    SET exit_time = ?, duration = ?
                    WHERE id = ?
                ''', (exit_time, duration, visit_id))
                await db.commit()
                return True
        except Exception as e:
            logger.error(f"Chiqish yozuvida xatolik: {e}")
            return False
    
    async def get_user_firm_visits(self, user_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        """Foydalanuvchi firma ziyoratlarini olish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute('''
                    SELECT fv.*, f.name as firm_name
                    FROM firm_visits fv
                    JOIN firms f ON fv.firm_id = f.id
                    WHERE fv.user_id = ?
                    ORDER BY fv.entry_time DESC
                    LIMIT ?
                ''', (user_id, limit)) as cursor:
                    rows = await cursor.fetchall()
                    return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"Ziyoratlarni olishda xatolik: {e}")
            return []
    
    # ==================== PRICE HISTORY ====================
    
    async def get_price_history(self, product_id: int, limit: int = 20) -> List[Dict[str, Any]]:
        """Mahsulot narx tarixini olish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute('''
                    SELECT * FROM price_history
                    WHERE product_id = ?
                    ORDER BY change_date DESC
                    LIMIT ?
                ''', (product_id, limit)) as cursor:
                    rows = await cursor.fetchall()
                    return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"Narx tarixini olishda xatolik: {e}")
            return []
    
    async def get_total_price_changes(self) -> int:
        """Jami narx o'zgarishlari sonini olish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                async with db.execute('SELECT COUNT(*) FROM price_history') as cursor:
                    row = await cursor.fetchone()
                    return row[0] if row else 0
        except Exception as e:
            logger.error(f"Narx o'zgarishlari sonini olishda xatolik: {e}")
            return 0
    
    async def get_recent_price_changes(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Oxirgi narx o'zgarishlarini olish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute('''
                    SELECT ph.*, p.name as product_name
                    FROM price_history ph
                    JOIN products p ON ph.product_id = p.id
                    ORDER BY ph.change_date DESC
                    LIMIT ?
                ''', (limit,)) as cursor:
                    rows = await cursor.fetchall()
                    return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"Oxirgi o'zgarishlarni olishda xatolik: {e}")
            return []


# Global database instance
db = Database()