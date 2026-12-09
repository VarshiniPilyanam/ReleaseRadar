
from flask import Flask, request, render_template_string, redirect, session
import sqlite3

import os
import urllib.request
import re
from werkzeug.security import generate_password_hash, check_password_hash
app = Flask(__name__)
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "dev-only-change-before-deployment"
)
DB_NAME = "releases.db"

def connect_db():
    return sqlite3.connect(DB_NAME)

def create_database():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS software (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            version TEXT NOT NULL,
            release_date TEXT,
            notes TEXT
        )
    """)

  
    cursor.execute("SELECT COUNT(*) FROM software")

    if cursor.fetchone()[0] == 0:
        sample_data = [
            ("Python", "3.14.1", "2026-10-07",
             "Performance improvements"),
            ("Google Chrome", "140.0", "2026-09-16",
             "Security updates"),
            ("Visual Studio Code", "1.105", "2026-09-10",
             "Editor improvements"),
            ("Node.js", "24.10.0", "2026-10-01",
             "Runtime improvements")
        ]

        cursor.executemany("""
            INSERT INTO software
            (name, version, release_date, notes)
            VALUES (?, ?, ?, ?)
        """, sample_data)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    cursor.execute("PRAGMA table_info(software)")
    columns = [column[1] for column in cursor.fetchall()]

    if "user_id" not in columns:
        cursor.execute("""
            ALTER TABLE software
            ADD COLUMN user_id INTEGER REFERENCES users(id)
        """)

    conn.commit()
    conn.close()


HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>ReleaseRadar</title>
    <style>
        body {
            font-family: Arial;
            background: #f1f5f9;
            padding: 30px;
        }
        .container {
            max-width: 900px;
            margin: auto;
        }
        h1 {
            text-align: center;
            color: #2563eb;
        }
        form {
            display: flex;
            gap: 10px;
            margin: 25px 0;
        }
        input {
            flex: 1;
            padding: 13px;
            border-radius: 8px;
            border: 1px solid #ccc;
        }
        button {
            background: #2563eb;
            color: white;
            border: none;
            padding: 13px 22px;
            border-radius: 8px;
            cursor: pointer;
        }
        .card {
            background: white;
            padding: 20px;
            margin: 15px 0;
            border-radius: 12px;
        }
        .version {
            color: #2563eb;
            font-weight: bold;
        }
       
.add-form {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 12px;
    width: 100%;
}

.add-form input,
.add-form button {
    width: 100%;
    box-sizing: border-box;
    min-width: 0;
}
 
.stats {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 15px;
    margin: 25px 0;
}

.stat-card {
    background: white;
    padding: 22px;
    border-radius: 14px;
    box-shadow: 0 3px 12px #ddd;
}

.stat-card h3 {
    color: #64748b;
    margin-bottom: 10px;
}

.stat-card p {
    color: #2563eb;
    font-size: 28px;
    font-weight: bold;
}

/* Professional ReleaseRadar UI */

body {
    font-family: 'Segoe UI', sans-serif;
    background: #f1f5f9;
    color: #1e293b;
}

h1 {
    color: #2563eb;
    font-weight: 800;
}

.card {
    background: white;
    padding: 28px;
    margin: 20px 0;
    border-radius: 18px;
    box-shadow: 0 5px 20px rgba(0,0,0,0.06);
    transition: transform 0.2s;
}

.card:hover {
    transform: translateY(-4px);
}

button, .btn {
    border: none;
    border-radius: 10px;
    padding: 13px 22px;
    background: #2563eb;
    color: white;
    font-weight: 600;
    cursor: pointer;
}

input, select {
    border: 1px solid #cbd5e1;
    border-radius: 10px;
    padding: 14px;
    font-size: 15px;
}

input:focus, select:focus {
    outline: 2px solid #93c5fd;
}

.stats {
    gap: 20px;
}

.stat-card {
    border-radius: 18px;
}

body {
    display: flex;
    margin: 0;
    padding: 0;
}

.sidebar {
    width: 240px;
    height: 100vh;
    background: rgba(23, 37, 84, 0.85);
    color: white;
    padding: 25px 15px;
    box-sizing: border-box;
    position: fixed;
    left: 0;
    top: 0;
    display: flex;
    flex-direction: column;
    z-index: 1000;
    border-radius: 0 20px 20px 0;
}

.container {
    margin-left: 260px;
    width: calc(100% - 280px);
}
 
.sidebar h2 {
    font-size: 21px;
    margin-bottom: 35px;
}

.sidebar a {
    display: block;
    color: white;
    text-decoration: none;
    padding: 15px;
    border-radius: 9px;
    margin: 8px 0;
}

.sidebar a:hover {
    background: #2563eb;
}

.container {
    margin-left: 260px;
    width: calc(100% - 290px);
    max-width: 1100px;
}

.sidebar-footer {
    margin-top: 50px;
    font-size: 13px;
}

/* ==================================
   RELEASE RADAR - AURORA GLASS THEME
================================== */

:root {
    --aurora-purple: #8b5cf6;
    --aurora-blue: #3b82f6;
    --aurora-pink: #ec4899;
    --glass-bg: rgba(255,255,255,0.68);
    --glass-border: rgba(255,255,255,0.75);
    --text-dark: #242044;
}

* {
    box-sizing: border-box;
}

body {
    margin: 0 !important;
    padding: 30px !important;
    min-height: 100vh;
    font-family: 'Segoe UI', sans-serif;
    color: var(--text-dark);
    background:
        radial-gradient(ellipse at 10% 10%,
            #e9d5ff 0%, transparent 38%),
        radial-gradient(ellipse at 90% 15%,
            #bfdbfe 0%, transparent 35%),
        radial-gradient(ellipse at 80% 90%,
            #fbcfe8 0%, transparent 38%),
        linear-gradient(135deg,#f8f7ff,#eef2ff,#fff1f8);
    background-attachment: fixed;
}

/* SIDEBAR */

.sidebar {
    background: linear-gradient(
        160deg,
        rgba(67,45,130,0.94),
        rgba(42,67,145,0.91),
        rgba(112,52,139,0.93)
    ) !important;

    backdrop-filter: blur(22px);
    -webkit-backdrop-filter: blur(22px);
    border: 1px solid rgba(255,255,255,0.2);
    border-radius: 22px;
    box-shadow: 0 15px 45px rgba(76,50,140,0.2);
    padding: 25px 16px !important;
    overflow: hidden;
    z-index: 10;
}

.sidebar h2 {
    color: white !important;
    font-weight: 800;
}

.sidebar a {
    color: rgba(255,255,255,0.9) !important;
    border: 1px solid transparent;
    border-radius: 12px !important;
    transition: all 0.25s ease;
}

.sidebar a:hover {
    background: rgba(255,255,255,0.16) !important;
    border-color: rgba(255,255,255,0.25);
    transform: translateX(4px);
}

.sidebar-footer {
    color: #ddd6fe;
}

/* MAIN DASHBOARD */

.container {
    max-width: 1100px !important;
    padding: 30px !important;
    background: rgba(255,255,255,0.25);
    border: 1px solid rgba(255,255,255,0.45);
    border-radius: 26px;
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    box-shadow: 0 15px 45px rgba(89,75,150,0.08);
}

/* HEADER */

h1 {
    color: #6845bd !important;
    font-size: clamp(30px,4vw,44px);
    font-weight: 850;
    letter-spacing: -1.5px;
}

h2, h3 {
    color: #30275c;
}

/* SEARCH AND INPUTS */

input, select {
    background: rgba(255,255,255,0.85) !important;
    border: 1px solid rgba(139,92,246,0.2) !important;
    border-radius: 13px !important;
    padding: 14px !important;
    transition: all 0.25s ease;
}

input:focus, select:focus {
    outline: none;
    border-color: #8b5cf6 !important;
    box-shadow: 0 0 0 4px rgba(139,92,246,0.12);
}

/* BUTTONS */

button {
    background: linear-gradient(
        110deg,#7655e8,#4387f5,#d45bc2
    ) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 14px 22px !important;
    font-weight: 700 !important;
    box-shadow: 0 7px 18px rgba(109,79,210,0.2);
    transition: all 0.25s ease;
}

button:hover {
    transform: translateY(-3px);
    box-shadow: 0 12px 25px rgba(109,79,210,0.3);
}

/* ANALYTICS BENTO CARDS */

.stats {
    display: grid;
    grid-template-columns: repeat(
        auto-fit,minmax(210px,1fr)
    );
    gap: 20px !important;
}

.stat-card {
    background: var(--glass-bg) !important;
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border: 1px solid var(--glass-border);
    border-radius: 22px !important;
    padding: 27px !important;
    box-shadow: 0 12px 30px rgba(86,68,145,0.09);
    transition: all 0.3s ease;
}

.stat-card:hover {
    transform: translateY(-6px);
    box-shadow: 0 18px 35px rgba(86,68,145,0.15);
}

.stat-card h3 {
    color: #71638f !important;
}

.stat-card p {
    color: #7552d8 !important;
    font-weight: 800;
}

/* SOFTWARE RELEASE CARDS */

.card {
    background: rgba(255,255,255,0.72) !important;
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid rgba(255,255,255,0.85);
    border-radius: 21px !important;
    padding: 26px !important;
    box-shadow: 0 10px 28px rgba(85,65,145,0.08);
    transition: all 0.3s ease;
}

.card:hover {
    transform: translateY(-5px);
    box-shadow: 0 16px 35px rgba(85,65,145,0.14);
}

.Version, .version {
    color: #7655dc !important;
    font-weight: 800;
}

/* LINKS */

a {
    transition: all 0.2s ease;
}

/* MOBILE RESPONSIVE */

@media (max-width: 760px) {

    body {
        display: block !important;
        padding: 12px !important;
    }

    .sidebar {
        position: relative !important;
        width: 100% !important;
        min-height: auto !important;
        border-radius: 17px;
        margin-bottom: 18px;
    }

    .sidebar h2 {
        margin-bottom: 12px !important;
    }

    .sidebar a {
        display: inline-block !important;
        padding: 10px !important;
        margin: 3px !important;
        font-size: 13px;
    }

    .sidebar-footer {
        margin-top: 12px !important;
    }

    .container {
        width: 100% !important;
        max-width: 100% !important;
        margin: 0 auto !important;
        padding: 17px !important;
    }

    .stats {
        grid-template-columns: 1fr 1fr;
    }

    .stat-card {
        padding: 17px !important;
    }

    form {
        flex-wrap: wrap;
    }
}

@media (max-width: 420px) {
    .stats {
        grid-template-columns: 1fr;
    }
}

/* ==================================
   RELEASE RADAR - AURORA GLASS THEME
================================== */

:root {
    --aurora-purple: #8b5cf6;
    --aurora-blue: #3b82f6;
    --aurora-pink: #ec4899;
    --glass-bg: rgba(255,255,255,0.68);
    --glass-border: rgba(255,255,255,0.75);
    --text-dark: #242044;
}

* {
    box-sizing: border-box;
}

body {
    margin: 0 !important;
    padding: 30px !important;
    min-height: 100vh;
    font-family: 'Segoe UI', sans-serif;
    color: var(--text-dark);
    background:
        radial-gradient(ellipse at 10% 10%,
            #e9d5ff 0%, transparent 38%),
        radial-gradient(ellipse at 90% 15%,
            #bfdbfe 0%, transparent 35%),
        radial-gradient(ellipse at 80% 90%,
            #fbcfe8 0%, transparent 38%),
        linear-gradient(135deg,#f8f7ff,#eef2ff,#fff1f8);
    background-attachment: fixed;
}

/* SIDEBAR */

.sidebar {
    background: linear-gradient(
        160deg,
        rgba(67,45,130,0.94),
        rgba(42,67,145,0.91),
        rgba(112,52,139,0.93)
    ) !important;

    backdrop-filter: blur(22px);
    -webkit-backdrop-filter: blur(22px);
    border: 1px solid rgba(255,255,255,0.2);
    border-radius: 22px;
    box-shadow: 0 15px 45px rgba(76,50,140,0.2);
    padding: 25px 16px !important;
    overflow: hidden;
    z-index: 10;
}

.sidebar h2 {
    color: white !important;
    font-weight: 800;
}

.sidebar a {
    color: rgba(255,255,255,0.9) !important;
    border: 1px solid transparent;
    border-radius: 12px !important;
    transition: all 0.25s ease;
}

.sidebar a:hover {
    background: rgba(255,255,255,0.16) !important;
    border-color: rgba(255,255,255,0.25);
    transform: translateX(4px);
}

.sidebar-footer {
    color: #ddd6fe;
}

/* MAIN DASHBOARD */

.container {
    max-width: 1100px !important;
    padding: 30px !important;
    background: rgba(255,255,255,0.25);
    border: 1px solid rgba(255,255,255,0.45);
    border-radius: 26px;
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    box-shadow: 0 15px 45px rgba(89,75,150,0.08);
}

/* HEADER */

h1 {
    color: #6845bd !important;
    font-size: clamp(30px,4vw,44px);
    font-weight: 850;
    letter-spacing: -1.5px;
}

h2, h3 {
    color: #30275c;
}

/* SEARCH AND INPUTS */

input, select {
    background: rgba(255,255,255,0.85) !important;
    border: 1px solid rgba(139,92,246,0.2) !important;
    border-radius: 13px !important;
    padding: 14px !important;
    transition: all 0.25s ease;
}

input:focus, select:focus {
    outline: none;
    border-color: #8b5cf6 !important;
    box-shadow: 0 0 0 4px rgba(139,92,246,0.12);
}

/* BUTTONS */

button {
    background: linear-gradient(
        110deg,#7655e8,#4387f5,#d45bc2
    ) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 14px 22px !important;
    font-weight: 700 !important;
    box-shadow: 0 7px 18px rgba(109,79,210,0.2);
    transition: all 0.25s ease;
}

button:hover {
    transform: translateY(-3px);
    box-shadow: 0 12px 25px rgba(109,79,210,0.3);
}

/* ANALYTICS BENTO CARDS */

.stats {
    display: grid;
    grid-template-columns: repeat(
        auto-fit,minmax(210px,1fr)
    );
    gap: 20px !important;
}

.stat-card {
    background: var(--glass-bg) !important;
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border: 1px solid var(--glass-border);
    border-radius: 22px !important;
    padding: 27px !important;
    box-shadow: 0 12px 30px rgba(86,68,145,0.09);
    transition: all 0.3s ease;
}

.stat-card:hover {
    transform: translateY(-6px);
    box-shadow: 0 18px 35px rgba(86,68,145,0.15);
}

.stat-card h3 {
    color: #71638f !important;
}

.stat-card p {
    color: #7552d8 !important;
    font-weight: 800;
}

/* SOFTWARE RELEASE CARDS */

.card {
    background: rgba(255,255,255,0.72) !important;
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid rgba(255,255,255,0.85);
    border-radius: 21px !important;
    padding: 26px !important;
    box-shadow: 0 10px 28px rgba(85,65,145,0.08);
    transition: all 0.3s ease;
}

.card:hover {
    transform: translateY(-5px);
    box-shadow: 0 16px 35px rgba(85,65,145,0.14);
}

.Version, .version {
    color: #7655dc !important;
    font-weight: 800;
}

/* LINKS */

a {
    transition: all 0.2s ease;
}

/* MOBILE RESPONSIVE */

@media (max-width: 760px) {

    body {
        display: block !important;
        padding: 12px !important;
    }

    .sidebar {
        position: relative !important;
        width: 100% !important;
        min-height: auto !important;
        border-radius: 17px;
        margin-bottom: 18px;
    }

    .sidebar h2 {
        margin-bottom: 12px !important;
    }

    .sidebar a {
        display: inline-block !important;
        padding: 10px !important;
        margin: 3px !important;
        font-size: 13px;
    }

    .sidebar-footer {
        margin-top: 12px !important;
    }

    .container {
        width: 100% !important;
        max-width: 100% !important;
        margin: 0 auto !important;
        padding: 17px !important;
    }

    .stats {
        grid-template-columns: 1fr 1fr;
    }

    .stat-card {
        padding: 17px !important;
    }

    form {
        flex-wrap: wrap;
    }
}

@media (max-width: 420px) {
    .stats {
        grid-template-columns: 1fr;
    }
}

/* ==================================
   RELEASE RADAR - AURORA GLASS THEME
================================== */

:root {
    --aurora-purple: #8b5cf6;
    --aurora-blue: #3b82f6;
    --aurora-pink: #ec4899;
    --glass-bg: rgba(255,255,255,0.68);
    --glass-border: rgba(255,255,255,0.75);
    --text-dark: #242044;
}

* {
    box-sizing: border-box;
}

body {
    margin: 0 !important;
    padding: 30px !important;
    min-height: 100vh;
    font-family: 'Segoe UI', sans-serif;
    color: var(--text-dark);
    background:
        radial-gradient(ellipse at 10% 10%,
            #e9d5ff 0%, transparent 38%),
        radial-gradient(ellipse at 90% 15%,
            #bfdbfe 0%, transparent 35%),
        radial-gradient(ellipse at 80% 90%,
            #fbcfe8 0%, transparent 38%),
        linear-gradient(135deg,#f8f7ff,#eef2ff,#fff1f8);
    background-attachment: fixed;
}

/* SIDEBAR */

.sidebar {
    background: linear-gradient(
        160deg,
        rgba(67,45,130,0.94),
        rgba(42,67,145,0.91),
        rgba(112,52,139,0.93)
    ) !important;

    backdrop-filter: blur(22px);
    -webkit-backdrop-filter: blur(22px);
    border: 1px solid rgba(255,255,255,0.2);
    border-radius: 22px;
    box-shadow: 0 15px 45px rgba(76,50,140,0.2);
    padding: 25px 16px !important;
    overflow: hidden;
    z-index: 10;
}

.sidebar h2 {
    color: white !important;
    font-weight: 800;
}

.sidebar a {
    color: rgba(255,255,255,0.9) !important;
    border: 1px solid transparent;
    border-radius: 12px !important;
    transition: all 0.25s ease;
}

.sidebar a:hover {
    background: rgba(255,255,255,0.16) !important;
    border-color: rgba(255,255,255,0.25);
    transform: translateX(4px);
}

.sidebar-footer {
    color: #ddd6fe;
}

/* MAIN DASHBOARD */

.container {
    max-width: 1100px !important;
    padding: 30px !important;
    background: rgba(255,255,255,0.25);
    border: 1px solid rgba(255,255,255,0.45);
    border-radius: 26px;
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    box-shadow: 0 15px 45px rgba(89,75,150,0.08);
}

/* HEADER */

h1 {
    color: #6845bd !important;
    font-size: clamp(30px,4vw,44px);
    font-weight: 850;
    letter-spacing: -1.5px;
}

h2, h3 {
    color: #30275c;
}

/* SEARCH AND INPUTS */

input, select {
    background: rgba(255,255,255,0.85) !important;
    border: 1px solid rgba(139,92,246,0.2) !important;
    border-radius: 13px !important;
    padding: 14px !important;
    transition: all 0.25s ease;
}

input:focus, select:focus {
    outline: none;
    border-color: #8b5cf6 !important;
    box-shadow: 0 0 0 4px rgba(139,92,246,0.12);
}

/* BUTTONS */

button {
    background: linear-gradient(
        110deg,#7655e8,#4387f5,#d45bc2
    ) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 14px 22px !important;
    font-weight: 700 !important;
    box-shadow: 0 7px 18px rgba(109,79,210,0.2);
    transition: all 0.25s ease;
}

button:hover {
    transform: translateY(-3px);
    box-shadow: 0 12px 25px rgba(109,79,210,0.3);
}

/* ANALYTICS BENTO CARDS */

.stats {
    display: grid;
    grid-template-columns: repeat(
        auto-fit,minmax(210px,1fr)
    );
    gap: 20px !important;
}

.stat-card {
    background: var(--glass-bg) !important;
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border: 1px solid var(--glass-border);
    border-radius: 22px !important;
    padding: 27px !important;
    box-shadow: 0 12px 30px rgba(86,68,145,0.09);
    transition: all 0.3s ease;
}

.stat-card:hover {
    transform: translateY(-6px);
    box-shadow: 0 18px 35px rgba(86,68,145,0.15);
}

.stat-card h3 {
    color: #71638f !important;
}

.stat-card p {
    color: #7552d8 !important;
    font-weight: 800;
}

/* SOFTWARE RELEASE CARDS */

.card {
    background: rgba(255,255,255,0.72) !important;
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid rgba(255,255,255,0.85);
    border-radius: 21px !important;
    padding: 26px !important;
    box-shadow: 0 10px 28px rgba(85,65,145,0.08);
    transition: all 0.3s ease;
}

.card:hover {
    transform: translateY(-5px);
    box-shadow: 0 16px 35px rgba(85,65,145,0.14);
}

.Version, .version {
    color: #7655dc !important;
    font-weight: 800;
}

/* LINKS */

a {
    transition: all 0.2s ease;
}

/* MOBILE RESPONSIVE */

@media (max-width: 760px) {

    body {
        display: block !important;
        padding: 12px !important;
    }

    .sidebar {
        position: relative !important;
        width: 100% !important;
        min-height: auto !important;
        border-radius: 17px;
        margin-bottom: 18px;
    }

    .sidebar h2 {
        margin-bottom: 12px !important;
    }

    .sidebar a {
        display: inline-block !important;
        padding: 10px !important;
        margin: 3px !important;
        font-size: 13px;
    }

    .sidebar-footer {
        margin-top: 12px !important;
    }

    .container {
        width: 100% !important;
        max-width: 100% !important;
        margin: 0 auto !important;
        padding: 17px !important;
    }

    .stats {
        grid-template-columns: 1fr 1fr;
    }

    .stat-card {
        padding: 17px !important;
    }

    form {
        flex-wrap: wrap;
    }
}

@media (max-width: 420px) {
    .stats {
        grid-template-columns: 1fr;
    }
}

/* Mobile Responsive Design */
@media (max-width: 600px) {

    .sidebar {
        width: 100%;
        height: auto;
        position: relative;
        padding: 15px;
        border-radius: 15px;
        flex-direction: row;
        flex-wrap: wrap;
    }

    .sidebar h2 {
        width: 100%;
        margin-bottom: 12px;
    }

    .sidebar a {
        flex: 1 1 40%;
        padding: 10px;
        margin: 4px;
        font-size: 14px;
    }

    .sidebar-footer {
        display: none;
    }

    .container {
        margin-left: 0;
        width: 100%;
        max-width: 100%;
        padding: 15px;
        box-sizing: border-box;
    }

    .stats {
        grid-template-columns: 1fr;
    }

    .software-card {
        width: 100%;
        box-sizing: border-box;
    }
}

    </style>
</head>
<body>

<div class="sidebar">
    <h2>🚀 ReleaseRadar</h2>

    <a href="/">🏠 Dashboard</a>
    <a href="/">💻 All Software</a>
    <a href="/#add-software">➕ Add Software</a>
    <a href="/check_updates">🔄 Check Updates</a>
<a href="/logout">🚪 Logout</a>
    <div class="sidebar-footer">
        <p>ReleaseRadar v1.0</p>
        <p>Developed by Varshini</p>
    </div>
</div>

<div class="container">

    <h1>🚀 ReleaseRadar</h1>
    <p style="text-align:center; font-size:20px; color:#7651c8; font-weight:bold;">
    Welcome back, {{ session.get('username') }}! 👋
</p>
    <p style="text-align:center">
        Software Release Tracking Dashboard
    </p>

    <form method="GET">
        <input name="search"
               placeholder="Search software..."
               value="{{ query }}">
        <button type="submit">Search</button>
    </form>

<div class="stats">
    <div class="stat-card">
        <h3>Total Software</h3>
        <p>{{ total_software }}</p>
    </div>

    <div class="stat-card">
        <h3>Latest Release</h3>
        <p style="font-size:18px;">
            {{ latest_release }}
        </p>
    </div>

    <div class="stat-card">
        <h3>Tracking Status</h3>
        <p>Active</p>
    </div>
</div>

<h2>➕ Add New Software</h2>

<form id="add-software" class="add-form" method="POST" action="/add">
    <input name="name" placeholder="Software Name" required>
    <input name="version" placeholder="Version" required>
    <input name="release_date" type="date" required>
    <input name="notes" placeholder="Release Notes">
       
<select name="category" required>
    <option value="">Select Category</option>
    <option value="Programming">Programming</option>
    <option value="Browsers">Browsers</option>
    <option value="Development Tools">Development Tools</option>
    <option value="Other">Other</option>
</select>
 
        <button type="submit">Add Software</button>
</form>

<div style="text-align:center; margin:20px 0;">
    <a href="/check_updates"
       style="background:#2563eb;
       color:white;
       padding:14px 25px;
       border-radius:10px;
       text-decoration:none;
       font-weight:bold;">
       🔄 Check Latest Updates
    </a>
</div>

    <h2>Latest Software Releases</h2>

    {% for item in software %}
    <div class="card">
        <h2>{{ item[1] }}</h2>
        <p>Version:
        <span class="version">{{ item[2] }}</span></p>
        <p>Release Date: {{ item[3] }}</p>
        <p>Release Notes: {{ item[4] }}</p>
    <p>Category: {{ item[5] }}</p>

<div style="display:flex; gap:10px; margin-top:15px;">
    <a href="/edit/{{ item[0] }}">✏️ Edit</a>

    <form method="POST" action="/delete/{{ item[0] }}">
        <button type="submit">🗑️ Delete</button>
    </form>
</div>

    </div>
    {% else %}
    <p>No software found.</p>
    {% endfor %}

</div>
</body>
</html>
"""

GITHUB_REPOS = {
    "Python": "python/cpython",
    "Node.js": "nodejs/node",
    "Visual Studio Code": "microsoft/vscode",
    "React": "facebook/react"
}


def get_latest_release(repo):
    url = f"https://api.github.com/repos/{repo}/releases/latest"

    req = urllib.request.Request(
        url,
        headers={"User-Agent": "ReleaseRadar-App"}
    )

    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode())

        return {
            "version": data.get("tag_name", "Unknown"),
            "date": data.get("published_at", "Unknown"),
            "url": data.get("html_url", "")
        }

    except Exception as error:
        return {
            "version": "Unavailable",
            "date": str(error),
            "url": ""
        }
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT password FROM users WHERE username = ?",
            (username,)
        )
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user[0], password):
            session["username"] = username
            return redirect("/")

        return "Invalid username or password"

    
    return render_template_string("""
        <!DOCTYPE html>
        <html>
        <head>
            <title>ReleaseRadar - Login</title>
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                * {
                    box-sizing: border-box;
                }

                body {
                    margin: 0;
                    min-height: 100vh;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    font-family: Arial, sans-serif;
                    background: linear-gradient(135deg, #667eea, #764ba2, #f093fb);
                    padding: 20px;
                }

                .login-card {
                    width: 100%;
                    max-width: 420px;
                    padding: 40px 32px;
                    text-align: center;
                    border-radius: 25px;
                    background: rgba(255, 255, 255, 0.20);
                    border: 1px solid rgba(255, 255, 255, 0.4);
                    box-shadow: 0 15px 45px rgba(30, 20, 80, 0.25);
                    backdrop-filter: blur(15px);
                }

                .logo {
                    font-size: 45px;
                    margin-bottom: 10px;
                }

                h1 {
                    color: white;
                    font-size: 30px;
                    margin: 8px 0;
                }

                .subtitle {
                    color: #f4edff;
                    margin-bottom: 30px;
                }

                input {
                    width: 100%;
                    padding: 15px;
                    margin: 10px 0;
                    border: 1px solid rgba(255,255,255,0.5);
                    border-radius: 12px;
                    background: rgba(255,255,255,0.85);
                    font-size: 15px;
                    outline: none;
                }

                button {
                    width: 100%;
                    padding: 15px;
                    margin-top: 18px;
                    border: none;
                    border-radius: 12px;
                    background: linear-gradient(90deg, #5145cd, #a855f7);
                    color: white;
                    font-size: 17px;
                    font-weight: bold;
                    cursor: pointer;
                }

                button:hover {
                    opacity: 0.9;
                }

                .register {
                    margin-top: 25px;
                    color: white;
                }

                a {
                    color: white;
                    font-weight: bold;
                }
            </style>
        </head>
        <body>
            <div class="login-card">
                <div class="logo">🚀</div>
                <h1>ReleaseRadar</h1>
                <p class="subtitle">Welcome back! Login to continue.</p>

                <form method="POST">
                    <input type="text" name="username"
                           placeholder="Enter Username" required>

                    <input type="password" name="password"
                           placeholder="Enter Password" required>

                    <button type="submit">Login →</button>
                </form>

                <p class="register">
                    Don't have an account?
                    <a href="/register">Create Account</a>
                </p>
            </div>
        </body>
        </html>
        """)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            return "Please enter username and password"

        hashed_password = generate_password_hash(password)

        conn = connect_db()
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, hashed_password)
            )
            conn.commit()
        except sqlite3.IntegrityError:
            conn.close()
            return "Username already exists. Try another username."

        conn.close()
        return redirect("/login")

    
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>ReleaseRadar - Register</title>
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            * { box-sizing: border-box; }

            body {
                margin: 0;
                min-height: 100vh;
                display: flex;
                justify-content: center;
                align-items: center;
                font-family: Arial, sans-serif;
                background: linear-gradient(135deg, #667eea, #764ba2, #f093fb);
                padding: 20px;
            }

            .register-card {
                width: 100%;
                max-width: 420px;
                padding: 40px 32px;
                text-align: center;
                border-radius: 25px;
                background: rgba(255,255,255,0.20);
                border: 1px solid rgba(255,255,255,0.4);
                box-shadow: 0 15px 45px rgba(30,20,80,0.25);
                backdrop-filter: blur(15px);
            }

            .logo { font-size: 45px; }

            h1 {
                color: white;
                font-size: 30px;
                margin: 10px 0;
            }

            .subtitle {
                color: #f4edff;
                margin-bottom: 25px;
            }

            input {
                width: 100%;
                padding: 15px;
                margin: 10px 0;
                border: 1px solid rgba(255,255,255,0.5);
                border-radius: 12px;
                background: rgba(255,255,255,0.85);
                font-size: 15px;
                outline: none;
            }

            button {
                width: 100%;
                padding: 15px;
                margin-top: 18px;
                border: none;
                border-radius: 12px;
                background: linear-gradient(90deg,#5145cd,#a855f7);
                color: white;
                font-size: 17px;
                font-weight: bold;
                cursor: pointer;
            }

            .login-link {
                margin-top: 25px;
                color: white;
            }

            a {
                color: white;
                font-weight: bold;
            }
        </style>
    </head>
    <body>
        <div class="register-card">
            <div class="logo">🚀</div>
            <h1>Join ReleaseRadar</h1>
            <p class="subtitle">Create your account and get started!</p>

            <form method="POST">
                <input type="text" name="username"
                       placeholder="Choose Username" required>

                <input type="password" name="password"
                       placeholder="Create Password" required>

                <button type="submit">Create Account →</button>
            </form>

            <p class="login-link">
                Already have an account?
                <a href="/login">Login</a>
            </p>
        </div>
    </body>
    </html>
    """)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")
@app.route("/")

def home():
    if "username" not in session:
        return redirect("/login")

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id FROM users WHERE username = ?",
        (session["username"],)
    )
    current_user = cursor.fetchone()

    if current_user:
        cursor.execute(
            "UPDATE software SET user_id = ? WHERE user_id IS NULL",
            (current_user[0],)
        )
        conn.commit()

    conn.close()


    query = request.args.get("search", "").strip()

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM software
        WHERE user_id = ?
        AND LOWER(name) LIKE LOWER(?)
        ORDER BY release_date DESC
    """, (current_user[0], '%' + query + '%'))

    results = cursor.fetchall()

    cursor.execute(
        "SELECT COUNT(*) FROM software WHERE user_id = ?",
        (current_user[0],)
    )
    total_software = cursor.fetchone()[0]

    cursor.execute(
        "SELECT MAX(release_date) FROM software WHERE user_id = ?",
        (current_user[0],)
    )
    latest_release = cursor.fetchone()[0] or "No releases"

    conn.close()



    return render_template_string(
        HTML,
        software=results,
        query=query,
        total_software=total_software,
        latest_release=latest_release
    )


@app.route("/edit/<int:software_id>", methods=["GET", "POST"])
def edit_software(software_id):
    if "username" not in session:
        return redirect("/login")

    conn = connect_db()
    cursor = conn.cursor()

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        version = request.form.get("version", "").strip()
        release_date = request.form.get("release_date", "")
        notes = request.form.get("notes", "").strip()

        if not name or not version or not release_date:
            conn.close()
            return "Please fill all required fields."

        cursor.execute("""
            UPDATE software
            SET name=?, version=?, release_date=?, notes=?
            WHERE id=?
            AND user_id = (
                SELECT id FROM users WHERE username = ?
            )
        """, (
            name, version, release_date, notes,
            software_id, session["username"]
        ))

        conn.commit()
        conn.close()
        return redirect("/")

    cursor.execute("""
        SELECT * FROM software
        WHERE id = ?
        AND user_id = (
            SELECT id FROM users WHERE username = ?
        )
    """, (software_id, session["username"]))

    item = cursor.fetchone()
    conn.close()

    if item is None:
        return "Software not found", 404

    return render_template_string("""
        <h2>Edit Software</h2>
        <form method="POST">
            <input name="name" value="{{ item[1] }}" required>
            <input name="version" value="{{ item[2] }}" required>
            <input type="date" name="release_date"
                   value="{{ item[3] }}" required>
            <input name="notes" value="{{ item[4] }}">
            <button type="submit">Save Changes</button>
        </form>
        <a href="/">Back to Dashboard</a>
    """, item=item)




@app.route("/delete/<int:software_id>", methods=["POST"])
def delete_software(software_id):
    if "username" not in session:
        return redirect("/login")

    conn = connect_db()
    cursor = conn.cursor()

    
    cursor.execute("""
        DELETE FROM software
        WHERE id = ?
        AND user_id = (
            SELECT id FROM users WHERE username = ?
        )
    """, (software_id, session["username"]))


    conn.commit()
    conn.close()

    return redirect("/")


@app.route("/add", methods=["POST"])
def add_software():
    if "username" not in session:
        return redirect("/login")

    name = request.form.get("name", "").strip()
    version = request.form.get("version", "").strip()
    release_date = request.form.get("release_date", "")
    notes = request.form.get("notes", "").strip()
    category = request.form.get("category", "Other")

    if not name or not version or not release_date:
        return "Please fill all required fields."

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id FROM users WHERE username = ?",
        (session["username"],)
    )
    current_user = cursor.fetchone()

    if not current_user:
        conn.close()
        return redirect("/login")

    cursor.execute("""
        INSERT INTO software
        (name, version, release_date, notes, category, user_id)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        name, version, release_date, notes,
        category, current_user[0]
    ))

    conn.commit()
    conn.close()

    return redirect("/")


def compare_versions(current, latest):
    current_parts = re.findall(r"\d+", current.split("-")[0])
    latest_parts = re.findall(r"\d+", latest.split("-")[0])

    if not current_parts or not latest_parts:
        return None

    current_numbers = tuple(map(int, current_parts))
    latest_numbers = tuple(map(int, latest_parts))

    length = max(len(current_numbers), len(latest_numbers))

    current_numbers += (0,) * (length - len(current_numbers))
    latest_numbers += (0,) * (length - len(latest_numbers))

    if latest_numbers > current_numbers:
        return 1
    elif latest_numbers < current_numbers:
        return -1
    return 0
@app.route("/check_updates")
def check_updates():
    if "username" not in session:
        return redirect("/login")

    conn = connect_db()
    cursor = conn.cursor()

    
    cursor.execute("""
        SELECT name, version FROM software
        WHERE user_id = (
            SELECT id FROM users WHERE username = ?
        )
    """, (session["username"],))

    software_list = cursor.fetchall()

    conn.close()

    updates = []

    
    
    for name, current_version in software_list:
        repo = next(
            (r for software_name, r in GITHUB_REPOS.items()
             if software_name.lower() == name.strip().lower()),
            None
        )


        if repo:
            latest = get_latest_release(repo)
            latest_version = latest["version"]
            if latest_version == "Unavailable":
                status = "Unable to check"

            elif any(word in latest_version.lower()
                     for word in ["alpha", "beta", "rc", "pre"]):
                status = "Prerelease available"

            else:
                comparison = compare_versions(
                    current_version, latest_version
                )

                if comparison == 1:
                    status = "Update available"
                elif comparison == 0:
                    status = "Up to date"
                elif comparison == -1:
                    status = "Installed version is newer"
                else:
                    status = "Unable to compare versions"
             
            updates.append({
                "name": name,
                "current": current_version,
                "latest": latest_version,
                "status": status,
                "url": latest["url"]
            })

        else:
            updates.append({
                "name": name,
                "current": current_version,
                "latest": "Not connected",
                "status": "API not configured",
                "url": ""
            })


    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>ReleaseRadar - Update Checker</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">

        <style>
            * {
                box-sizing: border-box;
            }

            body {
                margin: 0;
                padding: 35px;
                font-family: Arial, sans-serif;
                color: #302b50;
                background: linear-gradient(
                    135deg, #e8e5ff, #d9edff, #ffe3f2
                );
                min-height: 100vh;
            }

            .container {
                max-width: 1100px;
                margin: auto;
                padding: 30px;
                border-radius: 25px;
                background: rgba(255,255,255,0.45);
                backdrop-filter: blur(15px);
            }

            h1 {
                text-align: center;
                color: #7045b8;
                font-size: 36px;
                margin-bottom: 30px;
            }

            .update-card {
                background: rgba(255,255,255,0.85);
                padding: 25px;
                margin: 20px 0;
                border-radius: 22px;
                box-shadow: 0 8px 25px rgba(80,60,130,0.10);
            }

            .update-card h2 {
                color: #493477;
            }

            .version {
                font-size: 17px;
                margin: 15px 0;
            }

            .status {
                color: #7045c5;
                font-weight: bold;
                font-size: 20px;
            }

            a {
                color: #6245c5;
                font-weight: bold;
            }

            .back-button {
                display: inline-block;
                margin-top: 20px;
                padding: 14px 22px;
                color: white;
                text-decoration: none;
                border-radius: 12px;
                background: linear-gradient(90deg,#6655ed,#c34fc0);
            }

            @media(max-width:600px) {
                body {
                    padding: 12px;
                }

                .container {
                    padding: 18px;
                }

                h1 {
                    font-size: 27px;
                }
            }
        </style>
    </head>

    <body>
        <div class="container">
            <h1>🚀 ReleaseRadar - Update Checker</h1>

            {% for item in updates %}
            <div class="update-card">
                <h2>{{ item.name }}</h2>

                <p class="version">
                    Current Version: <b>{{ item.current }}</b>
                </p>

                <p class="version">
                    Latest Version: <b>{{ item.latest }}</b>
                </p>

                <p class="status">{{ item.status }}</p>

                {% if item.url %}
                <a href="{{ item.url }}" target="_blank">
                    View GitHub Release ↗
                </a>
                {% endif %}
            </div>
            {% endfor %}

            <a class="back-button" href="/">
                ← Back to Dashboard
            </a>
        </div>
    </body>
    </html>
    """, updates=updates)

    
if __name__ == "__main__":
    create_database()
    app.run(debug=True)
