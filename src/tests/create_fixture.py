"""Create a small test session store for unit tests."""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "fixtures", "test_session_store.db")


def create_fixture():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("""CREATE TABLE sessions (
        id TEXT PRIMARY KEY, cwd TEXT, repository TEXT, host_type TEXT,
        branch TEXT, summary TEXT,
        created_at TEXT DEFAULT (datetime('now')),
        updated_at TEXT DEFAULT (datetime('now'))
    )""")

    c.execute("""CREATE TABLE turns (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL REFERENCES sessions(id),
        turn_index INTEGER NOT NULL,
        user_message TEXT, assistant_response TEXT,
        timestamp TEXT DEFAULT (datetime('now')),
        UNIQUE(session_id, turn_index)
    )""")

    c.execute("""CREATE TABLE session_files (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL REFERENCES sessions(id),
        file_path TEXT NOT NULL, tool_name TEXT, turn_index INTEGER,
        first_seen_at TEXT DEFAULT (datetime('now')),
        UNIQUE(session_id, file_path)
    )""")

    c.execute("""CREATE TABLE session_refs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL REFERENCES sessions(id),
        ref_type TEXT NOT NULL, ref_value TEXT NOT NULL, turn_index INTEGER,
        created_at TEXT DEFAULT (datetime('now')),
        UNIQUE(session_id, ref_type, ref_value)
    )""")

    # Session 1: brainstorming + software-engineer (feature dev)
    c.execute("INSERT INTO sessions VALUES ('s1', '/home/user/project-a', NULL, NULL, 'feature/auth', 'Build auth module', '2026-05-01T08:00:00Z', '2026-05-01T08:45:00Z')")
    c.execute("INSERT INTO turns VALUES (NULL, 's1', 0, 'I want to build a JWT auth module with login, logout, refresh', '<skill-context name=\"brainstorming\">...</skill-context>', '2026-05-01T08:00:00Z')")
    c.execute("INSERT INTO turns VALUES (NULL, 's1', 1, 'yes go ahead with approach 2', '\"agent_type\": \"software-engineer\"', '2026-05-01T08:10:00Z')")
    c.execute("INSERT INTO turns VALUES (NULL, 's1', 2, 'also add rate limiting', 'Done. <invoke name=\"edit\">', '2026-05-01T08:30:00Z')")
    c.execute("INSERT INTO session_files VALUES (NULL, 's1', 'src/auth.py', 'create', 0, NULL)")
    c.execute("INSERT INTO session_files VALUES (NULL, 's1', 'src/middleware.py', 'edit', 1, NULL)")
    c.execute("INSERT INTO session_refs VALUES (NULL, 's1', 'commit', 'abc123', 2, NULL)")

    # Session 2: brainstorming + software-engineer (different feature)
    c.execute("INSERT INTO sessions VALUES ('s2', '/home/user/project-a', NULL, NULL, 'feature/dashboard', 'Build dashboard', '2026-05-03T09:00:00Z', '2026-05-03T09:50:00Z')")
    c.execute("INSERT INTO turns VALUES (NULL, 's2', 0, 'Build a metrics dashboard showing user activity over time', '<skill-context name=\"brainstorming\">...</skill-context>', '2026-05-03T09:00:00Z')")
    c.execute("INSERT INTO turns VALUES (NULL, 's2', 1, 'use chart.js not d3', '\"agent_type\": \"software-engineer\"', '2026-05-03T09:15:00Z')")
    c.execute("INSERT INTO turns VALUES (NULL, 's2', 2, 'commit this', '<invoke name=\"edit\"><invoke name=\"create\">', '2026-05-03T09:40:00Z')")
    c.execute("INSERT INTO session_files VALUES (NULL, 's2', 'src/dashboard.py', 'create', 0, NULL)")
    c.execute("INSERT INTO session_files VALUES (NULL, 's2', 'src/charts.js', 'create', 1, NULL)")
    c.execute("INSERT INTO session_refs VALUES (NULL, 's2', 'commit', 'def456', 2, NULL)")

    # Session 3: brainstorming + software-engineer (third instance)
    c.execute("INSERT INTO sessions VALUES ('s3', '/home/user/project-b', NULL, NULL, 'feature/api', 'Build REST API', '2026-05-05T10:00:00Z', '2026-05-05T10:30:00Z')")
    c.execute("INSERT INTO turns VALUES (NULL, 's3', 0, 'Create a REST API for managing user preferences with CRUD endpoints', '<skill-context name=\"brainstorming\">...</skill-context>', '2026-05-05T10:00:00Z')")
    c.execute("INSERT INTO turns VALUES (NULL, 's3', 1, 'no, use FastAPI not Flask', '\"agent_type\": \"software-engineer\" <invoke name=\"edit\">', '2026-05-05T10:15:00Z')")
    c.execute("INSERT INTO session_files VALUES (NULL, 's3', 'src/api.py', 'create', 0, NULL)")
    c.execute("INSERT INTO session_refs VALUES (NULL, 's3', 'commit', 'ghi789', 1, NULL)")

    # Session 4: no skills, no agents (direct coding)
    c.execute("INSERT INTO sessions VALUES ('s4', '/home/user/project-a', NULL, NULL, 'main', 'Fix typo', '2026-05-06T14:00:00Z', '2026-05-06T14:05:00Z')")
    c.execute("INSERT INTO turns VALUES (NULL, 's4', 0, 'fix the typo in readme line 3', '<invoke name=\"edit\">', '2026-05-06T14:00:00Z')")
    c.execute("INSERT INTO session_files VALUES (NULL, 's4', 'README.md', 'edit', 0, NULL)")

    # Session 5: explore agent only (research)
    c.execute("INSERT INTO sessions VALUES ('s5', '/home/user/project-a', NULL, NULL, 'main', 'Research options', '2026-05-07T11:00:00Z', '2026-05-07T11:20:00Z')")
    c.execute("INSERT INTO turns VALUES (NULL, 's5', 0, 'what database should I use for time series data', '\"agent_type\": \"explore\" lots of research...', '2026-05-07T11:00:00Z')")
    c.execute("INSERT INTO turns VALUES (NULL, 's5', 1, 'compare influxdb vs timescaledb', 'more exploration \"agent_type\": \"explore\"', '2026-05-07T11:10:00Z')")

    conn.commit()
    conn.close()
    print(f"Created fixture at {DB_PATH}")


if __name__ == "__main__":
    create_fixture()
