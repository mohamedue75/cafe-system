from flask import Flask, render_template, request, redirect, url_for, jsonify, session
from functools import wraps
import sqlite3

app = Flask(__name__)
app.secret_key = 'beitaziz_secret_2024'
DB = 'database.db'

ADMIN_USERNAME = 'beitaziz'
ADMIN_PASSWORD = 'aziz5412A'

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('logged_in'):
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated


def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS menu (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL, price REAL NOT NULL, category TEXT NOT NULL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_type TEXT NOT NULL, table_num INTEGER,
        delivery_address TEXT, delivery_fee REAL DEFAULT 0, customer_name TEXT DEFAULT '', customer_phone TEXT DEFAULT '', customer_id INTEGER,
        status TEXT DEFAULT 'pending',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP)''')
    c.execute('''CREATE TABLE IF NOT EXISTS order_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER, item_id INTEGER, quantity INTEGER DEFAULT 1,
        FOREIGN KEY(order_id) REFERENCES orders(id),
        FOREIGN KEY(item_id)  REFERENCES menu(id))''')
    c.execute("SELECT COUNT(*) FROM menu")
    if c.fetchone()[0] == 0:
        items = [
            # Ice Coffee
            ('آيس لاتيه',70,'Ice Coffee'),
            ('آيس كابتشينو',75,'Ice Coffee'),
            ('آيس إسبانيش لاتيه',80,'Ice Coffee'),
            ('آيس أمريكان',80,'Ice Coffee'),
            ('آيس موكا دارك/وايت/فستق',85,'Ice Coffee'),
            ('آيس شوكليت',70,'Ice Coffee'),
            # Frappe
            ('فرابيه فانيلا',80,'Frappe'),
            ('فرابيه كراميل',85,'Frappe'),
            ('فرابيه بندق',85,'Frappe'),
            ('فرابيه شوكولاتة',90,'Frappe'),
            ('فرابيه موكا',75,'Frappe'),
            ('فرابيه وايت',75,'Frappe'),
            # Milkshake
            ('ميلك شيك كلاسيك (شوكولاتة - فانيلا)',65,'Milkshake'),
            ('ميلك شيك أوريو',90,'Milkshake'),
            ('ميلك شيك مانجا',85,'Milkshake'),
            ('ميلك شيك فراولة',75,'Milkshake'),
            ('ميلك شيك بلوبيري',90,'Milkshake'),
            ('ميلك شيك جلاكسي',95,'Milkshake'),
            ('ميلك شيك نوتيلا',90,'Milkshake'),
            ('ميلك شيك لوتس',85,'Milkshake'),
            ('ميلك شيك فستق',95,'Milkshake'),
            # Hot Drinks
            ('شاي',15,'Hot Drinks'),
            ('قهوة تركي',25,'Hot Drinks'),
            ('نسكافيه',50,'Hot Drinks'),
            ('كابتشينو',60,'Hot Drinks'),
            ('هوت شوكليت',60,'Hot Drinks'),
            ('سحلب',45,'Hot Drinks'),
            ('موكا (دارك - وايت)',80,'Hot Drinks'),
            ('إسبريسو سنجل',25,'Hot Drinks'),
            ('إسبريسو دبل',50,'Hot Drinks'),
            ('كوفي أفوكادو',70,'Hot Drinks'),
            ('قهوة فرنساوي',50,'Hot Drinks'),
            ('الأعشاب',40,'Hot Drinks'),
            ('شاي كرك',25,'Hot Drinks'),
            # Smoothie
            ('سموذي مانجو',75,'Smoothie'),
            ('سموذي فراولة',70,'Smoothie'),
            ('سموذي كيوي',90,'Smoothie'),
            ('سموذي أناناس',65,'Smoothie'),
            ('سموذي بلوبيري',70,'Smoothie'),
            ('سموذي بطيخ',80,'Smoothie'),
            ('سموذي ليمون نعناع',65,'Smoothie'),
            ('سموذي باشون فروت',80,'Smoothie'),
            ('سموذي مكس بيري',85,'Smoothie'),
            ('سموذي تفاح أخضر',75,'Smoothie'),
            # Mojito
            ('موهيتو كلاسيك (ليمون - نعناع - صودا)',70,'Mojito'),
            ('موهيتو صن شاين (كريز - لمون - صودا - برتقال)',85,'Mojito'),
            ('موهيتو بلوديفل (بلوكوراساو - فراولة - صودا)',75,'Mojito'),
            ('موهيتو باشن فروت',85,'Mojito'),
            ('موهيتو بطيخ',60,'Mojito'),
            # Soft Drinks
            ('مياه معدنية',12,'Soft Drinks'),
            ('بيبسي',30,'Soft Drinks'),
            ('سفن',30,'Soft Drinks'),
            ('ريد بول',85,'Soft Drinks'),
            # Deserts
            ('شوكليت فادج',65,'Deserts'),
            ('تشيز كيك (كراميل - شوكلت - بلوبيري - فراولة - نوتيلا - ويت كراميل)',75,'Deserts'),
            ('مولتون كيك (بالأيس كريم فانيليا)',85,'Deserts'),
            ('سان سباستيان',95,'Deserts'),
            ('براونيز (بالأيس كريم فانيليا)',75,'Deserts'),
            ('أم علي سادة',55,'Deserts'),
            ('أم علي مكسرات',70,'Deserts'),
            # Bekary
            ('إكلير',55,'Bekary'),
            ('دونتس (كراميل - وايت شوكليت - شوكليت - فستق)',60,'Bekary'),
            ('كرواسون تشيز',55,'Bekary'),
            ('كرواسون سادة',50,'Bekary'),
            ('كرواسون (شوكليت - كراميل - فستق)',60,'Bekary'),
            # Cocktails
            ('كوكتيل كلاسيك (مانجو - فراولة - جوافة)',95,'Cocktails'),
            ('كوكتيل هاواي (مانجو - فراولة - موز)',85,'Cocktails'),
            ('كوكتيل كمانجو (كيوي - مانجو)',95,'Cocktails'),
            ('كوكتيل باور (كيوي - أفوكادو - موز)',105,'Cocktails'),
            ('كوكتيل ميكس (كنتالوب - موز - فراولة)',75,'Cocktails'),
        ]
        c.executemany("INSERT INTO menu (name,price,category) VALUES (?,?,?)", items)
    c.execute('''CREATE TABLE IF NOT EXISTS customers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT NOT NULL UNIQUE,
        address TEXT DEFAULT '',
        total_orders INTEGER DEFAULT 0,
        total_spent REAL DEFAULT 0,
        last_order DATETIME,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP)''')
    conn.commit()
    conn.close()

@app.route('/')
@login_required
def index():
    conn = get_db()
    items = conn.execute("SELECT * FROM menu ORDER BY category, price").fetchall()
    conn.close()
    categories = {}
    for item in items:
        cat = item['category']
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(dict(item))
    return render_template('index.html', categories=categories)

@app.route('/place_order', methods=['POST'])
@login_required
def place_order():
    data = request.get_json()
    conn = get_db()
    c = conn.cursor()
    customer_id = None
    if data['order_type'] == 'delivery' and data.get('customer_phone'):
        phone = data['customer_phone'].strip()
        name  = data.get('customer_name','').strip()
        addr  = data.get('address','').strip()
        existing = c.execute("SELECT id FROM customers WHERE phone=?", (phone,)).fetchone()
        if existing:
            customer_id = existing['id']
            c.execute("""UPDATE customers SET name=?, address=?, last_order=CURRENT_TIMESTAMP WHERE id=?""",
                      (name, addr, customer_id))
        else:
            c.execute("""INSERT INTO customers (name,phone,address,last_order) VALUES (?,?,?,CURRENT_TIMESTAMP)""",
                      (name, phone, addr))
            customer_id = c.lastrowid
    c.execute('''INSERT INTO orders (order_type,table_num,delivery_address,delivery_fee,customer_name,customer_phone,customer_id,status)
                 VALUES (?,?,?,?,?,?,?,'pending')''',
              (data['order_type'], data.get('table_num'),
               data.get('address',''), data.get('delivery_fee',0),
               data.get('customer_name',''), data.get('customer_phone',''), customer_id))
    order_id = c.lastrowid
    for item in data['cart']:
        c.execute("INSERT INTO order_items (order_id,item_id,quantity) VALUES (?,?,?)",
                  (order_id, item['item_id'], item['quantity']))
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'order_id': order_id})

@app.route('/orders')
@login_required
def orders():
    conn = get_db()
    rows = conn.execute('''
        SELECT o.id, o.order_type, o.table_num, o.delivery_address,
               o.delivery_fee, o.status, o.created_at,
               GROUP_CONCAT(m.name||' x'||oi.quantity,'|') AS items,
               SUM(m.price*oi.quantity) AS subtotal
        FROM orders o
        JOIN order_items oi ON o.id=oi.order_id
        JOIN menu m ON oi.item_id=m.id
        GROUP BY o.id ORDER BY o.created_at DESC''').fetchall()
    conn.close()
    return render_template('orders.html', orders=rows)

@app.route('/update_status/<int:order_id>/<status>')
@login_required
def update_status(order_id, status):
    conn = get_db()
    conn.execute("UPDATE orders SET status=? WHERE id=?", (status, order_id))
    conn.commit()
    conn.close()
    return redirect(url_for('orders'))

@app.route('/cashier')
@login_required
def cashier():
    conn = get_db()
    rows = conn.execute('''
        SELECT o.id, o.order_type, o.table_num, o.delivery_address,
               o.delivery_fee, o.status, o.created_at,
               GROUP_CONCAT(m.name||' x'||oi.quantity,'|') AS items,
               SUM(m.price*oi.quantity) AS subtotal
        FROM orders o
        JOIN order_items oi ON o.id=oi.order_id
        JOIN menu m ON oi.item_id=m.id
        WHERE o.status != 'paid'
        GROUP BY o.id ORDER BY o.created_at DESC''').fetchall()
    conn.close()
    return render_template('cashier.html', orders=rows)

@app.route('/pay/<int:order_id>')
@login_required
def pay(order_id):
    conn = get_db()
    order = conn.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
    conn.execute("UPDATE orders SET status='paid' WHERE id=?", (order_id,))
    if order and order['customer_id']:
        subtotal = conn.execute(
            "SELECT SUM(m.price*oi.quantity) FROM order_items oi JOIN menu m ON oi.item_id=m.id WHERE oi.order_id=?",
            (order_id,)).fetchone()[0] or 0
        total = subtotal + (order['delivery_fee'] or 0)
        conn.execute("""UPDATE customers SET
            total_orders = total_orders + 1,
            total_spent  = total_spent + ?,
            last_order   = CURRENT_TIMESTAMP
            WHERE id=?""", (total, order['customer_id']))
    conn.commit()
    conn.close()
    return redirect(url_for('receipt', order_id=order_id))

@app.route('/receipt/<int:order_id>')
@login_required
def receipt(order_id):
    conn = get_db()
    order = conn.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
    items = conn.execute('''
        SELECT m.name, m.price, oi.quantity, (m.price*oi.quantity) AS total
        FROM order_items oi JOIN menu m ON oi.item_id=m.id
        WHERE oi.order_id=?''', (order_id,)).fetchall()
    conn.close()
    subtotal = sum(i['total'] for i in items)
    tax = subtotal * 0.12 if order['order_type'] == 'dine_in' else 0
    total = subtotal + tax + (order['delivery_fee'] or 0)
    return render_template('receipt.html', order=order, items=items,
                           subtotal=subtotal, tax=tax, total=total)


@app.route('/customers')
@login_required
def customers():
    conn = get_db()
    all_customers = conn.execute(
        """SELECT c.*, 
               (SELECT COUNT(*) FROM orders o WHERE o.customer_id=c.id AND o.status='paid') as orders_count,
               (SELECT MAX(o.created_at) FROM orders o WHERE o.customer_id=c.id) as last_visit
           FROM customers c ORDER BY c.total_spent DESC""").fetchall()
    conn.close()
    return render_template('customers.html', customers=all_customers)

@app.route('/dashboard')
@login_required
def dashboard():
    conn = get_db()
    today = conn.execute('''
        SELECT COUNT(DISTINCT o.id) as count,
               SUM(m.price*oi.quantity+COALESCE(o.delivery_fee,0)) as total_with_delivery
        FROM orders o JOIN order_items oi ON o.id=oi.order_id
        JOIN menu m ON oi.item_id=m.id
        WHERE DATE(o.created_at)=DATE('now') AND o.status='paid' ''').fetchone()
    alltime = conn.execute('''
        SELECT COUNT(DISTINCT o.id) as orders,
               SUM(m.price*oi.quantity+COALESCE(o.delivery_fee,0)) as revenue
        FROM orders o JOIN order_items oi ON o.id=oi.order_id
        JOIN menu m ON oi.item_id=m.id WHERE o.status='paid' ''').fetchone()
    types = conn.execute('''
        SELECT order_type, COUNT(DISTINCT o.id) as cnt,
               SUM(m.price*oi.quantity+COALESCE(o.delivery_fee,0)) as rev
        FROM orders o JOIN order_items oi ON o.id=oi.order_id
        JOIN menu m ON oi.item_id=m.id
        WHERE DATE(o.created_at)=DATE('now') AND o.status='paid'
        GROUP BY order_type''').fetchall()
    statuses = conn.execute(
        "SELECT status, COUNT(*) as cnt FROM orders GROUP BY status").fetchall()
    top_items = conn.execute('''
        SELECT m.name, m.category, SUM(oi.quantity) as qty,
               SUM(m.price*oi.quantity) as revenue
        FROM order_items oi JOIN menu m ON oi.item_id=m.id
        JOIN orders o ON oi.order_id=o.id WHERE o.status='paid'
        GROUP BY m.id ORDER BY qty DESC LIMIT 8''').fetchall()
    cat_sales = conn.execute('''
        SELECT m.category, SUM(oi.quantity) as qty,
               SUM(m.price*oi.quantity) as revenue
        FROM order_items oi JOIN menu m ON oi.item_id=m.id
        JOIN orders o ON oi.order_id=o.id WHERE o.status='paid'
        GROUP BY m.category ORDER BY revenue DESC''').fetchall()
    recent = conn.execute('''
        SELECT o.id, o.order_type, o.table_num, o.created_at,
               SUM(m.price*oi.quantity+COALESCE(o.delivery_fee,0)) as total,
               GROUP_CONCAT(m.name||' x'||oi.quantity,' | ') as items
        FROM orders o JOIN order_items oi ON o.id=oi.order_id
        JOIN menu m ON oi.item_id=m.id WHERE o.status='paid'
        GROUP BY o.id ORDER BY o.created_at DESC LIMIT 10''').fetchall()
    top_customers = conn.execute(
        """SELECT * FROM customers ORDER BY total_orders DESC LIMIT 5""").fetchall()
    customers_count = conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
    conn.close()
    return render_template('dashboard.html', today=today, alltime=alltime,
        types=types, statuses=statuses, top_items=top_items,
        cat_sales=cat_sales, recent=recent,
        top_customers=top_customers, customers_count=customers_count)


@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        if request.form['username'] == ADMIN_USERNAME and request.form['password'] == ADMIN_PASSWORD:
            session['logged_in'] = True
            return redirect(url_for('dashboard'))
        else:
            error = 'اسم المستخدم أو كلمة المرور غلط!'
    return render_template('login.html', error=error)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

init_db()

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, host='0.0.0.0', port=port)
