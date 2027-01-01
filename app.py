from flask import Flask, render_template, request, send_from_directory, session, redirect, url_for
import datetime
import requests
import os
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'fallback-secret-key')
app.config['PERMANENT_SESSION_LIFETIME'] = datetime.timedelta(days=30)
app.config['SESSION_COOKIE_SECURE'] = True
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['PERMANENT_SESSION_LIFETIME'] = datetime.timedelta(days=30)
app.config['SESSION_COOKIE_SECURE'] = True
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

app.config['SESSION_PERMANENT'] = True
app.config['PERMANENT_SESSION_LIFETIME'] = datetime.timedelta(days=30)
app.config['SESSION_COOKIE_SECURE'] = True
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

DAILY_IMAGES = [
    "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?auto=format&fit=crop&w=800&q=80",
    "https://images.unsplash.com/photo-1448375240586-882707db888b?auto=format&fit=crop&w=800&q=80",
    "https://images.unsplash.com/photo-1492052722242-2554d0e99e3a?auto=format&fit=crop&w=800&q=80",
    "https://images.unsplash.com/photo-1743309411498-a0f4f4b96b65?auto=format&fit=crop&w=800&q=80",
    "https://images.unsplash.com/photo-1779979728057-7cfb791c3b97?auto=format&fit=crop&w=800&q=80",
    "https://images.unsplash.com/photo-1743253977365-be64df12166d?auto=format&fit=crop&w=800&q=80",
    "https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c?auto=format&fit=crop&w=800&q=80",
    "https://images.unsplash.com/photo-1519681393784-d120267933ba?auto=format&fit=crop&w=800&q=80",
    "https://images.unsplash.com/photo-1505118380757-91f5f5632de0?auto=format&fit=crop&w=800&q=80",

    "https://images.unsplash.com/photo-1509316785289-025f5b846b35?auto=format&fit=crop&w=800&q=80",
    "https://images.unsplash.com/photo-1500382017468-9049fed747ef?auto=format&fit=crop&w=800&q=80",
    "https://images.unsplash.com/photo-1464852045489-bccb7d17fe39?auto=format&fit=crop&w=800&q=80",
    "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=800&q=80",

    "https://images.unsplash.com/photo-1500534314209-a25ddb2bd429?auto=format&fit=crop&w=800&q=80",

    "https://images.unsplash.com/photo-1474418397713-7ede21d49118?auto=format&fit=crop&w=800&q=80",
    "https://images.unsplash.com/photo-1519892300165-cb5542fb47c7?auto=format&fit=crop&w=800&q=80",
]

def get_daily_image(offset=0):
    today = datetime.date.today()
    launch = datetime.date(2026, 8, 1)
    if today < launch:
        return DAILY_IMAGES[offset % len(DAILY_IMAGES)]
    day = today.timetuple().tm_yday
    return DAILY_IMAGES[(day + offset) % len(DAILY_IMAGES)]

WORD_OF_THE_DAY = [
    {"verse": "John 3:16", "text": "For God so loved the world that he gave his one and only Son, that whoever believes in him shall not perish but have eternal life."},
    {"verse": "Romans 8:28", "text": "And we know that in all things God works for the good of those who love him, who have been called according to his purpose."},
    {"verse": "Philippians 4:13", "text": "I can do all this through him who gives me strength."},
    {"verse": "Jeremiah 29:11", "text": "For I know the plans I have for you, declares the Lord, plans to prosper you and not to harm you, plans to give you hope and a future."},
    {"verse": "Psalm 23:1", "text": "The Lord is my shepherd, I lack nothing."},
    {"verse": "Isaiah 40:31", "text": "But those who hope in the Lord will renew their strength. They will soar on wings like eagles; they will run and not grow weary, they will walk and not be faint."},
    {"verse": "Proverbs 3:5-6", "text": "Trust in the Lord with all your heart and lean not on your own understanding; in all your ways submit to him, and he will make your paths straight."},
    {"verse": "Matthew 6:33", "text": "But seek first his kingdom and his righteousness, and all these things will be given to you as well."},
    {"verse": "Romans 5:8", "text": "But God demonstrates his own love for us in this: While we were still sinners, Christ died for us."},
    {"verse": "2 Corinthians 5:17", "text": "Therefore, if anyone is in Christ, the new creation has come: The old has gone, the new is here!"},
    {"verse": "Ephesians 2:8-9", "text": "For it is by grace you have been saved, through faith and this is not from yourselves, it is the gift of God, not by works, so that no one can boast."},
    {"verse": "Galatians 2:20", "text": "I have been crucified with Christ and I no longer live, but Christ lives in me."},
    {"verse": "Romans 8:1", "text": "Therefore, there is now no condemnation for those who are in Christ Jesus."},
    {"verse": "John 1:12", "text": "Yet to all who did receive him, to those who believed in his name, he gave the right to become children of God."},
    {"verse": "1 John 4:8", "text": "Whoever does not love does not know God, because God is love."},
    {"verse": "Psalm 119:105", "text": "Your word is a lamp for my feet, a light on my path."},
    {"verse": "John 14:6", "text": "Jesus answered, I am the way and the truth and the life. No one comes to the Father except through me."},
    {"verse": "Romans 10:9", "text": "If you declare with your mouth, Jesus is Lord, and believe in your heart that God raised him from the dead, you will be saved."},
    {"verse": "1 Corinthians 13:4-5", "text": "Love is patient, love is kind. It does not envy, it does not boast, it is not proud. It does not dishonor others, it is not self-seeking."},
    {"verse": "Hebrews 11:1", "text": "Now faith is confidence in what we hope for and assurance about what we do not see."},
    {"verse": "James 1:17", "text": "Every good and perfect gift is from above, coming down from the Father of the heavenly lights, who does not change like shifting shadows."},
    {"verse": "Colossians 3:23", "text": "Whatever you do, work at it with all your heart, as working for the Lord, not for human masters."},
    {"verse": "Joshua 1:9", "text": "Have I not commanded you? Be strong and courageous. Do not be afraid; do not be discouraged, for the Lord your God will be with you wherever you go."},
    {"verse": "Psalm 46:1", "text": "God is our refuge and strength, an ever-present help in trouble."},
    {"verse": "Isaiah 41:10", "text": "So do not fear, for I am with you; do not be dismayed, for I am your God. I will strengthen you and help you."},
    {"verse": "Matthew 11:28", "text": "Come to me, all you who are weary and burdened, and I will give you rest."},
    {"verse": "John 10:10", "text": "The thief comes only to steal and kill and destroy; I have come that they may have life, and have it to the full."},
    {"verse": "Romans 12:2", "text": "Do not conform to the pattern of this world, but be transformed by the renewing of your mind."},
    {"verse": "Philippians 4:7", "text": "And the peace of God, which transcends all understanding, will guard your hearts and your minds in Christ Jesus."},
    {"verse": "1 Peter 5:7", "text": "Cast all your anxiety on him because he cares for you."},
    {"verse": "Lamentations 3:22-23", "text": "Because of the Lords great love we are not consumed, for his compassions never fail. They are new every morning; great is your faithfulness."},
]

OLD_TESTAMENT = [
    "Genesis", "Exodus", "Leviticus", "Numbers", "Deuteronomy",
    "Joshua", "Judges", "Ruth", "1 Samuel", "2 Samuel",
    "1 Kings", "2 Kings", "1 Chronicles", "2 Chronicles", "Ezra",
    "Nehemiah", "Esther", "Job", "Psalms", "Proverbs",
    "Ecclesiastes", "Song of Solomon", "Isaiah", "Jeremiah", "Lamentations",
    "Ezekiel", "Daniel", "Hosea", "Joel", "Amos",
    "Obadiah", "Jonah", "Micah", "Nahum", "Habakkuk",
    "Zephaniah", "Haggai", "Zechariah", "Malachi"
]

NEW_TESTAMENT = [
    "Matthew", "Mark", "Luke", "John", "Acts",
    "Romans", "1 Corinthians", "2 Corinthians", "Galatians", "Ephesians",
    "Philippians", "Colossians", "1 Thessalonians", "2 Thessalonians", "1 Timothy",
    "2 Timothy", "Titus", "Philemon", "Hebrews", "James",
    "1 Peter", "2 Peter", "1 John", "2 John", "3 John",
    "Jude", "Revelation"
]

BOOK_CHAPTERS = {
    "Genesis": 50, "Exodus": 40, "Leviticus": 27, "Numbers": 36, "Deuteronomy": 34,
    "Joshua": 24, "Judges": 21, "Ruth": 4, "1 Samuel": 31, "2 Samuel": 24,
    "1 Kings": 22, "2 Kings": 25, "1 Chronicles": 29, "2 Chronicles": 36, "Ezra": 10,
    "Nehemiah": 13, "Esther": 10, "Job": 42, "Psalms": 150, "Proverbs": 31,
    "Ecclesiastes": 12, "Song of Solomon": 8, "Isaiah": 66, "Jeremiah": 52, "Lamentations": 5,
    "Ezekiel": 48, "Daniel": 12, "Hosea": 14, "Joel": 3, "Amos": 9,
    "Obadiah": 1, "Jonah": 4, "Micah": 7, "Nahum": 3, "Habakkuk": 3,
    "Zephaniah": 3, "Haggai": 2, "Zechariah": 14, "Malachi": 4,
    "Matthew": 28, "Mark": 16, "Luke": 24, "John": 21, "Acts": 28,
    "Romans": 16, "1 Corinthians": 16, "2 Corinthians": 13, "Galatians": 6, "Ephesians": 6,
    "Philippians": 4, "Colossians": 4, "1 Thessalonians": 5, "2 Thessalonians": 3, "1 Timothy": 6,
    "2 Timothy": 4, "Titus": 3, "Philemon": 1, "Hebrews": 13, "James": 5,
    "1 Peter": 5, "2 Peter": 3, "1 John": 5, "2 John": 1, "3 John": 1,
    "Jude": 1, "Revelation": 22
}

def get_word_of_the_day():
    day_of_year = datetime.date.today().timetuple().tm_yday
    index = day_of_year % len(WORD_OF_THE_DAY)
    return WORD_OF_THE_DAY[index]

import threading
import time as _time

_PG_POOL = None
_PG_POOL_LOCK = threading.Lock()
_PG_LAST_USED = {}

class _PooledConnection:
    # Looks like a normal connection, but close() hands it back to the pool.
    def __init__(self, pool, conn):
        self._pool = pool
        self._conn = conn
        self._returned = False
    def __getattr__(self, name):
        return getattr(self._conn, name)
    def __enter__(self):
        self._conn.__enter__()
        return self
    def __exit__(self, *args):
        return self._conn.__exit__(*args)
    def close(self):
        if self._returned:
            return
        self._returned = True
        conn = self._conn
        try:
            if not conn.closed:
                conn.rollback()
            _PG_LAST_USED[id(conn)] = _time.time()
            self._pool.putconn(conn, close=bool(conn.closed))
        except Exception:
            try:
                self._pool.putconn(conn, close=True)
            except Exception:
                pass

def _pg_connection(url):
    global _PG_POOL
    import psycopg2
    import psycopg2.pool
    with _PG_POOL_LOCK:
        if _PG_POOL is None:
            _PG_POOL = psycopg2.pool.ThreadedConnectionPool(1, 5, url)
    for _attempt in range(3):
        try:
            conn = _PG_POOL.getconn()
        except Exception:
            break
        healthy = True
        try:
            if conn.closed or (_time.time() - _PG_LAST_USED.get(id(conn), 0)) > 20:
                cur = conn.cursor()
                cur.execute('SELECT 1')
                cur.close()
                conn.rollback()
        except Exception:
            healthy = False
        if healthy:
            return _PooledConnection(_PG_POOL, conn)
        try:
            _PG_POOL.putconn(conn, close=True)
        except Exception:
            pass
    return psycopg2.connect(url)

def get_db_connection():
    DATABASE_URL = os.environ.get('DATABASE_URL')
    if DATABASE_URL and DATABASE_URL.startswith('postgresql'):
        return _pg_connection(DATABASE_URL), 'postgresql'
    else:
        import sqlite3
        conn = sqlite3.connect('fellowship.db')
        return conn, 'sqlite'

def _load_devotionals_uncached():
    conn, db_type = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id, title, verse, explanation, date FROM devotionals')
    rows = cursor.fetchall()
    conn.close()
    devotionals = []
    for row in rows:
        devotional = {
            'id': row[0],
            'title': row[1],
            'verse': row[2],
            'explanation': row[3],
            'date': row[4]
        }
        devotionals.append(devotional)
    return devotionals

def load_published_devotionals():
    all_devotionals = load_devotionals()
    published = []
    for d in all_devotionals:
        try:
            d_date = datetime.datetime.strptime(d['date'], '%d-%m-%Y').date()
            if d_date <= datetime.date.today():
                published.append(d)
        except:
            pass
    published.sort(key=lambda x: datetime.datetime.strptime(x['date'], '%d-%m-%Y'), reverse=True)
    return published

def _load_sermons_uncached():
    conn, db_type = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id, title, date, description, video_url FROM sermons')
    rows = cursor.fetchall()
    conn.close()
    sermons = []
    for row in rows:
        sermon = {
            'id': row[0],
            'title': row[1],
            'date': row[2],
            'description': row[3],
            'video_url': row[4]
        }
        sermons.append(sermon)
    return sermons

_DATA_CACHE = {}
_DATA_CACHE_SECONDS = 60

def _cached_rows(key, loader):
    now = _time.time()
    hit = _DATA_CACHE.get(key)
    if hit and now - hit[0] < _DATA_CACHE_SECONDS:
        return [dict(x) for x in hit[1]]
    data = loader()
    _DATA_CACHE[key] = (now, data)
    return [dict(x) for x in data]

def load_devotionals():
    return _cached_rows('devotionals', _load_devotionals_uncached)

def load_sermons():
    return _cached_rows('sermons', _load_sermons_uncached)

def get_todays_devotional(devotionals):
    today = datetime.date.today().strftime('%d-%m-%Y')
    for devotional in devotionals:
        if devotional['date'] == today:
            return devotional
    return None

def get_yesterdays_devotional(devotionals):
    yesterday = (datetime.date.today() - datetime.timedelta(days=1)).strftime('%d-%m-%Y')
    for devotional in devotionals:
        if devotional['date'] == yesterday:
            return devotional
    return None

def get_latest_sermon(sermons):
    if sermons:
        return sermons[-1]
    return None

def get_placeholder(db_type):
    return '%s' if db_type == 'postgresql' else '?'

def get_current_user():
    if 'user_id' in session:
        conn, db_type = get_db_connection()
        cursor = conn.cursor()
        ph = get_placeholder(db_type)
        cursor.execute(f'SELECT id, name, email FROM users WHERE id = {ph}', (session['user_id'],))
        row = cursor.fetchone()
        conn.close()
        if row:
            return {'id': row[0], 'name': row[1], 'email': row[2]}
    return None

def is_favourited(user_id, item_type, item_id):
    conn, db_type = get_db_connection()
    cursor = conn.cursor()
    ph = get_placeholder(db_type)
    cursor.execute(f'SELECT id FROM favourites WHERE user_id = {ph} AND item_type = {ph} AND item_id = {ph}',
        (user_id, item_type, item_id))
    row = cursor.fetchone()
    conn.close()
    return row is not None

@app.route('/')
def home():
    devotionals = load_devotionals()
    sermons = load_sermons()
    todays_devotional = get_todays_devotional(devotionals)
    yesterdays_devotional = get_yesterdays_devotional(devotionals)
    latest_sermon = get_latest_sermon(sermons)
    word_of_the_day = get_word_of_the_day()
    current_user = get_current_user()
    daily_image = get_daily_image(0)
    yesterday_image = get_daily_image(1)
    hero_image = get_daily_image(2)
    return render_template('home.html',
        devotional=todays_devotional,
        yesterday=yesterdays_devotional,
        latest_sermon=latest_sermon,
        word_of_the_day=word_of_the_day,
        daily_image=daily_image,
        yesterday_image=yesterday_image,
        hero_image=hero_image,
        current_user=current_user)

@app.route('/devotionals')
def devotionals_page():
    devotionals = load_published_devotionals()
    keyword = request.args.get('search', '')
    if keyword:
        devotionals = [d for d in devotionals if
                      keyword.lower() in d['title'].lower() or
                      keyword.lower() in d['explanation'].lower()]
    daily_image = get_daily_image()
    return render_template('devotionals.html', devotionals=devotionals, keyword=keyword, daily_image=daily_image)

@app.route('/devotionals/<int:devotional_id>')
def devotional_detail(devotional_id):
    conn, db_type = get_db_connection()
    cursor = conn.cursor()
    ph = get_placeholder(db_type)
    cursor.execute(f'SELECT id, title, verse, explanation, date FROM devotionals WHERE id = {ph}', (devotional_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        devotional = {
            'id': row[0],
            'title': row[1],
            'verse': row[2],
            'explanation': row[3],
            'date': row[4]
        }
        current_user = get_current_user()
        favourited = False
        if current_user:
            favourited = is_favourited(current_user['id'], 'devotional', devotional_id)
        daily_image = get_daily_image()
        conn2, db_type2 = get_db_connection()
        cur2 = conn2.cursor()
        ph2 = get_placeholder(db_type2)
        cur2.execute(f'SELECT COUNT(*) FROM devotional_likes WHERE devotional_id = {ph2}', (devotional_id,))
        like_count = cur2.fetchone()[0]
        liked = False
        blocked_ids = set()
        if current_user:
            cur2.execute(f'SELECT id FROM devotional_likes WHERE devotional_id = {ph2} AND user_id = {ph2}', (devotional_id, current_user['id']))
            liked = cur2.fetchone() is not None
            cur2.execute(f'SELECT blocked_id FROM user_blocks WHERE blocker_id = {ph2}', (current_user['id'],))
            blocked_ids = set(r[0] for r in cur2.fetchall())
        cur2.execute(f"SELECT c.id, u.name, c.body, c.is_question, c.created_at, c.user_id FROM comments c JOIN users u ON u.id = c.user_id WHERE c.devotional_id = {ph2} AND c.status = 'approved' ORDER BY c.id ASC", (devotional_id,))
        comments = []
        for r in cur2.fetchall():
            if r[5] in blocked_ids:
                continue
            comments.append({'id': r[0], 'name': (r[1] or 'Friend').split(' ')[0], 'body': r[2], 'is_question': bool(r[3]), 'created_at': r[4], 'user_id': r[5]})
        conn2.close()
        comment_msg = session.pop('comment_msg', None)
        return render_template('devotional_detail.html', devotional=devotional,
            current_user=current_user, favourited=favourited, daily_image=daily_image,
            like_count=like_count, liked=liked, comments=comments, comment_msg=comment_msg)
    else:
        return 'Devotional not found', 404

# ---------- Likes, comments, moderation ----------
COMMENTS_ADMIN_PAGE = '''{% extends 'base.html' %}
{% block content %}
<div style="max-width:720px;margin:30px auto;font-family:Inter,sans-serif;color:white;">
<h2 style="color:#C9A84C;">Comments to review</h2>
{% if not items %}<p>Nothing to review right now.</p>{% endif %}
{% for c in items %}
<div style="background:#1a1a22;border:1px solid #3D3555;border-radius:10px;padding:14px;margin-bottom:12px;">
<p style="font-size:12px;color:#B8A9D9;">{{ c.name }} ({{ c.email }}) on devotional {{ c.devotional_id }} - status: {{ c.status }}{% if c.report_count %} - reported {{ c.report_count }} time(s){% endif %}{% if c.is_question %} - QUESTION{% endif %}</p>
<p style="white-space:pre-wrap;">{{ c.body }}</p>
<form method="POST">
<input type="hidden" name="comment_id" value="{{ c.id }}">
<button name="action" value="approve" style="background:#C9A84C;color:#0F0F14;border:none;padding:8px 16px;border-radius:20px;font-weight:700;cursor:pointer;margin-right:6px;">Approve</button>
<button name="action" value="hide" style="background:transparent;color:#C9A84C;border:1px solid #C9A84C;padding:8px 16px;border-radius:20px;cursor:pointer;margin-right:6px;">Hide</button>
<button name="action" value="delete" onclick="return confirm('Delete this comment for good?');" style="background:transparent;color:#ff8080;border:1px solid #ff8080;padding:8px 16px;border-radius:20px;cursor:pointer;">Delete</button>
</form>
</div>
{% endfor %}
</div>
{% endblock %}'''

@app.route('/like/<int:devotional_id>', methods=['POST'])
def toggle_like(devotional_id):
    current_user = get_current_user()
    if not current_user:
        return redirect(url_for('login'))
    conn, db_type = get_db_connection()
    cursor = conn.cursor()
    ph = get_placeholder(db_type)
    cursor.execute(f'SELECT id FROM devotional_likes WHERE user_id = {ph} AND devotional_id = {ph}', (current_user['id'], devotional_id))
    existing = cursor.fetchone()
    if existing:
        cursor.execute(f'DELETE FROM devotional_likes WHERE id = {ph}', (existing[0],))
    else:
        cursor.execute(f'INSERT INTO devotional_likes (user_id, devotional_id) VALUES ({ph}, {ph})', (current_user['id'], devotional_id))
    conn.commit()
    if request.headers.get('X-Requested-With') == 'fetch':
        cursor.execute(f'SELECT COUNT(*) FROM devotional_likes WHERE devotional_id = {ph}', (devotional_id,))
        total = cursor.fetchone()[0]
        conn.close()
        return {'liked': not existing, 'count': total}
    conn.close()
    return redirect(url_for('devotional_detail', devotional_id=devotional_id) + '#community')

def notify_admin_comment(name, body, is_question, devotional_id):
    try:
        api_key = os.environ.get('RESEND_API_KEY')
        to_email = os.environ.get('ADMIN_NOTIFY_EMAIL')
        if not api_key or not to_email:
            return
        kind = 'question' if is_question else 'comment'
        html = ('<p>New ' + kind + ' from <strong>' + str(html_escape(name)) + '</strong> on devotional ' + str(devotional_id) + ':</p>'
            '<p style="padding:12px;background:#f4f4f4;border-radius:8px;">' + str(html_escape(body)).replace(chr(10), '<br>') + '</p>'
            '<p><a href="' + SITE_URL + '/admin/comments">Review and approve it here</a></p>')
        requests.post('https://api.resend.com/emails',
            headers={'Authorization': 'Bearer ' + api_key, 'Content-Type': 'application/json'},
            json={'from': NEWSLETTER_FROM, 'to': [to_email], 'subject': 'New ' + kind + ' to review on FWTW', 'html': html},
            timeout=10)
    except Exception:
        pass

@app.route('/comment/<int:devotional_id>', methods=['POST'])
def post_comment(devotional_id):
    current_user = get_current_user()
    if not current_user:
        return redirect(url_for('login'))
    body = (request.form.get('body') or '').strip()
    is_question = 1 if request.form.get('is_question') else 0
    if not body:
        session['comment_msg'] = 'Please write something first.'
    elif len(body) > 1000:
        session['comment_msg'] = 'That is too long. Please keep it under 1000 characters.'
    else:
        conn, db_type = get_db_connection()
        cursor = conn.cursor()
        ph = get_placeholder(db_type)
        created_at = datetime.date.today().strftime('%d-%m-%Y')
        cursor.execute(f"INSERT INTO comments (devotional_id, user_id, body, is_question, status, created_at) VALUES ({ph}, {ph}, {ph}, {ph}, 'pending', {ph})",
            (devotional_id, current_user['id'], body, is_question, created_at))
        conn.commit()
        conn.close()
        notify_admin_comment(current_user['name'], body, is_question, devotional_id)
        session['comment_msg'] = 'Thank you! Your comment will appear once it has been approved.'
    return redirect(url_for('devotional_detail', devotional_id=devotional_id) + '#community')

@app.route('/comment/<int:comment_id>/report', methods=['POST'])
def report_comment(comment_id):
    current_user = get_current_user()
    if not current_user:
        return redirect(url_for('login'))
    conn, db_type = get_db_connection()
    cursor = conn.cursor()
    ph = get_placeholder(db_type)
    cursor.execute(f'SELECT devotional_id FROM comments WHERE id = {ph}', (comment_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return redirect(url_for('home'))
    cursor.execute(f'UPDATE comments SET report_count = COALESCE(report_count, 0) + 1 WHERE id = {ph}', (comment_id,))
    conn.commit()
    conn.close()
    session['comment_msg'] = 'Thank you. We will review this comment.'
    return redirect(url_for('devotional_detail', devotional_id=row[0]) + '#community')

@app.route('/block/<int:user_id>', methods=['POST'])
def block_user(user_id):
    current_user = get_current_user()
    if not current_user:
        return redirect(url_for('login'))
    if user_id != current_user['id']:
        conn, db_type = get_db_connection()
        cursor = conn.cursor()
        ph = get_placeholder(db_type)
        cursor.execute(f'SELECT id FROM user_blocks WHERE blocker_id = {ph} AND blocked_id = {ph}', (current_user['id'], user_id))
        if not cursor.fetchone():
            cursor.execute(f'INSERT INTO user_blocks (blocker_id, blocked_id) VALUES ({ph}, {ph})', (current_user['id'], user_id))
            conn.commit()
        conn.close()
        session['comment_msg'] = 'User blocked. You will no longer see their comments.'
    return redirect(request.referrer or url_for('home'))

@app.route('/admin/comments', methods=['GET', 'POST'])
def admin_comments():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    conn, db_type = get_db_connection()
    cursor = conn.cursor()
    ph = get_placeholder(db_type)
    if request.method == 'POST':
        comment_id = request.form.get('comment_id')
        action = request.form.get('action')
        if comment_id and action == 'approve':
            cursor.execute(f"UPDATE comments SET status = 'approved' WHERE id = {ph}", (comment_id,))
        elif comment_id and action == 'hide':
            cursor.execute(f"UPDATE comments SET status = 'hidden' WHERE id = {ph}", (comment_id,))
        elif comment_id and action == 'delete':
            cursor.execute(f'DELETE FROM comments WHERE id = {ph}', (comment_id,))
        conn.commit()
        conn.close()
        return redirect(url_for('admin_comments'))
    cursor.execute("SELECT c.id, u.name, u.email, c.body, c.is_question, c.status, COALESCE(c.report_count, 0), c.devotional_id FROM comments c JOIN users u ON u.id = c.user_id WHERE c.status = 'pending' OR COALESCE(c.report_count, 0) > 0 ORDER BY c.id DESC")
    items = [{'id': r[0], 'name': r[1], 'email': r[2], 'body': r[3], 'is_question': bool(r[4]), 'status': r[5], 'report_count': r[6], 'devotional_id': r[7]} for r in cursor.fetchall()]
    conn.close()
    return render_template_string(COMMENTS_ADMIN_PAGE, items=items)

@app.route('/sermons')
def sermons_page():
    sermons = load_sermons()
    keyword = request.args.get('search', '')
    if keyword:
        sermons = [s for s in sermons if
                  keyword.lower() in s['title'].lower() or
                  keyword.lower() in s['description'].lower()]
    return render_template('sermons.html', sermons=sermons, keyword=keyword)

@app.route('/sermons/<int:sermon_id>')
def sermon_detail(sermon_id):
    conn, db_type = get_db_connection()
    cursor = conn.cursor()
    ph = get_placeholder(db_type)
    cursor.execute(f'SELECT id, title, date, description, video_url FROM sermons WHERE id = {ph}', (sermon_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        sermon = {
            'id': row[0],
            'title': row[1],
            'date': row[2],
            'description': row[3],
            'video_url': row[4]
        }
        current_user = get_current_user()
        favourited = False
        if current_user:
            favourited = is_favourited(current_user['id'], 'sermon', sermon_id)
        return render_template('sermon_detail.html', sermon=sermon,
            current_user=current_user, favourited=favourited)
    else:
        return 'Sermon not found', 404

@app.route('/favourite/<item_type>/<int:item_id>', methods=['POST'])
def toggle_favourite(item_type, item_id):
    current_user = get_current_user()
    if not current_user:
        return redirect(url_for('login'))
    conn, db_type = get_db_connection()
    cursor = conn.cursor()
    ph = get_placeholder(db_type)
    cursor.execute(f'SELECT id FROM favourites WHERE user_id = {ph} AND item_type = {ph} AND item_id = {ph}',
        (current_user['id'], item_type, item_id))
    existing = cursor.fetchone()
    if existing:
        cursor.execute(f'DELETE FROM favourites WHERE id = {ph}', (existing[0],))
    else:
        cursor.execute(f'INSERT INTO favourites (user_id, item_type, item_id) VALUES ({ph}, {ph}, {ph})',
            (current_user['id'], item_type, item_id))
    conn.commit()
    conn.close()
    if item_type == 'devotional':
        return redirect(url_for('devotional_detail', devotional_id=item_id))
    else:
        return redirect(url_for('sermon_detail', sermon_id=item_id))

@app.route('/welcome')
def welcome():
    current_user = get_current_user()
    if current_user:
        return redirect(url_for('home'))
    return render_template('welcome.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

_device_table_ready = False

def _ensure_device_table():
    global _device_table_ready
    if _device_table_ready:
        return
    conn, db_type = get_db_connection()
    cursor = conn.cursor()
    if db_type == 'postgresql':
        cursor.execute("CREATE TABLE IF NOT EXISTS device_tokens (id SERIAL PRIMARY KEY, user_id INTEGER, token TEXT NOT NULL, platform TEXT, created_at TEXT)")
    else:
        cursor.execute("CREATE TABLE IF NOT EXISTS device_tokens (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, token TEXT NOT NULL, platform TEXT, created_at TEXT)")
    conn.commit()
    conn.close()
    _device_table_ready = True

@app.route('/api/device-token', methods=['POST'])
def save_device_token():
    from flask import jsonify as _jsonify
    data = request.get_json(silent=True) or {}
    token = (data.get('token') or '').strip()
    platform = (data.get('platform') or 'ios').strip()[:20]
    if not token or len(token) > 500:
        return _jsonify({'ok': False}), 400
    user = get_current_user()
    user_id = user['id'] if user else None
    _ensure_device_table()
    conn, db_type = get_db_connection()
    cursor = conn.cursor()
    ph = get_placeholder(db_type)
    cursor.execute(f'DELETE FROM device_tokens WHERE token = {ph}', (token,))
    cursor.execute(f'INSERT INTO device_tokens (user_id, token, platform, created_at) VALUES ({ph}, {ph}, {ph}, {ph})',
                   (user_id, token, platform, datetime.date.today().strftime('%d-%m-%Y')))
    conn.commit()
    conn.close()
    return _jsonify({'ok': True})

PUSH_TEST_HTML = r'''<!DOCTYPE html><html><head><meta name='viewport' content='width=device-width, initial-scale=1.0, viewport-fit=cover'><title>Notification test</title></head>
<body style='background:#0F0F14;color:#fff;font-family:sans-serif;padding:calc(20px + env(safe-area-inset-top)) 16px 40px;'>
<h2>Notification test</h2>
<pre id='out' style='white-space:pre-wrap;font-size:13px;color:#C8DBC9;'>Loading...</pre>
<button onclick='checkPerm()' style='background:#C9A84C;color:#0F0F14;border:none;border-radius:20px;font-weight:700;padding:10px 18px;margin:6px 6px 6px 0;'>1. Check permission</button>
<button onclick='askAndToken()' style='background:#C9A84C;color:#0F0F14;border:none;border-radius:20px;font-weight:700;padding:10px 18px;margin:6px 0;'>2. Ask and get token</button>
<p><a href='/' style='color:#C9A84C;'>Back to home</a></p>
<script>
var out = document.getElementById('out');
function log(t) { out.textContent += '\n' + t; }
var C = window.Capacitor;
out.textContent = 'Capacitor present: ' + (!!C);
if (C) {
  log('native: ' + (C.isNativePlatform ? C.isNativePlatform() : 'n/a'));
  log('platform: ' + (C.getPlatform ? C.getPlatform() : 'n/a'));
  log('plugins: ' + Object.keys(C.Plugins || {}).join(', '));
}
var FM = C && C.Plugins && C.Plugins.FirebaseMessaging;
log('FirebaseMessaging plugin: ' + (!!FM));
function checkPerm() {
  if (!FM) { log('no plugin'); return; }
  FM.checkPermissions().then(function (r) { log('permission: ' + JSON.stringify(r)); }).catch(function (e) { log('error: ' + e); });
}
function askAndToken() {
  if (!FM) { log('no plugin'); return; }
  FM.requestPermissions().then(function (r) {
    log('asked: ' + JSON.stringify(r));
    return FM.getToken();
  }).then(function (t) {
    log('token starts: ' + String(t.token).slice(0, 12) + ' length ' + String(t.token).length);
    return fetch('/api/device-token', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({token: t.token, platform: 'ios'}), credentials: 'same-origin'});
  }).then(function (r) { log('server said: ' + r.status); }).catch(function (e) { log('error: ' + e); });
}
</script></body></html>'''

@app.route('/push-test')
def push_test():
    return PUSH_TEST_HTML

@app.route('/cron/send-push')
def cron_send_push():
    from flask import jsonify, request
    import os, json, hmac
    import requests as _rq
    key = os.environ.get('CRON_KEY') or ''
    given = request.headers.get('X-Cron-Key') or request.args.get('key') or ''
    if not key or not hmac.compare_digest(key.encode(), given.encode()):
        return jsonify({'ok': False, 'error': 'not allowed'}), 403
    try:
        from google.oauth2 import service_account
        from google.auth.transport.requests import Request as GReq
        info = json.loads(os.environ['FIREBASE_SERVICE_ACCOUNT'])
        creds = service_account.Credentials.from_service_account_info(info, scopes=['https://www.googleapis.com/auth/firebase.messaging'])
        creds.refresh(GReq())
    except Exception as e:
        return jsonify({'ok': False, 'error': 'key problem: ' + str(e)[:200]}), 500
    url = 'https://fcm.googleapis.com/v1/projects/' + info['project_id'] + '/messages:send'
    headers = {'Authorization': 'Bearer ' + creds.token, 'Content-Type': 'application/json'}
    _ensure_device_table()
    conn, db_type = get_db_connection()
    ph = get_placeholder(db_type)
    cur = conn.cursor()
    cur.execute('SELECT token FROM device_tokens')
    rows = cur.fetchall()
    tokens = [(r['token'] if hasattr(r, 'keys') else r[0]) for r in rows]
    sent = 0
    removed = 0
    failed = 0
    notes = []
    for tok in tokens:
        payload = {'message': {'token': tok,
                   'notification': {'title': 'Fellowship With The Word', 'body': 'Your daily devotional is ready. Take a moment with the Word.'},
                   'apns': {'payload': {'aps': {'sound': 'default'}}},
                   'data': {'url': '/'}}}
        try:
            resp = _rq.post(url, headers=headers, json=payload, timeout=15)
        except Exception as e:
            failed += 1
            notes.append('network: ' + str(e)[:80])
            continue
        if resp.status_code == 200:
            sent += 1
        elif resp.status_code == 404 or 'UNREGISTERED' in resp.text:
            cur.execute('DELETE FROM device_tokens WHERE token = ' + ph, (tok,))
            removed += 1
        else:
            failed += 1
            notes.append(str(resp.status_code) + ': ' + resp.text[:150])
    conn.commit()
    conn.close()
    return jsonify({'ok': True, 'phones': len(tokens), 'sent': sent, 'removed': removed, 'failed': failed, 'notes': notes[:3]})

@app.route('/terms')
def terms():
    return render_template('terms.html')

@app.route('/privacy')
def privacy():
    return render_template('privacy.html')

@app.route('/bible')
def bible():
    selected_book = request.args.get('book', '')
    selected_chapter = request.args.get('chapter', '')
    verses = []
    verse_reference = None
    error = None
    chapters = []
    if selected_book:
        chapter_count = BOOK_CHAPTERS.get(selected_book, 0)
        chapters = list(range(1, chapter_count + 1))
    if selected_book and selected_chapter:
        try:
            reference = f'{selected_book}+{selected_chapter}'
            response = requests.get(f'https://bible-api.com/{reference}')
            data = response.json()
            if 'error' in data:
                error = 'Chapter not found. Please try again.'
            else:
                verses = data.get('verses', [])
                verse_reference = data.get('reference', '')
        except:
            error = 'Something went wrong. Please try again.'
    return render_template('bible.html',
        verses=verses,
        verse_reference=verse_reference,
        error=error,
        selected_book=selected_book,
        selected_chapter=selected_chapter,
        chapters=chapters,
        old_testament=OLD_TESTAMENT,
        new_testament=NEW_TESTAMENT)

@app.route('/bible/search')
def bible_search():
    reference = request.args.get('reference', '')
    verses = []
    verse_reference = None
    error = None
    if reference:
        try:
            response = requests.get(f'https://bible-api.com/{reference}')
            data = response.json()
            if 'error' in data:
                error = 'Verse not found. Try a format like John 3:16 or Romans 8.'
            else:
                verses = data.get('verses', [])
                verse_reference = data.get('reference', '')
        except:
            error = 'Something went wrong. Please try again.'
    return render_template('bible_search.html',
        verses=verses,
        verse_reference=verse_reference,
        error=error,
        reference=reference)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    error = None
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        agreed = request.form.get('agree_terms')
        if not name or not email or not password:
            error = 'Please fill in all fields.'
        elif not agreed:
            error = 'Please tick the box to agree to the Terms of Use.'
        else:
            conn, db_type = get_db_connection()
            cursor = conn.cursor()
            ph = get_placeholder(db_type)
            cursor.execute(f'SELECT id FROM users WHERE email = {ph}', (email,))
            existing = cursor.fetchone()
            if existing:
                error = 'An account with this email already exists.'
                conn.close()
            else:
                password_hash = generate_password_hash(password)
                created_at = datetime.date.today().strftime('%d-%m-%Y')
                if db_type == 'postgresql':
                    cursor.execute(
                        f'INSERT INTO users (name, email, password_hash, created_at) VALUES ({ph}, {ph}, {ph}, {ph}) RETURNING id',
                        (name, email, password_hash, created_at)
                    )
                    new_id = cursor.fetchone()[0]
                else:
                    cursor.execute(
                        f'INSERT INTO users (name, email, password_hash, created_at) VALUES ({ph}, {ph}, {ph}, {ph})',
                        (name, email, password_hash, created_at)
                    )
                    new_id = cursor.lastrowid
                conn.commit()
                conn.close()
                session.permanent = True
                session['user_id'] = new_id
                return redirect(url_for('profile'))
    return render_template('signup.html', error=error)

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        conn, db_type = get_db_connection()
        cursor = conn.cursor()
        ph = get_placeholder(db_type)
        cursor.execute(f'SELECT id, password_hash FROM users WHERE email = {ph}', (email,))
        row = cursor.fetchone()
        conn.close()
        if row and check_password_hash(row[1], password):
            session.permanent = True
            session['user_id'] = row[0]
            return redirect(url_for('profile'))
        else:
            error = 'Incorrect email or password.'
    return render_template('login.html', error=error)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

@app.route('/delete-account', methods=['GET', 'POST'])
def delete_account():
    current_user = get_current_user()
    if not current_user:
        return redirect(url_for('login'))
    error = None
    if request.method == 'POST':
        password = request.form.get('password')
        conn, db_type = get_db_connection()
        cursor = conn.cursor()
        ph = get_placeholder(db_type)
        cursor.execute(f'SELECT password_hash FROM users WHERE id = {ph}', (current_user['id'],))
        row = cursor.fetchone()
        if row and check_password_hash(row[0], password):
            cursor.execute(f'DELETE FROM favourites WHERE user_id = {ph}', (current_user['id'],))
            cursor.execute(f'DELETE FROM users WHERE id = {ph}', (current_user['id'],))
            conn.commit()
            conn.close()
            session.clear()
            return redirect(url_for('home'))
        else:
            error = 'Incorrect password. Account not deleted.'
            conn.close()
    return render_template('delete_account.html', current_user=current_user, error=error)

@app.route('/profile')
def profile():
    current_user = get_current_user()
    if not current_user:
        return redirect(url_for('login'))
    conn, db_type = get_db_connection()
    cursor = conn.cursor()
    ph = get_placeholder(db_type)
    cursor.execute(f'SELECT item_id FROM favourites WHERE user_id = {ph} AND item_type = {ph}',
        (current_user['id'], 'devotional'))
    fav_devotional_ids = [row[0] for row in cursor.fetchall()]
    cursor.execute(f'SELECT item_id FROM favourites WHERE user_id = {ph} AND item_type = {ph}',
        (current_user['id'], 'sermon'))
    fav_sermon_ids = [row[0] for row in cursor.fetchall()]
    conn.close()
    all_devotionals = load_devotionals()
    favourite_devotionals = [d for d in all_devotionals if d['id'] in fav_devotional_ids]
    all_sermons = load_sermons()
    favourite_sermons = [s for s in all_sermons if s['id'] in fav_sermon_ids]
    return render_template('profile.html', current_user=current_user,
        favourite_devotionals=favourite_devotionals, favourite_sermons=favourite_sermons)

# ---------- Newsletter ----------
from itsdangerous import URLSafeSerializer, BadSignature
from markupsafe import escape as html_escape
from flask import render_template_string

SITE_URL = os.environ.get('SITE_URL', 'https://fellowshipwiththeword.org')
NEWSLETTER_FROM = os.environ.get('NEWSLETTER_FROM', 'Fellowship With The Word <hello@fellowshipwiththeword.org>')

UNSUB_PAGE = '''{% extends 'base.html' %}
{% block content %}
<div style="max-width:480px;margin:40px auto;text-align:center;font-family:Inter,sans-serif;color:white;">
{% if bad %}<p>This unsubscribe link is not valid.</p>
{% elif done %}<h2>You have been unsubscribed</h2><p>You will not get any more emails from us. Your account is unchanged.</p>
{% else %}<h2>Unsubscribe from emails?</h2><p>You will stop getting newsletters and updates. Your account stays as it is.</p>
<form method="POST"><button type="submit" style="background:#C9A84C;color:#0F0F14;border:none;padding:12px 28px;border-radius:25px;font-weight:700;cursor:pointer;">Yes, unsubscribe me</button></form>
{% endif %}
</div>
{% endblock %}'''

NEWSLETTER_PAGE = '''{% extends 'base.html' %}
{% block content %}
<div style="max-width:640px;margin:30px auto;font-family:Inter,sans-serif;color:white;">
<h2 style="color:#C9A84C;">Send a newsletter</h2>
<p>This will go to <strong>{{ count }}</strong> people who have not unsubscribed.</p>
{% if msg %}<p style="background:#2D2640;padding:12px;border-radius:8px;">{{ msg }}</p>{% endif %}
<form method="POST">
<input name="subject" value="{{ subject }}" placeholder="Subject" style="width:100%;padding:10px;margin-bottom:10px;border-radius:8px;border:1px solid #3D3555;background:#1a1a22;color:white;box-sizing:border-box;">
<textarea name="body" rows="12" placeholder="Write your message here..." style="width:100%;padding:10px;margin-bottom:10px;border-radius:8px;border:1px solid #3D3555;background:#1a1a22;color:white;box-sizing:border-box;">{{ body }}</textarea>
<input name="test_email" value="{{ test_email }}" placeholder="Your email address, for a test" style="width:100%;padding:10px;margin-bottom:10px;border-radius:8px;border:1px solid #3D3555;background:#1a1a22;color:white;box-sizing:border-box;">
<button type="submit" name="action" value="test" style="background:transparent;color:#C9A84C;border:1px solid #C9A84C;padding:10px 22px;border-radius:25px;font-weight:700;cursor:pointer;margin-right:8px;">Send test to this address</button>
<button type="submit" name="action" value="send" onclick="return confirm('Send this to everyone on the list?');" style="background:#C9A84C;color:#0F0F14;border:none;padding:11px 24px;border-radius:25px;font-weight:700;cursor:pointer;">Send to everyone</button>
</form>
</div>
{% endblock %}'''

def unsub_serializer():
    return URLSafeSerializer(app.secret_key, salt='newsletter-unsub')

def unsub_link(user_id):
    return SITE_URL + '/unsubscribe/' + unsub_serializer().dumps(user_id)

def build_email(name, message, user_id):
    link = unsub_link(user_id)
    body = str(html_escape(message)).replace(chr(10), '<br>')
    first = (name or 'friend').split(' ')[0]
    html = ('<div style="font-family:Arial,sans-serif;max-width:560px;margin:0 auto;padding:20px;color:#222;line-height:1.6;">'
        '<p>Hi ' + str(html_escape(first)) + ',</p>'
        '<p>' + body + '</p>'
        '<hr style="border:none;border-top:1px solid #ddd;margin:30px 0;">'
        '<p style="font-size:12px;color:#777;">You are receiving this because you have an account at Fellowship With The Word. '
        '<a href="' + link + '">Unsubscribe</a></p></div>')
    return html, link

def send_emails(items, subject, message):
    api_key = os.environ.get('RESEND_API_KEY')
    if not api_key:
        return False, 'RESEND_API_KEY is not set on this server.'
    payload = []
    for name, email, uid in items:
        html, link = build_email(name, message, uid)
        payload.append({
            'from': NEWSLETTER_FROM,
            'to': [email],
            'subject': subject,
            'html': html,
            'headers': {'List-Unsubscribe': '<' + link + '>', 'List-Unsubscribe-Post': 'List-Unsubscribe=One-Click'}
        })
    for i in range(0, len(payload), 100):
        r = requests.post('https://api.resend.com/emails/batch',
            headers={'Authorization': 'Bearer ' + api_key, 'Content-Type': 'application/json'},
            json=payload[i:i + 100], timeout=25)
        if r.status_code != 200:
            return False, str(r.status_code) + ' ' + r.text[:300]
    return True, 'ok'

@app.route('/unsubscribe/<token>', methods=['GET', 'POST'])
def unsubscribe(token):
    try:
        user_id = unsub_serializer().loads(token)
    except BadSignature:
        return render_template_string(UNSUB_PAGE, done=False, bad=True), 400
    if request.method == 'POST':
        conn, db_type = get_db_connection()
        cursor = conn.cursor()
        ph = get_placeholder(db_type)
        cursor.execute(f'UPDATE users SET email_opt_out = 1 WHERE id = {ph}', (user_id,))
        conn.commit()
        conn.close()
        return render_template_string(UNSUB_PAGE, done=True, bad=False)
    return render_template_string(UNSUB_PAGE, done=False, bad=False)

@app.route('/admin/newsletter', methods=['GET', 'POST'])
def admin_newsletter():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    conn, db_type = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id, name, email FROM users WHERE COALESCE(email_opt_out, 0) = 0')
    recipients = cursor.fetchall()
    conn.close()
    msg = session.pop('nl_msg', None)
    subject = ''
    body = ''
    test_email = ''
    if request.method == 'POST':
        subject = (request.form.get('subject') or '').strip()
        body = (request.form.get('body') or '').strip()
        test_email = (request.form.get('test_email') or '').strip()
        action = request.form.get('action')
        if not subject or not body:
            msg = 'Please fill in the subject and the message.'
        elif action == 'test':
            if not test_email:
                msg = 'Please type your email address for the test.'
            else:
                ok, info = send_emails([('Test', test_email, 0)], subject, body)
                msg = ('Test sent to ' + test_email + '. Check your inbox and spam folder.') if ok else ('Test failed: ' + info)
        elif action == 'send':
            items = [(r[1], r[2], r[0]) for r in recipients]
            ok, info = send_emails(items, subject, body)
            session['nl_msg'] = ('Sent to ' + str(len(items)) + ' people.') if ok else ('Sending failed: ' + info)
            return redirect(url_for('admin_newsletter'))
    return render_template_string(NEWSLETTER_PAGE, count=len(recipients), msg=msg,
        subject=subject, body=body, test_email=test_email)

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    error = None
    if request.method == 'POST':
        password = request.form.get('password')
        if password == os.environ.get('ADMIN_PASSWORD'):
            session['admin'] = True
            return redirect(url_for('add_devotional'))
        else:
            error = 'Incorrect password. Please try again.'
    return render_template('admin_login.html', error=error)

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin', None)
    return redirect(url_for('home'))

@app.route('/add-devotional', methods=['GET', 'POST'])
def add_devotional():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    message = None
    if request.method == 'POST':
        title = request.form.get('title')
        verse = request.form.get('verse')
        explanation = request.form.get('explanation')
        date = request.form.get('date')
        conn, db_type = get_db_connection()
        cursor = conn.cursor()
        ph = get_placeholder(db_type)
        cursor.execute(
            f'INSERT INTO devotionals (title, verse, explanation, date) VALUES ({ph}, {ph}, {ph}, {ph})',
            (title, verse, explanation, date)
        )
        conn.commit()
        conn.close()
        message = 'Devotional saved successfully.'
    devotionals = load_devotionals()
    devotionals.sort(key=lambda x: datetime.datetime.strptime(x['date'], '%d-%m-%Y') if x['date'] and len(x['date']) == 10 else datetime.datetime.min)
    return render_template('add_devotional.html', message=message, devotionals=devotionals)

@app.route('/edit-devotional/<int:devotional_id>', methods=['GET', 'POST'])
def edit_devotional(devotional_id):
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    conn, db_type = get_db_connection()
    cursor = conn.cursor()
    ph = get_placeholder(db_type)
    message = None
    if request.method == 'POST':
        title = request.form.get('title')
        verse = request.form.get('verse')
        explanation = request.form.get('explanation')
        date = request.form.get('date')
        cursor.execute(
            f'UPDATE devotionals SET title = {ph}, verse = {ph}, explanation = {ph}, date = {ph} WHERE id = {ph}',
            (title, verse, explanation, date, devotional_id)
        )
        conn.commit()
        conn.close()
        message = 'Devotional updated successfully.'
        return render_template('edit_devotional.html', devotional={
            'id': devotional_id, 'title': title, 'verse': verse,
            'explanation': explanation, 'date': date
        }, message=message)
    cursor.execute(f'SELECT id, title, verse, explanation, date FROM devotionals WHERE id = {ph}', (devotional_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        devotional = {
            'id': row[0], 'title': row[1], 'verse': row[2],
            'explanation': row[3], 'date': row[4]
        }
        return render_template('edit_devotional.html', devotional=devotional, message=message)
    return 'Devotional not found', 404

@app.route('/delete-devotional/<int:devotional_id>', methods=['POST'])
def delete_devotional(devotional_id):
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    conn, db_type = get_db_connection()
    cursor = conn.cursor()
    ph = get_placeholder(db_type)
    cursor.execute(f'DELETE FROM devotionals WHERE id = {ph}', (devotional_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('add_devotional'))

@app.route('/notes/<int:devotional_id>', methods=['GET', 'POST'])
def notes(devotional_id):
    current_user = get_current_user()
    if not current_user:
        return redirect(url_for('login'))
    conn, db_type = get_db_connection()
    cursor = conn.cursor()
    ph = get_placeholder(db_type)
    if request.method == 'POST':
        content = request.form.get('content')
        if content:
            created_at = datetime.date.today().strftime('%d-%m-%Y')
            cursor.execute(f'SELECT id FROM notes WHERE user_id = {ph} AND devotional_id = {ph}',
                (current_user['id'], devotional_id))
            existing = cursor.fetchone()
            if existing:
                cursor.execute(f'UPDATE notes SET content = {ph}, created_at = {ph} WHERE id = {ph}',
                    (content, created_at, existing[0]))
            else:
                cursor.execute(f'INSERT INTO notes (user_id, devotional_id, content, created_at) VALUES ({ph}, {ph}, {ph}, {ph})',
                    (current_user['id'], devotional_id, content, created_at))
            conn.commit()
        conn.close()
        return redirect(url_for('devotional_detail', devotional_id=devotional_id))
    cursor.execute(f'SELECT content FROM notes WHERE user_id = {ph} AND devotional_id = {ph}',
        (current_user['id'], devotional_id))
    row = cursor.fetchone()
    conn.close()
    note = row[0] if row else ''
    conn2, db_type2 = get_db_connection()
    cursor2 = conn2.cursor()
    cursor2.execute(f'SELECT id, title, verse, explanation, date FROM devotionals WHERE id = {ph}', (devotional_id,))
    row2 = cursor2.fetchone()
    conn2.close()
    devotional = {'id': row2[0], 'title': row2[1], 'verse': row2[2], 'explanation': row2[3], 'date': row2[4]}
    daily_image = get_daily_image()
    return render_template('notes.html', devotional=devotional, note=note, current_user=current_user, daily_image=daily_image)

@app.route('/add-sermon', methods=['GET', 'POST'])
def add_sermon():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    message = None
    if request.method == 'POST':
        title = request.form.get('title')
        date = request.form.get('date')
        description = request.form.get('description')
        video_url = request.form.get('video_url')
        conn, db_type = get_db_connection()
        cursor = conn.cursor()
        ph = get_placeholder(db_type)
        cursor.execute(
            f'INSERT INTO sermons (title, date, description, video_url) VALUES ({ph}, {ph}, {ph}, {ph})',
            (title, date, description, video_url)
        )
        conn.commit()
        conn.close()
        message = 'Sermon saved successfully.'
    return render_template('add_sermon.html', message=message)

@app.route('/static/sw.js')
def service_worker():
    return send_from_directory('static', 'sw.js', mimetype='application/javascript')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)




































