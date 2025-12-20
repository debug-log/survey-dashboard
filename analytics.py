import sqlite3
import datetime
import streamlit as st
DB_FILE = "visitors.db"

def init_db():
    """Initialize the SQLite database for visitor tracking."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS page_visits (
            visit_date TEXT,
            visitor_id TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (visit_date, visitor_id)
        )
    ''')
    conn.commit()
    conn.close()

def get_remote_ip():
    """Try to get the remote IP address of the user."""
    try:
        # Try new context headers (Streamlit 1.30+)
        if hasattr(st, "context") and hasattr(st.context, "headers"):
            headers = st.context.headers
        else:
            return "unknown"

        if headers is None:
            return "unknown"
            
        # X-Forwarded-For is usually set by proxies/load balancers
        x_forwarded_for = headers.get("X-Forwarded-For")
        if x_forwarded_for:
            return x_forwarded_for.split(",")[0]
        return headers.get("Remote-Addr") or "unknown"
    except Exception:
        return "unknown"

def track_visitor():
    """
    Tracks the visitor.
    Ensures unique count per device (IP) per day.
    """
    init_db()
    
    # 1. Get Visitor ID (IP)
    ip_address = get_remote_ip()
    today = datetime.date.today().isoformat()
    
    # If running locally, distinct IPs might be scarce, but it logic holds.
    # We use a composite PK (date, id) so INSERT OR IGNORE handles distinctness.
    
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    try:
        c.execute('''
            INSERT OR IGNORE INTO page_visits (visit_date, visitor_id)
            VALUES (?, ?)
        ''', (today, ip_address))
        conn.commit()
    except Exception as e:
        print(f"Tracking Error: {e}")
    finally:
        conn.close()

def get_visitor_stats():
    """
    Returns {'today': today_count, 'total': total_count}.
    today_count: Unique visitors today.
    total_count: Unique visitors all-time (or sum of daily uniques).
    """
    today = datetime.date.today().isoformat()
    
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    # Today's Unique Count
    c.execute('SELECT COUNT(*) FROM page_visits WHERE visit_date = ?', (today,))
    today_count = c.fetchone()[0]
    
    # Total Unique Count (This definition varies. Total hits vs Total Unique IDs vs Total Daily Uniques?)
    # Usually 'Total Visitors' is Sum of Daily Uniques or Total Unique IDs across all time.
    # Let's assume Sum of records (Total Visits) since we key by Date+ID.
    c.execute('SELECT COUNT(*) FROM page_visits')
    total_count = c.fetchone()[0]
    
    return {'today': today_count, 'total': total_count}

    except Exception as e:
        # st.error(f"Error reading stats: {e}")
        return {'today': 0, 'total': 0}
    finally:
        try:
            conn.close()
        except:
            pass
