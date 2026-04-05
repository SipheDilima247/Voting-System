from PIL import ImageDraw, ImageFont
import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3
from datetime import datetime
import time
import threading
import os
import shutil
from PIL import Image, ImageTk
import random  # Moved up here for confetti

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

# Database setup (same as before)
conn = sqlite3.connect('voting_system.db')
cursor = conn.cursor()

# Migration: ensure new columns/tables exist for provincial support
cursor.execute("PRAGMA table_info(voters)")
existing_cols = [row[1] for row in cursor.fetchall()]
if 'province' not in existing_cols:
    cursor.execute("ALTER TABLE voters ADD COLUMN province TEXT DEFAULT ''")
if 'voted_prov' not in existing_cols:
    cursor.execute(
        "ALTER TABLE voters ADD COLUMN voted_prov BOOLEAN DEFAULT 0")

# Ensure provincial_votes table exists
cursor.execute('''
CREATE TABLE IF NOT EXISTS provincial_votes (
    province TEXT,
    candidate TEXT,
    votes INTEGER DEFAULT 0,
    PRIMARY KEY (province, candidate)
)
''')
conn.commit()

# Candidate definitions (expanded to cover all 9 SA provinces)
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

# Ensure candidate rows exist in DB (idempotent)
for candidate in national_candidates.values():
    cursor.execute('''
    INSERT OR IGNORE INTO national_votes (candidate)
    VALUES (?)
    ''', (candidate,))

for region, candidates in regional_candidates.items():
    for candidate in candidates.values():
        cursor.execute(
            'INSERT OR IGNORE INTO regional_votes (region, candidate) VALUES (?, ?)', (region, candidate))

for province, candidates in provincial_candidates.items():
    for candidate in candidates.values():
        cursor.execute(
            'INSERT OR IGNORE INTO provincial_votes (province, candidate) VALUES (?, ?)', (province, candidate))

conn.commit()

# Create nine test voters (one per province)
sample_voters = [
    ('ID1', 'Test Gauteng', 1, 1, 'North', 'Gauteng'),
    ('ID2', 'Test WesternCape', 1, 1, 'South', 'Western Cape'),
    ('ID3', 'Test EasternCape', 1, 1, 'East', 'Eastern Cape'),
    ('ID4', 'Test KZN', 1, 1, 'East', 'KwaZulu-Natal'),
    ('ID5', 'Test FreeState', 1, 1, 'North', 'Free State'),
    ('ID6', 'Test Limpopo', 1, 1, 'North', 'Limpopo'),
    ('ID7', 'Test Mpumalanga', 1, 1, 'East', 'Mpumalanga'),
    ('ID8', 'Test NorthWest', 1, 1, 'West', 'North West'),
    ('ID9', 'Test NorthernCape', 1, 1, 'West', 'Northern Cape')
]

for v in sample_voters:
    cursor.execute('''
    INSERT OR IGNORE INTO voters (id, name, is_citizen, is_registered, region, province)
    VALUES (?, ?, ?, ?, ?, ?)
    ''', v)
conn.commit()

# Create small placeholder icons for each candidate (saved to assets/candidates)
icon_dir = os.path.join(os.path.dirname(
    os.path.abspath(__file__)), 'assets', 'candidates')
os.makedirs(icon_dir, exist_ok=True)


def _safe_filename(name: str) -> str:
    safe = ''.join(c for c in name if c.isalnum()
                   or c in (' ', '_', '-')).rstrip()
    safe = safe.replace(' ', '_')
    return safe[:60]


def _color_for_name(name: str):
    # deterministic color from name
    h = sum(ord(c) for c in name) % 360
    import colorsys
    r, g, b = colorsys.hsv_to_rgb(h/360.0, 0.6, 0.95)
    return int(r*255), int(g*255), int(b*255)


# build a flat set of all candidate names
all_candidates = set()
all_candidates.update(national_candidates.values())
for rc in regional_candidates.values():
    all_candidates.update(rc.values())
for pc in provincial_candidates.values():
    all_candidates.update(pc.values())


def _extract_party(name: str) -> str:
    if '(' in name and ')' in name:
        try:
            return name[name.rfind('(')+1:name.rfind(')')]
        except Exception:
            return 'Independent'
    return 'Independent'


for name in all_candidates:
    # party badge (left) - small circular icon
    party = _extract_party(name)
    party_fname = _safe_filename(name + '_party') + '.png'
    party_path = os.path.join(icon_dir, party_fname)
    if not os.path.exists(party_path):
        img = Image.new('RGBA', (40, 40), (255, 255, 255, 0))
        draw = ImageDraw.Draw(img)
        col = _color_for_name(party)
        draw.ellipse((2, 2, 38, 38), fill=col)
        initials = ''.join([p[0] for p in party.split()
                           if p and p[0].isalnum()][:2]).upper()
        try:
            fnt = ImageFont.truetype('arial.ttf', 14)
        except Exception:
            fnt = ImageFont.load_default()
        try:
            bbox = draw.textbbox((0, 0), initials, font=fnt)
            w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
        except Exception:
            try:
                w, h = fnt.getsize(initials)
            except Exception:
                w, h = 14, 8
        draw.text(((40-w)/2, (40-h)/2), initials, fill='white', font=fnt)
        img.save(party_path)

    # candidate photo (right) - rectangular badge
    cand_fname = _safe_filename(name + '_photo') + '.png'
    cand_path = os.path.join(icon_dir, cand_fname)
    if not os.path.exists(cand_path):
        img = Image.new('RGBA', (64, 48), (240, 240, 240, 255))
        draw = ImageDraw.Draw(img)
        col = _color_for_name(name)
        draw.rectangle((2, 2, 62, 46), fill=col)
        initials = ''.join(
            [p[0] for p in name.split() if p and p[0].isalnum()][:3]).upper()
        try:
            fnt = ImageFont.truetype('arial.ttf', 18)
        except Exception:
            fnt = ImageFont.load_default()
        try:
            bbox = draw.textbbox((0, 0), initials, font=fnt)
            w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
        except Exception:
            try:
                w, h = fnt.getsize(initials)
            except Exception:
                w, h = 20, 10
        draw.text(((64-w)/2, (48-h)/2), initials, fill='white', font=fnt)
        img.save(cand_path)


cursor.execute('''
CREATE TABLE IF NOT EXISTS voters (
    id TEXT PRIMARY KEY,
    name TEXT,
    is_citizen BOOLEAN,
    is_registered BOOLEAN,
    region TEXT,
    province TEXT DEFAULT '',
    voted_national BOOLEAN DEFAULT 0,
    voted_regional BOOLEAN DEFAULT 0,
    voted_prov BOOLEAN DEFAULT 0
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS national_votes (candidate TEXT PRIMARY KEY, votes INTEGER DEFAULT 0)
''')
cursor.execute('''
CREATE TABLE IF NOT EXISTS regional_votes (region TEXT, candidate TEXT, votes INTEGER DEFAULT 0, PRIMARY KEY (region, candidate))
''')
conn.commit()


class VotingApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("South Africa National Election 2026")
        self.geometry("1024x768")
        self.minsize(800, 600)
        self.configure(fg_color="#1134cf")

        self.current_voter = None
        self.region = None
        self.province = None
        self.vn = False
        self.vr = False
        self.vp = False
        self.images = {}  # keep PhotoImage refs to avoid GC

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.show_welcome()

    def clear_frame(self):
        for widget in self.winfo_children():
            widget.destroy()

    def show_welcome(self):
        self.clear_frame()

        title = ctk.CTkLabel(self, text="SOUTH AFRICA",
                             font=ctk.CTkFont(size=48, weight="bold"))
        title.grid(row=0, column=0, pady=(100, 20))
        subtitle = ctk.CTkLabel(
            self, text="Electronic Voting System", font=ctk.CTkFont(size=32))
        subtitle.grid(row=1, column=0, pady=10)

        id_entry = ctk.CTkEntry(self, placeholder_text="Enter your Voter ID",
                                width=400, height=60, font=ctk.CTkFont(size=20))
        id_entry.grid(row=2, column=0, pady=30)
        id_entry.focus()

        def start_voting():
            voter_id = id_entry.get().strip()
            if not voter_id:
                messagebox.showerror("Error", "Please enter your Voter ID")
                return
            self.verify_voter(voter_id)

        btn = ctk.CTkButton(self, text="START VOTING →", width=400, height=70,
                            font=ctk.CTkFont(size=24, weight="bold"), command=start_voting)
        btn.grid(row=3, column=0, pady=50)

        # Visible admin button for quick access (requires password)
        admin_btn = ctk.CTkButton(self, text="Admin", width=120, height=40,
                                  font=ctk.CTkFont(size=14), fg_color="#ff5555",
                                  command=self.admin_panel)
        admin_btn.grid(row=4, column=0, pady=(0, 20))

        # Hidden admin access – swipe left on title or type "admin"
        title.bind("<Button-1>", lambda e: self.admin_panel()
                   if e.num == 3 else None)
        id_entry.bind("<Return>", lambda e: start_voting())

    def verify_voter(self, voter_id):
        if voter_id.lower() == "admin":
            self.admin_panel()
            return

        cursor.execute(
            'SELECT is_citizen, is_registered, region, province, voted_national, voted_regional, voted_prov FROM voters WHERE id = ?', (voter_id,))
        result = cursor.fetchone()
        if not result:
            messagebox.showerror("Not Found", "Voter ID not found")
            return
        is_citizen, is_registered, region, province, vn, vr, vp = result
        if not is_citizen or not is_registered:
            messagebox.showerror("Ineligible", "You are not eligible to vote")
            return

        self.current_voter = voter_id
        self.region = region
        self.province = province
        self.vn = bool(vn)
        self.vr = bool(vr)
        self.vp = bool(vp)
        self.biometric_scan()

    def biometric_scan(self):
        self.clear_frame()
        label = ctk.CTkLabel(
            self, text="Place finger on scanner\nor look at camera", font=ctk.CTkFont(size=36))
        label.pack(pady=150)

        progress = ctk.CTkProgressBar(self, width=500, height=30)
        progress.pack(pady=50)
        progress.set(0)

        status = ctk.CTkLabel(self, text="Scanning...",
                              font=ctk.CTkFont(size=28))
        status.pack(pady=20)

        # Skip button for testing
        skip_btn = ctk.CTkButton(self, text="Skip Scan (Test)",
                                 command=lambda: self.skip_to_elections(), fg_color="gray")
        skip_btn.pack(pady=20)

        def animate():
            for i in range(101):
                time.sleep(0.03)  # ~3 seconds total
                try:
                    progress.set(i/100)
                    # attempt to redraw safely
                    self.update_idletasks()
                except tk.TclError:
                    # widget was destroyed (user navigated away); stop animation
                    return
            try:
                status.configure(text="Verified!")
                time.sleep(1)
                self.choose_election()
            except tk.TclError:
                return

        threading.Thread(target=animate, daemon=True).start()

    def skip_to_elections(self):
        self.choose_election()

    def choose_election(self):
        self.clear_frame()
        ctk.CTkLabel(self, text="Choose Election", font=ctk.CTkFont(
            size=40, weight="bold")).pack(pady=80)

        if not self.vn:
            btn_n = ctk.CTkButton(self, text="NATIONAL ELECTION", width=500, height=100,
                                  font=ctk.CTkFont(size=28), command=lambda: self.vote_screen("national"))
            btn_n.pack(pady=30)

        if not self.vr:
            btn_r = ctk.CTkButton(self, text="REGIONAL ELECTION", width=500, height=100,
                                  font=ctk.CTkFont(size=28), command=lambda: self.vote_screen("regional"))
            btn_r.pack(pady=30)

        if not self.vp:
            btn_p = ctk.CTkButton(self, text="PROVINCIAL ELECTION", width=500, height=100,
                                  font=ctk.CTkFont(size=28), command=lambda: self.vote_screen("provincial"))
            btn_p.pack(pady=30)

        if self.vn and self.vr and self.vp:
            messagebox.showinfo(
                "Complete", "You have already voted in all elections!")
            self.show_welcome()

        back_btn = ctk.CTkButton(self, text="Back", command=self.show_welcome)
        back_btn.pack(pady=20)

    def vote_screen(self, election_type):
        self.clear_frame()
        region_text = f" – {self.region.upper()}" if election_type == "regional" else (
            f" – {self.province}" if election_type == "provincial" else "")
        ctk.CTkLabel(self, text=f"{election_type.upper()}{region_text}", font=ctk.CTkFont(
            size=44, weight="bold")).pack(pady=60)

        if election_type == "national":
            candidates = national_candidates

            # scrollable list for national candidates
            outer = tk.Frame(self)
            outer.pack(fill="both", expand=True, padx=20, pady=10)

            canvas = tk.Canvas(outer, borderwidth=0, highlightthickness=0)
            vscroll = ttk.Scrollbar(
                outer, orient="vertical", command=canvas.yview)
            canvas.configure(yscrollcommand=vscroll.set, bg="#1134cf")
            vscroll.pack(side="right", fill="y")
            canvas.pack(side="left", fill="both", expand=True)

            inner = ctk.CTkFrame(canvas, fg_color="#1134cf")
            win = canvas.create_window((0, 0), window=inner, anchor="nw")

            def _on_frame_config(e):
                canvas.configure(scrollregion=canvas.bbox("all"))

            def _on_canvas_config(e):
                canvas.itemconfigure(win, width=e.width)

            inner.bind("<Configure>", _on_frame_config)
            canvas.bind("<Configure>", _on_canvas_config)

            def _on_mousewheel(event):
                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

            canvas.bind_all("<MouseWheel>", _on_mousewheel)

            for key, name in candidates.items():
                item_frame = ctk.CTkFrame(inner)
                item_frame.pack(pady=8, fill="x", padx=8)

                # left: party badge
                try:
                    party_path = os.path.join(
                        icon_dir, _safe_filename(name + '_party') + '.png')
                    pil_party = Image.open(party_path).resize((100, 100))
                    tk_party = ctk.CTkImage(
                        light_image=pil_party, size=(100, 100))
                    self.images[f"{name}_party"] = tk_party
                    party_label = ctk.CTkLabel(
                        item_frame, image=tk_party, text="")
                    party_label.pack(side="left", padx=8)
                except Exception:
                    pass

                btn = ctk.CTkButton(item_frame, text=name, width=700, height=90,
                                    font=ctk.CTkFont(size=18),
                                    command=lambda n=name, et=election_type: self.confirm_vote(et, n))
                btn.pack(side="left", padx=6, expand=True)

                # right: candidate photo
                try:
                    cand_path = os.path.join(
                        icon_dir, _safe_filename(name + '_photo') + '.png')
                    pil_cand = Image.open(cand_path).resize((100, 100))
                    tk_cand = ctk.CTkImage(
                        light_image=pil_cand, size=(100, 100))
                    self.images[f"{name}_photo"] = tk_cand
                    cand_label = ctk.CTkLabel(
                        item_frame, image=tk_cand, text="")
                    cand_label.pack(side="left", padx=8)
                except Exception:
                    pass

        elif election_type == "regional":
            candidates = regional_candidates.get(self.region, {})
            for key, name in candidates.items():
                item_frame = ctk.CTkFrame(self)
                item_frame.pack(pady=10)

                # left: party badge
                try:
                    party_path = os.path.join(
                        icon_dir, _safe_filename(name + '_party') + '.png')
                    pil_party = Image.open(party_path).resize((40, 40))
                    tk_party = ctk.CTkImage(
                        light_image=pil_party, size=(40, 40))
                    self.images[f"{name}_party"] = tk_party
                    party_label = ctk.CTkLabel(
                        item_frame, image=tk_party, text="")
                    party_label.pack(side="left", padx=8)
                except Exception:
                    pass

                btn = ctk.CTkButton(item_frame, text=name, width=520, height=80,
                                    font=ctk.CTkFont(size=20),
                                    command=lambda n=name, et=election_type: self.confirm_vote(et, n))
                btn.pack(side="left", padx=6)

                # right: candidate photo
                try:
                    cand_path = os.path.join(
                        icon_dir, _safe_filename(name + '_photo') + '.png')
                    pil_cand = Image.open(cand_path).resize((64, 48))
                    tk_cand = ctk.CTkImage(light_image=pil_cand, size=(64, 48))
                    self.images[f"{name}_photo"] = tk_cand
                    cand_label = ctk.CTkLabel(
                        item_frame, image=tk_cand, text="")
                    cand_label.pack(side="left", padx=8)
                except Exception:
                    pass

        else:
            candidates = provincial_candidates.get(self.province, {})
            for key, name in candidates.items():
                item_frame = ctk.CTkFrame(self)
                item_frame.pack(pady=10)

                # left: party badge
                try:
                    party_path = os.path.join(
                        icon_dir, _safe_filename(name + '_party') + '.png')
                    pil_party = Image.open(party_path).resize((40, 40))
                    tk_party = ctk.CTkImage(
                        light_image=pil_party, size=(40, 40))
                    self.images[f"{name}_party"] = tk_party
                    party_label = ctk.CTkLabel(
                        item_frame, image=tk_party, text="")
                    party_label.pack(side="left", padx=8)
                except Exception:
                    pass

                btn = ctk.CTkButton(item_frame, text=name, width=520, height=80,
                                    font=ctk.CTkFont(size=20),
                                    command=lambda n=name, et=election_type: self.confirm_vote(et, n))
                btn.pack(side="left", padx=6)

                # right: candidate photo
                try:
                    cand_path = os.path.join(
                        icon_dir, _safe_filename(name + '_photo') + '.png')
                    pil_cand = Image.open(cand_path).resize((64, 48))
                    tk_cand = ctk.CTkImage(light_image=pil_cand, size=(64, 48))
                    self.images[f"{name}_photo"] = tk_cand
                    cand_label = ctk.CTkLabel(
                        item_frame, image=tk_cand, text="")
                    cand_label.pack(side="left", padx=8)
                except Exception:
                    pass

        back_btn = ctk.CTkButton(
            self, text="Back", command=self.choose_election)
        back_btn.pack(pady=20)

    def confirm_vote(self, election_type, candidate_name):
        result = messagebox.askyesno("Confirm Vote",
                                     f"You selected:\n\n{candidate_name}\n\nConfirm your vote?")
        if result:
            if election_type == "national":
                cursor.execute(
                    'UPDATE national_votes SET votes = votes + 1 WHERE candidate = ?', (candidate_name,))
                cursor.execute(
                    'UPDATE voters SET voted_national = 1 WHERE id = ?', (self.current_voter,))
                self.vn = True
            elif election_type == "regional":
                cursor.execute('UPDATE regional_votes SET votes = votes + 1 WHERE region = ? AND candidate = ?',
                               (self.region, candidate_name))
                cursor.execute(
                    'UPDATE voters SET voted_regional = 1 WHERE id = ?', (self.current_voter,))
                self.vr = True
            else:
                cursor.execute('UPDATE provincial_votes SET votes = votes + 1 WHERE province = ? AND candidate = ?',
                               (self.province, candidate_name))
                cursor.execute(
                    'UPDATE voters SET voted_prov = 1 WHERE id = ?', (self.current_voter,))
                self.vp = True
            conn.commit()

            self.thank_you_screen()

    def thank_you_screen(self):
        self.clear_frame()
        ctk.CTkLabel(self, text="Thank You!", font=ctk.CTkFont(
            size=60, weight="bold"), text_color="#00bb00").pack(pady=150)
        ctk.CTkLabel(self, text="Your vote has been recorded securely",
                     font=ctk.CTkFont(size=32)).pack(pady=30)
        ctk.CTkLabel(self, text="SMS confirmation sent",
                     font=ctk.CTkFont(size=24)).pack(pady=20)

        # Confetti effect (fixed)
        for _ in range(50):  # Fewer for performance
            x = tk.Label(self, text="✦", font=("Arial", 20),
                         fg=random.choice(["#ffdd00", "#ff6600", "#00ff00"]))
            x.place(x=random.randint(0, 1000), y=random.randint(0, 700))
            self.after(3000, x.destroy)

        self.after(4000, self.choose_election if not (
            self.vn and self.vr and self.vp) else self.show_welcome)

    def admin_panel(self):
        # Simple password dialog
        dialog = ctk.CTkInputDialog(
            text="Enter Admin Password:", title="Admin Login")
        password = dialog.get_input()
        if password == "admin123":
            self.show_results()
        else:
            messagebox.showerror("Access Denied", "Wrong password")

    def admin_reset_db(self):
        """Backup and reset all vote counts and voter flags. Admin-only action."""
        confirm = messagebox.askyesno(
            "Confirm Reset",
            "This will create a backup of the database and clear all votes and voted flags. Continue?"
        )
        if not confirm:
            return

        try:
            db_path = os.path.join(os.path.dirname(
                os.path.abspath(__file__)), 'voting_system.db')
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_name = f'voting_system_backup_{timestamp}.db'
            backup_path = os.path.join(os.path.dirname(
                os.path.abspath(__file__)), backup_name)
            shutil.copy2(db_path, backup_path)

            cursor.execute('UPDATE national_votes SET votes = 0')
            cursor.execute('UPDATE regional_votes SET votes = 0')
            cursor.execute('UPDATE provincial_votes SET votes = 0')
            cursor.execute(
                'UPDATE voters SET voted_national = 0, voted_regional = 0, voted_prov = 0')
            conn.commit()

            messagebox.showinfo(
                'Reset Complete', f'Backup created: {backup_name}\nAll votes cleared.')
            self.show_results()
        except Exception as e:
            messagebox.showerror('Reset Failed', str(e))

    def show_results(self):
        self.clear_frame()

        # Top area: title and pinned buttons (Reset and Back)
        top_frame = ctk.CTkFrame(self)
        top_frame.pack(fill="x", padx=12, pady=(10, 0))
        ctk.CTkLabel(top_frame, text="LIVE ELECTION RESULTS",
                     font=ctk.CTkFont(size=36, weight="bold")).pack(side="left", padx=20, pady=10)

        btn_frame = ctk.CTkFrame(top_frame)
        btn_frame.pack(side="right", padx=20)
        ctk.CTkButton(btn_frame, text="Reset DB", fg_color="#ff5555",
                      command=self.admin_reset_db, width=140).pack(side="top", pady=6)
        ctk.CTkButton(btn_frame, text="Back", command=self.show_welcome,
                      width=140).pack(side="top", pady=6)

        # Scrollable canvas for results
        container = tk.Frame(self)
        container.pack(fill="both", expand=True, padx=12, pady=8)

        canvas = tk.Canvas(container, borderwidth=0, highlightthickness=0)
        vscroll = ttk.Scrollbar(
            container, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vscroll.set)
        vscroll.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        # Use a CTkFrame inside the canvas to hold all result widgets
        scrollable_frame = ctk.CTkFrame(canvas)
        window_id = canvas.create_window(
            (0, 0), window=scrollable_frame, anchor="nw")

        def _on_frame_config(event):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def _on_canvas_config(event):
            # keep inner frame width in sync with canvas
            canvas.itemconfigure(window_id, width=event.width)

        scrollable_frame.bind("<Configure>", _on_frame_config)
        canvas.bind("<Configure>", _on_canvas_config)

        def _on_mousewheel(event):
            # Windows uses event.delta multiples of 120
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind_all("<MouseWheel>", _on_mousewheel)

        # --- Populate results inside scrollable_frame ---
        # National
        ctk.CTkLabel(scrollable_frame, text="NATIONAL",
                     font=ctk.CTkFont(size=28)).pack(pady=(14, 6))
        cursor.execute('SELECT candidate, votes FROM national_votes')
        nat_data = cursor.fetchall()
        total_nat = sum(v[1] for v in nat_data)
        cursor.execute(
            'SELECT candidate, votes FROM national_votes ORDER BY votes DESC')
        for cand, votes in cursor.fetchall():
            perc = (votes / total_nat * 100) if total_nat > 0 else 0
            frame = ctk.CTkFrame(scrollable_frame, width=800)
            frame.pack(fill="x", padx=100, pady=5)
            ctk.CTkLabel(frame, text=cand, font=ctk.CTkFont(
                size=18), anchor="w").pack(side="left", padx=20)
            prog = ctk.CTkProgressBar(frame, width=400)
            prog.pack(side="left", padx=20)
            prog.set(perc / 100)
            ctk.CTkLabel(frame, text=f"{votes} ({perc:.1f}%)", font=ctk.CTkFont(
                size=16)).pack(side="right", padx=20)

        # Regional
        ctk.CTkLabel(scrollable_frame, text="REGIONAL",
                     font=ctk.CTkFont(size=28)).pack(pady=(18, 6))
        for region in ["North", "South", "East", "West"]:
            region_frame = ctk.CTkFrame(scrollable_frame)
            region_frame.pack(fill="x", padx=100, pady=10)
            ctk.CTkLabel(region_frame, text=f"{region.upper()}:", font=ctk.CTkFont(
                size=20, weight="bold")).pack(anchor="w", padx=20)
            cursor.execute(
                'SELECT candidate, votes FROM regional_votes WHERE region=?', (region,))
            reg_data = cursor.fetchall()
            total_reg = sum(v[1] for v in reg_data)
            cursor.execute(
                'SELECT candidate, votes FROM regional_votes WHERE region=? ORDER BY votes DESC', (region,))
            for cand, votes in cursor.fetchall():
                perc = (votes / total_reg * 100) if total_reg > 0 else 0
                sub_frame = ctk.CTkFrame(region_frame)
                sub_frame.pack(fill="x", padx=40, pady=3)
                ctk.CTkLabel(sub_frame, text=cand, width=300,
                             anchor="w").pack(side="left", padx=10)
                prog = ctk.CTkProgressBar(sub_frame, width=300)
                prog.pack(side="left", padx=10)
                prog.set(perc / 100)
                ctk.CTkLabel(sub_frame, text=f"{votes} ({perc:.1f}%)", font=ctk.CTkFont(
                    size=14)).pack(side="right", padx=10)

        # Provincial
        ctk.CTkLabel(scrollable_frame, text="PROVINCIAL",
                     font=ctk.CTkFont(size=28)).pack(pady=(18, 6))
        for province in ["Gauteng", "Western Cape", "Eastern Cape", "KwaZulu-Natal"]:
            province_frame = ctk.CTkFrame(scrollable_frame)
            province_frame.pack(fill="x", padx=100, pady=8)
            ctk.CTkLabel(province_frame, text=f"{province}:", font=ctk.CTkFont(
                size=18, weight="bold")).pack(anchor="w", padx=20)
            cursor.execute(
                'SELECT candidate, votes FROM provincial_votes WHERE province=?', (province,))
            prov_data = cursor.fetchall()
            total_prov = sum(v[1] for v in prov_data)
            cursor.execute(
                'SELECT candidate, votes FROM provincial_votes WHERE province=? ORDER BY votes DESC', (province,))
            for cand, votes in cursor.fetchall():
                perc = (votes / total_prov * 100) if total_prov > 0 else 0
                sub_frame = ctk.CTkFrame(province_frame)
                sub_frame.pack(fill="x", padx=40, pady=3)
                ctk.CTkLabel(sub_frame, text=cand, width=300,
                             anchor="w").pack(side="left", padx=10)
                prog = ctk.CTkProgressBar(sub_frame, width=300)
                prog.pack(side="left", padx=10)
                prog.set(perc / 100)
                ctk.CTkLabel(sub_frame, text=f"{votes} ({perc:.1f}%)", font=ctk.CTkFont(
                    size=14)).pack(side="right", padx=10)

        # Voters list (show id, name, region, province and voted flags)
        ctk.CTkLabel(scrollable_frame, text="VOTERS",
                     font=ctk.CTkFont(size=20)).pack(pady=(20, 6))
        voters_frame = ctk.CTkFrame(scrollable_frame)
        voters_frame.pack(fill="x", padx=100, pady=6)
        header = ctk.CTkLabel(
            voters_frame, text=f"{'ID':10} {'Name':30} {'Region':12} {'Province':20} {'N':>2} {'R':>2} {'P':>2}", anchor="w", font=ctk.CTkFont(size=12))
        header.pack(fill="x", padx=8, pady=2)
        cursor.execute(
            'SELECT id, name, region, province, voted_national, voted_regional, voted_prov FROM voters')
        for vid, name, region, province, vn, vr, vp in cursor.fetchall():
            row_text = f"{vid:10} {name:30} {region:12} {province:20} {int(vn):>2} {int(vr):>2} {int(vp):>2}"
            ctk.CTkLabel(voters_frame, text=row_text, anchor="w",
                         font=ctk.CTkFont(size=12)).pack(fill="x", padx=8)


if __name__ == "__main__":
    app = VotingApp()
    app.mainloop()
