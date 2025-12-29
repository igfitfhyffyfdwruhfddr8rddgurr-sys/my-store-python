from flask import Flask, render_template_string, request, redirect, url_for
import os

app = Flask(__name__)

# --- إعداد المجلدات والملفات ---
BASE_DIR = os.getcwd()
FOLDERS = ['uploads', 'seller_ids', 'subscriptions']
for f in FOLDERS:
    if not os.path.exists(os.path.join(BASE_DIR, f)):
        os.makedirs(os.path.join(BASE_DIR, f))

PRODUCTS_FILE = "all_products.txt"
SELLERS_FILE = "sellers_db.txt"
COMMENTS_FILE = "comments_db.txt"
COMPLAINTS_PHONE = "01031155123"

# --- دوال إدارة البيانات ---
def save_line(file, data):
    with open(file, "a", encoding="utf-8") as f:
        f.write("|".join(data) + "\n")

def load_products():
    prods = []
    if os.path.exists(PRODUCTS_FILE):
        with open(PRODUCTS_FILE, "r", encoding="utf-8") as f:
            for line in f:
                p = line.strip().split("|")
                if len(p) >= 6: prods.append(p)
    return prods[::-1] # عرض الأحدث أولاً

def is_verified_seller(phone):
    if not os.path.exists(SELLERS_FILE): return False
    with open(SELLERS_FILE, "r", encoding="utf-8") as f:
        return any(line.startswith(phone + "|") for line in f)

# --- التصميم الاحترافي (CSS) ---
CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;700&display=swap');
    body { font-family: 'Cairo', sans-serif; direction: rtl; background: #f4f7f6; margin: 0; color: #333; }
    .nav { background: #131921; color: white; padding: 20px; text-align: center; box-shadow: 0 2px 10px rgba(0,0,0,0.2); }
    .tabs { display: flex; background: #232f3e; overflow-x: auto; padding: 10px; sticky; top: 0; z-index: 100; scrollbar-width: none; }
    .tab { color: white; padding: 8px 18px; text-decoration: none; margin: 0 5px; border-radius: 20px; font-size: 13px; white-space: nowrap; border: 1px solid #444; }
    .tab.active { background: #febd69; color: black; border-color: #febd69; font-weight: bold; }
    .container { max-width: 900px; margin: 20px auto; padding: 0 15px; }
    .card { background: white; border-radius: 12px; padding: 20px; margin-bottom: 20px; box-shadow: 0 4px 6px rgba(0,0,0,0.05); border: 1px solid #eee; }
    .price { color: #B12704; font-size: 22px; font-weight: bold; }
    .btn { background: #ffd814; border: 1px solid #fcd200; padding: 12px; border-radius: 25px; text-align: center; color: black; text-decoration: none; display: block; width: 100%; font-weight: bold; cursor: pointer; transition: 0.3s; }
    .btn:hover { background: #f7ca00; }
    input, select, textarea { width: 100%; padding: 12px; margin: 10px 0; border: 1px solid #ddd; border-radius: 8px; box-sizing: border-box; font-family: 'Cairo'; }
    .complaint-box { background: #fee2e2; border: 1px solid #fecaca; color: #b91c1c; padding: 12px; text-align: center; border-radius: 10px; margin-bottom: 20px; font-weight: bold; }
    .comment { background: #f8fafc; padding: 10px; border-radius: 8px; margin-bottom: 8px; border-right: 4px solid #febd69; }
</style>
"""

# --- الصفحات الرئيسية ---

@app.route('/')
@app.route('/cat/<c>')
def index(c="grocery"):
    cats = {
        "grocery":"🍎 بقالة", "men":"👔 ملابس رجالي", "women":"👗 ملابس حريمي", 
        "watches":"⌚ ساعات", "phones":"📱 هواتف", "pc":"💻 كمبيوتر", 
        "electronics":"🔌 إلكترونيات", "digital":"✨ منتجات رقمية"
    }
    prods = [p for p in load_products() if p[4] == c]
    
    html = CSS + f"<div class='nav'><h1>مول استور - Mall Store 🛡️</h1></div>"
    html += "<div class='tabs'>"
    for k, v in cats.items():
        html += f"<a href='/cat/{k}' class='tab {'active' if c == k else ''}'>{v}</a>"
    html += "</div>"
    
    html += f"<div class='container'><div class='complaint-box'>📞 رقم الشكاوي وبلاغات النصب: {COMPLAINTS_PHONE}</div>"
    html += f"<h2>قسم {cats.get(c)}</h2>"
    
    for p in prods:
        html += f"""<div class='card'>
            <h3>{p[0]}</h3>
            <p style='color:#666;'>{p[2]}</p>
            <span class='price'>{p[1]} ج.م</span>
            <div style='margin-top:15px;'><a href='/details/{p[0]}/{p[3]}' class='btn'>تفاصيل وشراء المنتج</a></div>
        </div>"""
    
    if not prods: html += "<p style='text-align:center; padding:40px; color:#999;'>لا توجد منتجات في هذا القسم حالياً.</p>"
    html += "</div>"
    html += "<a href='/start' style='position:fixed; bottom:20px; left:20px; background:#e47911; color:white; padding:15px 30px; border-radius:50px; text-decoration:none; font-weight:bold; box-shadow:0 4px 15px rgba(0,0,0,0.3);'>ابدأ البيع الآن +</a>"
    return html

@app.route('/start')
def start():
    return CSS + """<div class='container'><div class='card' style='text-align:center;'><h2>مرحباً بك في إدارة المبيعات</h2>
    <p>لأول مرة؟ سجل بياناتك وبطاقتك.</p>
    <a href='/register' class='btn' style='background:#232f3e; color:white; margin-bottom:10px;'>تسجيل بائع جديد</a>
    <p>مسجل بالفعل؟ اضف سلعك فوراً.</p>
    <a href='/add' class='btn'>إضافة منتج جديد</a>
    <br><a href='/' style='color:#666;'>رجوع للمتجر</a></div></div>"""

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        phone = request.form['phone']
        id_img = request.files['id_img']
        sub_img = request.files['sub_img']
        id_img.save(f"seller_ids/ID_{phone}.png")
        sub_img.save(f"subscriptions/SUB_{phone}.png")
        save_line(SELLERS_FILE, [phone, f"ID_{phone}.png", f"SUB_{phone}.png"])
        return CSS + "<div class='container'><div class='card' style='text-align:center;'><h2>✅ تم تسجيلك بنجاح</h2><p>تقدر دلوقتي تضيف أي عدد من السلع برقمك.</p><a href='/add' class='btn'>اضف أول منتج</a></div></div>"
    return CSS + f"""<div class='container'><div class='card'><h2>تسجيل عضوية بائع موثق</h2>
    <div style='background:#f0f9ff; padding:15px; border-radius:10px; font-size:14px; margin-bottom:15px;'>
    1️⃣ حول مبلغ 10 جنيه اشتراك شهري لرقم الإدارة: <b>{COMPLAINTS_PHONE}</b><br>
    2️⃣ ارفع صورة البطاقة وصورة التحويل هنا لمرة واحدة فقط.
    </div>
    <form method='POST' enctype='multipart/form-data'>
        <input type='text' name='phone' placeholder='رقم تليفونك المسجل بالكاش' required>
        <label>صورة البطاقة الشخصية:</label><input type='file' name='id_img' required>
        <label>صورة تحويل الـ 10 جنيه:</label><input type='file' name='sub_img' required>
        <button type='submit' class='btn'>إتمام التسجيل والتوثيق</button>
    </form></div></div>"""

@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        phone = request.form['phone']
        if is_verified_seller(phone):
            p_img = request.files['p_img']
            p_img.save(f"uploads/{p_img.filename}")
            save_line(PRODUCTS_FILE, [request.form['name'], request.form['price'], request.form['desc'], phone, request.form['type'], p_img.filename])
            return redirect(url_for('index', c=request.form['type']))
        return CSS + "<div class='container'><div class='card'><h2>❌ الرقم غير مسجل!</h2><p>لازم تسجل بطاقتك وتدفع الاشتراك الأول عشان تقدر تبيع.</p><a href='/register' class='btn'>روح لصفحة التسجيل</a></div></div>"
    return CSS + """<div class='container'><div class='card'><h2>إضافة منتج جديد للمول</h2>
    <form method='POST' enctype='multipart/form-data'>
        <input type='text' name='phone' placeholder='اكتب رقمك المسجل' required>
        <input type='text' name='name' placeholder='اسم المنتج (مثلاً: ساعة رولكس)' required>
        <input type='number' name='price' placeholder='السعر بالجنية' required>
        <select name='type'>
            <option value='men'>ملابس رجالي</option><option value='women'>ملابس حريمي</option>
            <option value='watches'>ساعات</option><option value='grocery'>بقالة</option>
            <option value='phones'>هواتف</option><option value='pc'>كمبيوتر</option>
            <option value='electronics'>إلكترونيات</option><option value='digital'>منتجات رقمية</option>
        </select>
        <textarea name='desc' placeholder='اكتب مواصفات المنتج بالتفصيل...' rows='4'></textarea>
        <label>صورة المنتج:</label><input type='file' name='p_img' required>
        <button type='submit' class='btn'>نشر المنتج في المول ✅</button>
    </form></div></div>"""

@app.route('/details/<name>/<phone>', methods=['GET', 'POST'])
def details(name, phone):
    if request.method == 'POST':
        save_line(COMMENTS_FILE, [name, request.form['user'], request.form['msg']])
        return redirect(url_for('details', name=name, phone=phone))
    
    comments = []
    if os.path.exists(COMMENTS_FILE):
        with open(COMMENTS_FILE, "r", encoding="utf-8") as f:
            for line in f:
                c = line.strip().split("|")
                if c[0] == name: comments.append(c)

    html = CSS + f"<div class='container'><div class='card'><h2>تفاصيل: {name}</h2>"
    html += f"<div style='background:#fffbeb; padding:20px; border:1px solid #fde68a; border-radius:10px;'>"
    html += f"<p>لشراء هذا المنتج، قم بتحويل المبلغ لمحفظة البائع:</p>"
    html += f"<center><b style='font-size:28px; color:#B12704;'>{phone}</b></center></div>"
    
    html += f"<hr><h3>💬 تعليقات الزبائن:</h3>"
    for c in comments:
        html += f"<div class='comment'><b>{c[1]}:</b> {c[2]}</div>"
    if not comments: html += "<p style='color:#999;'>لا توجد تعليقات بعد.</p>"
    
    html += f"""<form method='POST' style='margin-top:20px;'>
        <input type='text' name='user' placeholder='اسمك' required>
        <textarea name='msg' placeholder='أضف رأيك في المنتج أو البائع...' required></textarea>
        <button type='submit' class='btn' style='background:#232f3e; color:white; border:none;'>إرسال التعليق</button>
    </form><br><center><a href='/'>العودة للتسوق</a></center></div></div>"""
    return html

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
