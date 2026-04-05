import sqlite3
conn = sqlite3.connect('voting_system.db')
c = conn.cursor()
cols = [r[1] for r in c.execute("PRAGMA table_info(voters)").fetchall()]
if 'province' not in cols:
    print('Adding province column')
    c.execute("ALTER TABLE voters ADD COLUMN province TEXT DEFAULT ''")
else:
    print('province column exists')
if 'voted_prov' not in cols:
    print('Adding voted_prov column')
    c.execute("ALTER TABLE voters ADD COLUMN voted_prov BOOLEAN DEFAULT 0")
else:
    print('voted_prov column exists')
# create provincial_votes table if not exists
c.execute('''CREATE TABLE IF NOT EXISTS provincial_votes (
    province TEXT,
    candidate TEXT,
    votes INTEGER DEFAULT 0,
    PRIMARY KEY (province, candidate)
)
''')
conn.commit()
print('Migration complete')
conn.close()
