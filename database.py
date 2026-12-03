# -*- coding: utf-8 -*-
"""
Database Management & Authentication Models
===========================================
SQLite database manager providing user authentication, role-based access control,
secure password hashing via werkzeug.security, prediction history logging,
and admin management.
"""

import os
import sqlite3
import secrets
from datetime import datetime
from typing import Optional, Dict, Any, List
from werkzeug.security import generate_password_hash, check_password_hash

DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), 'blood_group_app.db'))

def get_db_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(default_admin_email: str = "admin@raktamitra.org", default_admin_pass: str = "Admin@12345") -> None:
    """Initialize database tables and create the default administrator if not present."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # 1. Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user',  -- 'user' or 'admin'
                is_active INTEGER NOT NULL DEFAULT 1, -- 1 active, 0 deactivated
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP
            )
        ''')
        
        # 2. Prediction History table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS prediction_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                predicted_blood_group TEXT NOT NULL,
                confidence REAL NOT NULL,
                model_used TEXT NOT NULL,
                scanner_source TEXT DEFAULT 'Upload',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
            )
        ''')
        
        # 3. Create initial admin if none exists
        cursor.execute("SELECT id FROM users WHERE role = 'admin' LIMIT 1")
        admin = cursor.fetchone()
        if not admin:
            hashed_pw = generate_password_hash(default_admin_pass)
            cursor.execute('''
                INSERT INTO users (full_name, email, password_hash, role, is_active)
                VALUES (?, ?, ?, 'admin', 1)
            ''', ('System Administrator', default_admin_email.lower().strip(), hashed_pw))
            print(f"[*] Initial Admin account seeded: {default_admin_email}")
            
        conn.commit()

# --- User Management Functions ---

def register_user(full_name: str, email: str, password: str) -> Dict[str, Any]:
    """Register a new standard user with hashed password."""
    email_clean = email.lower().strip()
    full_name_clean = full_name.strip()
    
    if not full_name_clean or len(full_name_clean) < 2:
        return {'success': False, 'error': 'Full name must be at least 2 characters.'}
        
    if not email_clean or '@' not in email_clean or '.' not in email_clean:
        return {'success': False, 'error': 'Please enter a valid email address.'}
        
    if not password or len(password) < 6:
        return {'success': False, 'error': 'Password must be at least 6 characters long.'}
        
    hashed = generate_password_hash(password)
    
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO users (full_name, email, password_hash, role, is_active)
                VALUES (?, ?, ?, 'user', 1)
            ''', (full_name_clean, email_clean, hashed))
            conn.commit()
            user_id = cursor.lastrowid
            return {
                'success': True,
                'user': {
                    'id': user_id,
                    'full_name': full_name_clean,
                    'email': email_clean,
                    'role': 'user'
                }
            }
    except sqlite3.IntegrityError:
        return {'success': False, 'error': 'An account with this email already exists.'}
    except Exception as e:
        return {'success': False, 'error': f'Registration failed: {str(e)}'}

def authenticate_user(email: str, password: str, required_role: Optional[str] = None) -> Dict[str, Any]:
    """Authenticate user credentials and check active status."""
    email_clean = email.lower().strip()
    
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email = ?", (email_clean,))
        user = cursor.fetchone()
        
        if not user:
            return {'success': False, 'error': 'Invalid email address or password.'}
            
        if not check_password_hash(user['password_hash'], password):
            return {'success': False, 'error': 'Invalid email address or password.'}
            
        if not user['is_active']:
            return {'success': False, 'error': 'Your account has been deactivated. Please contact an administrator.'}
            
        if required_role and user['role'] != required_role:
            if required_role == 'admin':
                return {'success': False, 'error': 'Access denied. Administrator privileges required.'}
            else:
                return {'success': False, 'error': 'Unauthorized role access.'}
                
        # Update last login
        cursor.execute("UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?", (user['id'],))
        conn.commit()
        
        return {
            'success': True,
            'user': {
                'id': user['id'],
                'full_name': user['full_name'],
                'email': user['email'],
                'role': user['role']
            }
        }

def get_user_by_id(user_id: int) -> Optional[Dict[str, Any]]:
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, full_name, email, role, is_active, created_at, last_login FROM users WHERE id = ?", (user_id,))
        user = cursor.fetchone()
        return dict(user) if user else None

# --- Admin Operations ---

def get_all_users() -> List[Dict[str, Any]]:
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT u.id, u.full_name, u.email, u.role, u.is_active, u.created_at, u.last_login,
                   COUNT(p.id) as prediction_count
            FROM users u
            LEFT JOIN prediction_history p ON u.id = p.user_id
            GROUP BY u.id
            ORDER BY u.created_at DESC
        """)
        rows = cursor.fetchall()
        return [dict(r) for r in rows]

def toggle_user_active_status(user_id: int, current_admin_id: int) -> Dict[str, Any]:
    if user_id == current_admin_id:
        return {'success': False, 'error': 'Administrators cannot deactivate their own account.'}
        
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT is_active, role FROM users WHERE id = ?", (user_id,))
        target = cursor.fetchone()
        if not target:
            return {'success': False, 'error': 'User not found.'}
            
        new_status = 0 if target['is_active'] else 1
        cursor.execute("UPDATE users SET is_active = ? WHERE id = ?", (new_status, user_id))
        conn.commit()
        return {'success': True, 'is_active': bool(new_status)}

def get_admin_dashboard_stats() -> Dict[str, Any]:
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'user'")
        total_users = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'user' AND is_active = 1")
        active_users = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM prediction_history")
        total_predictions = cursor.fetchone()[0]
        
        return {
            'total_users': total_users,
            'active_users': active_users,
            'total_predictions': total_predictions
        }

# --- Prediction Logging ---

def log_prediction(user_id: Optional[int], blood_group: str, confidence: float, model_used: str, scanner_source: str = 'Upload') -> None:
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO prediction_history (user_id, predicted_blood_group, confidence, model_used, scanner_source)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, blood_group, float(confidence), model_used, scanner_source))
            conn.commit()
    except Exception as e:
        print(f"[!] Warning logging prediction to DB: {e}")

def get_user_prediction_history(user_id: int, limit: int = 20) -> List[Dict[str, Any]]:
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, predicted_blood_group, confidence, model_used, scanner_source, created_at
            FROM prediction_history
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT ?
        ''', (user_id, limit))
        rows = cursor.fetchall()
        return [dict(r) for r in rows]

def get_all_prediction_history(limit: int = 50) -> List[Dict[str, Any]]:
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT p.id, p.predicted_blood_group, p.confidence, p.model_used, p.scanner_source, p.created_at,
                   u.full_name, u.email
            FROM prediction_history p
            LEFT JOIN users u ON p.user_id = u.id
            ORDER BY p.created_at DESC
            LIMIT ?
        ''', (limit,))
        rows = cursor.fetchall()
        return [dict(r) for r in rows]
