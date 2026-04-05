import sqlite3
import shutil
import datetime
import os
import sys

BASE_DIR = os.path.dirname(__file__)
DB_PATH = os.path.join(BASE_DIR, 'voting_system.db')

if not os.path.exists(DB_PATH):
    print(f"Database not found at {DB_PATH}")
    sys.exit(1)

# Backup
timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
backup_path = os.path.join(BASE_DIR, f'voting_system_backup_{timestamp}.db')
shutil.copy2(DB_PATH, backup_path)
print(f"Backup created: {backup_path}")

# Reset votes and voter flags
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute('UPDATE national_votes SET votes = 0')
cursor.execute('UPDATE regional_votes SET votes = 0')
cursor.execute('UPDATE voters SET voted_national = 0, voted_regional = 0')
conn.commit()

# Summaries
cursor.execute('SELECT SUM(votes) FROM national_votes')
total_nat = cursor.fetchone()[0] or 0
cursor.execute('SELECT SUM(votes) FROM regional_votes')
total_reg = cursor.fetchone()[0] or 0
cursor.execute('SELECT COUNT(*) FROM voters WHERE voted_national=1 OR voted_regional=1')
voted_count = cursor.fetchone()[0]

print(f"Total national votes after reset: {total_nat}")
print(f"Total regional votes after reset: {total_reg}")
print(f"Voters marked as having voted after reset: {voted_count}")

conn.close()
print('Reset complete.')
