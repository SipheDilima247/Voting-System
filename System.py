import sqlite3
import getpass
from datetime import datetime

# Database setup
conn = sqlite3.connect('voting_system.db')
cursor = conn.cursor()

# Create tables if not exist
cursor.execute('''
CREATE TABLE IF NOT EXISTS voters (
    id TEXT PRIMARY KEY,
    name TEXT,
    is_citizen BOOLEAN,
    is_registered BOOLEAN,
    region TEXT,
    province TEXT DEFAULT '',
    voted_national BOOLEAN DEFAULT 0,
    voted_regional BOOLEAN DEFAULT 0
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS national_votes (
    candidate TEXT PRIMARY KEY,
    votes INTEGER DEFAULT 0
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS regional_votes (
    region TEXT,
    candidate TEXT,
    votes INTEGER DEFAULT 0,
    PRIMARY KEY (region, candidate)
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS provincial_votes (
    province TEXT,
    candidate TEXT,
    votes INTEGER DEFAULT 0,
    PRIMARY KEY (province, candidate)
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS provincial_votes (
               province TEXT,
               candidate TEXT,
                votes INTEGER DEFAULT 0,
                PRIMARY KEY (province, candidate)
)
''')

conn.commit()

# Sample data (for testing) - In real system, this would be populated externally
sample_voters = [
    ('ID_GAUTENG', 'Alice Gauteng', 1, 1, 'North', 'Gauteng'),
    ('ID_WC', 'Bob WesternCape', 1, 1, 'South', 'Western Cape'),
    ('ID_EC', 'Carol EasternCape', 1, 1, 'East', 'Eastern Cape'),
    ('ID_KZN', 'David KZN', 1, 1, 'East', 'KwaZulu-Natal'),
    ('ID_FS', 'Eve FreeState', 1, 1, 'North', 'Free State'),
    ('ID_LIM', 'Frank Limpopo', 1, 1, 'North', 'Limpopo'),
    ('ID_MP', 'Grace Mpumalanga', 1, 1, 'East', 'Mpumalanga'),
    ('ID_NW', 'Heidi NorthWest', 1, 1, 'West', 'North West'),
    ('ID_NC', 'Ivan NorthernCape', 1, 1, 'West', 'Northern Cape')
]

for voter in sample_voters:
    cursor.execute('''
    INSERT OR IGNORE INTO voters (id, name, is_citizen, is_registered, region, province)
    VALUES (?, ?, ?, ?, ?, ?)
    ''', voter)

# National candidates
national_candidates = {
    "1": "ABANTU BATHO CONGRESS (ABC)",
    "2": "ABLE LEADERSHIP (ABLE)",
    "3": "ACTION ALLIANCE DEVELOPMENT PARTY (AADP)",
    "4": "ACTIONSA (ACTiONSA)",
    "5": "AFRICA AFRICANS RECLAIM (ARC)",
    "6": "AFRICA RESTORATION ALLIANCE (ARA)",
    "7": "AFRICAN CHRISTIAN DEMOCRATIC PARTY (ACDP)",
    "8": "AFRICAN CONGRESS FOR TRANSFORMATION (ACT)",
    "9": "AFRICAN CONTENT MOVEMENT (ACM)",
    "10": "AFRICAN HEART CONGRESS (AHC)",
    "11": "AFRICAN INDEPENDENT CONGRESS (AIC)",
    "12": "AFRICAN MOVEMENT CONGRESS (AMC)",
    "13": "AFRICAN NATIONAL CONGRESS (ANC)",
    "14": "AFRICAN PEOPLE'S CONVENTION (APC)",
    "15": "AFRICAN PEOPLE'S MOVEMENT (APEMO)",
    "16": "AFRICAN TRANSFORMATION MOVEMENT (ATM)",
    "17": "AL JAMA‐AH (AL JAMA‐AH)",
    "18": "ALL CITIZENS PARTY (ACP)",
    "19": "ALLIANCE OF CITIZENS FOR CHANGE (ACC)",
    "20": "ALLIED MOVEMENT FOR CHANGE (AM4C)",
    "21": "AZANIAN PEOPLE'S ORGANISATION (AZAPO)",
    "22": "BUILD ONE SOUTH AFRICA WITH MMUSI MAIMANE (BOSA)",
    "23": "CITIZANS (CITIZANS)",
    "24": "CONGRESS OF THE PEOPLE (COPE)",
    "25": "CONSERVATIVES IN ACTION (CIA)",
    "26": "DEMOCRATIC ALLIANCE (DA)",
    "27": "DEMOCRATIC Liberal CONGRESS (DLC)",
    "28": "ECONOMIC FREEDOM FIGHTERS (EFF)",
    "29": "ECONOMIC LIBERATORS FORUM SOUTH AFRICA (ELFSA)",
    "30": "FORUM 4 SERVICE DELIVERY (F4SD)",
    "31": "FREE DEMOCRATS (FREE DEMOCRATS)",
    "32": "GOOD PARTY (GOOD)",
    "33": "#HOPE4SA (HOPE4SA)",
    "34": "INKATHA FREEDOM PARTY (IFP)",
    "35": "NATIONAL COLOURED CONGRESS (NCC)",
    "36": "NATIONAL FREEDOM PARTY (NFP)",
    "37": "NORTHERN CAPE COMMUNITIES MOVEMENT (NCCM)",
    "38": "ORGANIC HUMANITY MOVEMENT (OHM)",
    "39": "PAN AFRICANIST CONGRESS OF AZANIA (PAC)",
    "40": "PATRIOTIC ALLIANCE (PA)",
    "41": "PEOPLE'S MOVEMENT FOR CHANGE (PMC)",
    "42": "REFERENDUM PARTY (RP)",
    "43": "RISE MZANSI (RISE)",
    "44": "SIZWE UMMAH NATION (SUN)",
    "45": "SOUTH AFRICAN RAINBOW ALLIANCE (SARA)",
    "46": "SOUTH AFRICAN ROYAL KINGDOMS ORGANIZATION (SARKO)",
    "47": "UMKHONTO WESIZWE (UMKHONTO)",
    "48": "UNITED AFRICANS TRANSFORMATION (UAT)",
    "49": "UNITED DEMOCRATIC MOVEMENT (UDM)",
    "50": "UNITED INDEPENDENT MOVEMENT (UIM)",
    "51": "VRYHEIDSFRONT PLUS (VF PLUS)",
    "52": "XILUVA (XILUVA)",

}

for candidate in national_candidates.values():
    cursor.execute('''
    INSERT OR IGNORE INTO national_votes (candidate)
    VALUES (?)
    ''', (candidate,))

# Regional candidates
regional_candidates = {
    "North": {
        "1": "North Regional Candidate 1 (Party X)",
        "2": "North Regional Candidate 2 (Party Y)"
    },
    "South": {
        "1": "South Regional Candidate 1 (Party X)",
        "2": "South Regional Candidate 2 (Party Z)"
    },
    "East": {
        "1": "East Regional Candidate 1 (Party Y)",
        "2": "East Regional Candidate 2 (Party Z)"
    },
    "West": {
        "1": "West Regional Candidate 1 (Party X)",
        "2": "West Regional Candidate 2 (Party Y)"
    }
}

provincial_candidates = {
    "Gauteng": {"1": "Gauteng Candidate 1 (Party X)", "2": "Gauteng Candidate 2 (Party Y)"},
    "Western Cape": {"1": "WC Candidate 1 (Party X)", "2": "WC Candidate 2 (Party Z)"},
    "Eastern Cape": {"1": "EC Candidate 1 (Party Y)", "2": "EC Candidate 2 (Party Z)"},
    "KwaZulu-Natal": {"1": "KZN Candidate 1 (Party X)", "2": "KZN Candidate 2 (Party Y)"},
    "Free State": {"1": "FS Candidate 1 (Party X)", "2": "FS Candidate 2 (Party Y)"},
    "Limpopo": {"1": "Limpopo Candidate 1 (Party Z)", "2": "Limpopo Candidate 2 (Party Y)"},
    "Mpumalanga": {"1": "Mpumalanga Candidate 1 (Party X)", "2": "Mpumalanga Candidate 2 (Party Z)"},
    "North West": {"1": "NW Candidate 1 (Party X)", "2": "NW Candidate 2 (Party Y)"},
    "Northern Cape": {"1": "NC Candidate 1 (Party Y)", "2": "NC Candidate 2 (Party Z)"}
}

for region, candidates in regional_candidates.items():
    for candidate in candidates.values():
        cursor.execute('''
        INSERT OR IGNORE INTO regional_votes (region, candidate)
        VALUES (?, ?)
        ''', (region, candidate))

for province, candidates in provincial_candidates.items():
    for candidate in candidates.values():
        cursor.execute('''
        INSERT OR IGNORE INTO provincial_votes (province, candidate)
        VALUES (?, ?)
        ''', (province, candidate))

conn.commit()


def simulate_biometric_scan():
    print("Simulating biometric scan (fingerprint/face)...")
    input("Press Enter after 'scanning'...")  # Simulate
    return True  # Always pass in simulation


def verify_voter(voter_id):
    cursor.execute('''
    SELECT is_citizen, is_registered, region, province, voted_national, voted_regional, voted_prov
    FROM voters WHERE id = ?
    ''', (voter_id,))
    result = cursor.fetchone()
    if not result:
        return False, "Voter ID not found."
    is_citizen, is_registered, region, province, voted_national, voted_regional, voted_prov = result
    if not is_citizen:
        return False, "Not a citizen."
    if not is_registered:
        return False, "Not registered to vote."
    return True, (region, province, voted_national, voted_regional, voted_prov)


def display_candidates(election_type, region=None):
    print(f"\n=== {election_type.upper()} CANDIDATES ===")
    if election_type == "national":
        candidates = national_candidates
    elif election_type == "regional":
        candidates = regional_candidates.get(region, {})
    else:
        candidates = provincial_candidates.get(region, {})
    for key, name in candidates.items():
        print(f"{key}. {name}")
    print("==================\n")
    return candidates


def cast_vote(election_type, candidate, region=None):
    if election_type == "national":
        cursor.execute('''
        UPDATE national_votes SET votes = votes + 1 WHERE candidate = ?
        ''', (candidate,))
    else:
        # determine whether regional or provincial by checking table existence via parameters
        # here callers pass election_type to disambiguate
        if election_type == "regional":
            cursor.execute('''
            UPDATE regional_votes SET votes = votes + 1 WHERE region = ? AND candidate = ?
            ''', (region, candidate))
        else:
            cursor.execute('''
            UPDATE provincial_votes SET votes = votes + 1 WHERE province = ? AND candidate = ?
            ''', (region, candidate))
    conn.commit()


def mark_as_voted(voter_id, election_type):
    if election_type == "national":
        cursor.execute(
            'UPDATE voters SET voted_national = 1 WHERE id = ?', (voter_id,))
    else:
        if election_type == "regional":
            cursor.execute(
                'UPDATE voters SET voted_regional = 1 WHERE id = ?', (voter_id,))
        else:
            cursor.execute(
                'UPDATE voters SET voted_prov = 1 WHERE id = ?', (voter_id,))
    conn.commit()


def send_sms_confirmation(voter_id):
    # In real system, use Twilio or similar. Here, simulate.
    print(
        f"SMS sent to {voter_id}: Your vote has been confirmed on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}.")


def voter_menu():
    print("Welcome to the Advanced Voting System!")
    voter_id = input(
        "Enter your Voter ID (or type 'admin' for admin login): ").strip()

    if voter_id.lower() == 'admin':
        admin_login()
        return

    # Simulate biometric/ID scan
    if not simulate_biometric_scan():
        print("Biometric scan failed.")
        return

    verified, info = verify_voter(voter_id)
    if not verified:
        print(f"⚠️ Verification failed: {info}")
        return
    region, province, voted_national, voted_regional, voted_prov = info

    if voted_national and voted_regional and voted_prov:
        print("⚠️ You have already voted in all elections.")
        return

    # Vote in sequence: National, Regional, Provincial
    elections = [("national", voted_national), ("regional",
                                                voted_regional), ("provincial", voted_prov)]

    for election_type, has_voted in elections:
        if has_voted:
            print(f"You have already voted in the {election_type} election.")
            continue

        display_candidates(
            election_type, region if election_type == "regional" else province if election_type == "provincial" else None)

        while True:
            choice = input(
                f"Enter the number of your chosen {election_type} candidate (or 'q' to skip): ").strip()

            if choice == 'q':
                print(f"Skipping {election_type} election.")
                break

            candidates = display_candidates(
                election_type, region if election_type == "regional" else province if election_type == "provincial" else None)  # Get dict
            if choice in candidates:
                selected = candidates[choice]
                confirm = input(
                    f"You selected: {selected}\nConfirm your vote? (yes/no): ").strip().lower()
                if confirm in ['yes', 'y']:
                    cast_vote(election_type, selected,
                              region if election_type == "regional" else None)
                    mark_as_voted(voter_id, election_type)
                    print(f"✅ Your {election_type} vote has been recorded.")
                    break
                else:
                    print("Vote cancelled. Please select again.")
            else:
                print("Invalid choice.")

    # If any vote was cast, confirm
    cursor.execute(
        'SELECT voted_national, voted_regional FROM voters WHERE id = ?', (voter_id,))
    updated = cursor.fetchone()
    if any(updated):
        print("All votes submitted successfully.")
        send_sms_confirmation(voter_id)


def admin_login():
    password = getpass.getpass("Enter admin password: ")
    if password == "admin123":  # Change in production!
        show_results()
    else:
        print("❌ Incorrect password!")


def show_results():
    print("\n" + "="*50)
    print("           ELECTION RESULTS")
    print("="*50)

    # National
    print("\nNATIONAL ELECTION:")
    cursor.execute('SELECT candidate, votes FROM national_votes')
    national_results = cursor.fetchall()
    total_national = sum(v[1] for v in national_results)
    for candidate, votes in sorted(national_results, key=lambda x: x[1], reverse=True):
        percentage = (votes / total_national *
                      100) if total_national > 0 else 0
        print(f"{candidate:30} | {votes:3} votes | {percentage:5.1f}%")

    # Regional
    print("\nREGIONAL ELECTIONS:")
    for region in regional_candidates:
        print(f"\n{region.upper()}:")
        cursor.execute(
            'SELECT candidate, votes FROM regional_votes WHERE region = ?', (region,))
        regional_results = cursor.fetchall()
        total_regional = sum(v[1] for v in regional_results)
        for candidate, votes in sorted(regional_results, key=lambda x: x[1], reverse=True):
            percentage = (votes / total_regional *
                          100) if total_regional > 0 else 0
            print(f"{candidate:30} | {votes:3} votes | {percentage:5.1f}%")

    # Provincial
    print("\nPROVINCIAL ELECTIONS:")
    for province in provincial_candidates:
        print(f"\n{province.upper()}:")
        cursor.execute(
            'SELECT candidate, votes FROM provincial_votes WHERE province = ?', (province,))
        prov_results = cursor.fetchall()
        total_prov = sum(v[1] for v in prov_results)
        for candidate, votes in sorted(prov_results, key=lambda x: x[1], reverse=True):
            percentage = (votes / total_prov * 100) if total_prov > 0 else 0
            print(f"{candidate:30} | {votes:3} votes | {percentage:5.1f}%")

    print("="*50)


def main():
    print("🏛️  Advanced Voting System v2.0")
    print("Uses SQLite for persistence. Sample voters: ID123 (North), ID456 (South), etc.\n")

    while True:
        voter_menu()

        again = input(
            "\nWould another voter like to vote? (yes/no): ").strip().lower()
        if again not in ['yes', 'y']:
            print("Voting session ended. Thank you!")
            # Optional: show final results
            # show_results()
            break

    conn.close()


if __name__ == "__main__":
    main()
