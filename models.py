import sqlite3
from datetime import date

import os
DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "comptoir.db")

def connect():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = connect()
    c = conn.cursor()
    
    # 1. Base Tables (with session tracking)
    c.execute("CREATE TABLE IF NOT EXISTS Clients (id INTEGER PRIMARY KEY AUTOINCREMENT, raison_sociale TEXT, adresse TEXT, ville TEXT, code_postal TEXT, telephone TEXT, email TEXT, ice TEXT, date_creation TEXT, session_id TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS Article (id INTEGER PRIMARY KEY AUTOINCREMENT, reference TEXT, designation TEXT, id_famille INTEGER, prix_achat REAL, prix_vente REAL, tva REAL, stock INTEGER, unite TEXT, seuil_alerte INTEGER, actif TEXT, session_id TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS Fournisseur (id INTEGER PRIMARY KEY AUTOINCREMENT, raison_sociale TEXT, adresse TEXT, ville TEXT, code_postal TEXT, telephone TEXT, email TEXT, ice TEXT, date_creation TEXT, session_id TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS Familles (id INTEGER PRIMARY KEY AUTOINCREMENT, libelle TEXT, description TEXT, session_id TEXT)")
    
    # 2. Document Tables
    c.execute("CREATE TABLE IF NOT EXISTS Factures (id INTEGER PRIMARY KEY AUTOINCREMENT, n_facture TEXT, date_facture TEXT, id_client INTEGER, statut TEXT, total_ht REAL, tva REAL, total_ttc REAL, session_id TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS Lignes_Facture (id INTEGER PRIMARY KEY AUTOINCREMENT, id_facture INTEGER, id_article INTEGER, qte INTEGER, prix REAL, remise REAL, tva REAL)")
    c.execute("CREATE TABLE IF NOT EXISTS Commandes (id INTEGER PRIMARY KEY AUTOINCREMENT, date_cmd TEXT, id_client INTEGER, statut TEXT, total REAL, remarques TEXT, session_id TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS Lignes_Commande (id INTEGER PRIMARY KEY AUTOINCREMENT, id_commande INTEGER, id_article INTEGER, qte INTEGER, prix REAL, remise REAL)")
    c.execute("CREATE TABLE IF NOT EXISTS Reglements (id INTEGER PRIMARY KEY AUTOINCREMENT, id_facture INTEGER, date_reglement TEXT, montant REAL, mode TEXT, reference TEXT, remarques TEXT, session_id TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS Achats (id INTEGER PRIMARY KEY AUTOINCREMENT, date_achat TEXT, id_fournisseur INTEGER, reference TEXT, remarques TEXT, session_id TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS Lignes_Achat (id INTEGER PRIMARY KEY AUTOINCREMENT, id_achat INTEGER, id_article INTEGER, qte INTEGER, prix_achat REAL, remise REAL)")
    
    # 3. Gestion Tables
    c.execute("CREATE TABLE IF NOT EXISTS Charges (id INTEGER PRIMARY KEY AUTOINCREMENT, category TEXT, amount REAL, date TEXT, note TEXT, session_id TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS Caisse (id INTEGER PRIMARY KEY AUTOINCREMENT, day TEXT UNIQUE, expected REAL, counted REAL, note TEXT, session_id TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS BL (id INTEGER PRIMARY KEY AUTOINCREMENT, n_bl TEXT, date_bl TEXT, id_client INTEGER, id_facture INTEGER, session_id TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS Avoirs (id INTEGER PRIMARY KEY AUTOINCREMENT, n_avoir TEXT, date_avoir TEXT, id_client INTEGER, id_facture INTEGER, session_id TEXT)")
    
    conn.commit()
    conn.close()

# --- GETTERS ---
def get_all_clients(): conn = connect(); r = conn.execute("SELECT * FROM Clients ORDER BY id DESC").fetchall(); conn.close(); return r
def get_all_articles(): conn = connect(); r = conn.execute("SELECT * FROM Article ORDER BY id DESC").fetchall(); conn.close(); return r
def get_all_suppliers(): conn = connect(); r = conn.execute("SELECT * FROM Fournisseur ORDER BY id DESC").fetchall(); conn.close(); return r
def get_all_familles(): conn = connect(); r = conn.execute("SELECT * FROM Familles ORDER BY id DESC").fetchall(); conn.close(); return r
def get_all_charges(): conn = connect(); r = conn.execute("SELECT * FROM Charges ORDER BY id DESC").fetchall(); conn.close(); return r
def get_all_sales(): conn = connect(); r = conn.execute("SELECT * FROM Factures ORDER BY id DESC").fetchall(); conn.close(); return r
def get_all_commandes(): conn = connect(); r = conn.execute("SELECT c.*, cl.raison_sociale FROM Commandes c LEFT JOIN Clients cl ON c.id_client = cl.id ORDER BY c.id DESC").fetchall(); conn.close(); return r
def get_all_reglements(): conn = connect(); r = conn.execute("SELECT r.*, f.n_facture FROM Reglements r LEFT JOIN Factures f ON r.id_facture = f.id ORDER BY r.id DESC").fetchall(); conn.close(); return r
def get_all_achats(): conn = connect(); r = conn.execute("SELECT a.*, f.raison_sociale FROM Achats a LEFT JOIN Fournisseur f ON a.id_fournisseur = f.id ORDER BY a.id DESC").fetchall(); conn.close(); return r
def get_all_bl(): conn = connect(); r = conn.execute("SELECT * FROM BL ORDER BY id DESC").fetchall(); conn.close(); return r
def get_all_avoirs(): conn = connect(); r = conn.execute("SELECT * FROM Avoirs ORDER BY id DESC").fetchall(); conn.close(); return r

# --- ADDERS ---
def add_client(data): conn = connect(); conn.execute("INSERT INTO Clients (raison_sociale, adresse, ville, code_postal, telephone, email, ice, date_creation, session_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", (data['raison_sociale'], data['adresse'], data['ville'], data['code_postal'], data['telephone'], data['email'], data['ice'], date.today().isoformat(), data.get('session_id','session1'))); conn.commit(); conn.close()
def add_supplier(data): conn = connect(); conn.execute("INSERT INTO Fournisseur (raison_sociale, adresse, ville, code_postal, telephone, email, ice, date_creation, session_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", (data['raison_sociale'], data['adresse'], data['ville'], data['code_postal'], data['telephone'], data['email'], data['ice'], date.today().isoformat(), data.get('session_id','session1'))); conn.commit(); conn.close()
def add_article(data): conn = connect(); conn.execute("INSERT INTO Article (reference, designation, id_famille, prix_achat, prix_vente, tva, stock, unite, seuil_alerte, actif, session_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", (data['reference'], data['designation'], data['id_famille'], data['prix_achat'], data['prix_vente'], data['tva'], data['stock'], data['unite'], data['seuil_alerte'], data['actif'], data.get('session_id','session1'))); conn.commit(); conn.close()
def add_famille(data): conn = connect(); conn.execute("INSERT INTO Familles (libelle, description, session_id) VALUES (?, ?, ?)", (data['libelle'], data['description'], data.get('session_id','session1'))); conn.commit(); conn.close()
def add_charge(category, amount, note, session_id): conn = connect(); conn.execute("INSERT INTO Charges (category, amount, date, note, session_id) VALUES (?, ?, ?, ?, ?)", (category, amount, date.today().isoformat(), note, session_id)); conn.commit(); conn.close()
def add_reglement(data): conn = connect(); conn.execute("INSERT INTO Reglements (id_facture, date_reglement, montant, mode, reference, remarques, session_id) VALUES (?, ?, ?, ?, ?, ?, ?)", (data['id_facture'], date.today().isoformat(), data['montant'], data['mode'], data['reference'], data.get('remarques',''), data.get('session_id','session1'))); conn.commit(); conn.close()

def add_sale(id_client, lines, session_id):
    conn = connect()
    total_ttc = sum(l['qte'] * l['prix'] for l in lines)
    total_ht = total_ttc / 1.20
    tva = total_ttc - total_ht
    n_facture = f"FAC-{date.today().strftime('%Y%m%d%H%M%S')}"
    conn.execute("INSERT INTO Factures (n_facture, date_facture, id_client, statut, total_ht, tva, total_ttc, session_id) VALUES (?, ?, ?, 'Payée', ?, ?, ?, ?)", (n_facture, date.today().isoformat(), id_client, total_ht, tva, total_ttc, session_id))
    facture_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    for l in lines:
        conn.execute("INSERT INTO Lignes_Facture (id_facture, id_article, qte, prix, remise, tva) VALUES (?, ?, ?, ?, 0, 20)", (facture_id, l['id_article'], l['qte'], l['prix']))
        conn.execute("UPDATE Article SET stock = stock - ? WHERE id = ?", (l['qte'], l['id_article']))
    conn.commit(); conn.close()

def add_commande(data, lines, session_id):
    conn = connect()
    total = sum(l['qte'] * l['prix'] for l in lines)
    conn.execute("INSERT INTO Commandes (date_cmd, id_client, statut, total, remarques, session_id) VALUES (?, ?, ?, ?, ?, ?)", (date.today().isoformat(), data['id_client'], 'En attente', total, data['remarques'], session_id))
    cmd_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    for l in lines:
        conn.execute("INSERT INTO Lignes_Commande (id_commande, id_article, qte, prix, remise) VALUES (?, ?, ?, ?, ?)", (cmd_id, l['id_article'], l['qte'], l['prix'], l['remise']))
    conn.commit(); conn.close()

def add_achat(data, lines, session_id):
    conn = connect()
    conn.execute("INSERT INTO Achats (date_achat, id_fournisseur, reference, remarques, session_id) VALUES (?, ?, ?, ?, ?)", (date.today().isoformat(), data['id_fournisseur'], data['reference'], data['remarques'], session_id))
    achat_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    for l in lines:
        conn.execute("INSERT INTO Lignes_Achat (id_achat, id_article, qte, prix_achat, remise) VALUES (?, ?, ?, ?, ?)", (achat_id, l['id_article'], l['qte'], l['prix_achat'], l['remise']))
    conn.commit(); conn.close()

def create_bl(facture_id, session_id):
    conn = connect()
    fac = conn.execute("SELECT id_client FROM Factures WHERE id = ?", (facture_id,)).fetchone()
    n_bl = f"BL-{date.today().strftime('%Y%m%d%H%M%S')}"
    conn.execute("INSERT INTO BL (n_bl, date_bl, id_client, id_facture, session_id) VALUES (?, ?, ?, ?, ?)", (n_bl, date.today().isoformat(), fac['id_client'], facture_id, session_id))
    conn.commit(); conn.close()

def create_avoir(facture_id, session_id):
    conn = connect()
    fac = conn.execute("SELECT id_client FROM Factures WHERE id = ?", (facture_id,)).fetchone()
    n_avoir = f"AV-{date.today().strftime('%Y%m%d%H%M%S')}"
    conn.execute("INSERT INTO Avoirs (n_avoir, date_avoir, id_client, id_facture, session_id) VALUES (?, ?, ?, ?, ?)", (n_avoir, date.today().isoformat(), fac['id_client'], facture_id, session_id))
    lignes = conn.execute("SELECT * FROM Lignes_Facture WHERE id_facture = ?", (facture_id,)).fetchall()
    for l in lignes:
        conn.execute("UPDATE Article SET stock = stock + ? WHERE id = ?", (l['qte'], l['id_article']))
    conn.commit(); conn.close()

def get_sale_details(facture_id):
    conn = connect()
    facture = conn.execute("SELECT f.*, c.raison_sociale FROM Factures f JOIN Clients c ON f.id_client = c.id WHERE f.id = ?", (facture_id,)).fetchone()
    lignes = conn.execute("SELECT lf.*, a.designation FROM Lignes_Facture lf JOIN Article a ON lf.id_article = a.id WHERE lf.id_facture = ?", (facture_id,)).fetchall()
    conn.close()
    return facture, lignes

def get_full_dashboard_data():
    conn = connect()
    ca_total = conn.execute("SELECT COALESCE(SUM(total_ttc), 0) FROM Factures").fetchone()[0]
    unpaid = conn.execute("SELECT COALESCE(SUM(total_ttc), 0) FROM Factures WHERE statut = 'Impayée'").fetchone()[0]
    nb_clients = conn.execute("SELECT COUNT(*) FROM Clients").fetchone()[0]
    nb_articles = conn.execute("SELECT COUNT(*) FROM Article").fetchone()[0]
    total_achats = conn.execute("SELECT COALESCE(SUM(la.qte * la.prix_achat), 0) FROM Lignes_Achat la").fetchone()[0]
    total_charges = conn.execute("SELECT COALESCE(SUM(amount), 0) FROM Charges").fetchone()[0]
    profit = ca_total - total_achats - total_charges
    recent_sales = conn.execute("SELECT f.*, c.raison_sociale FROM Factures f LEFT JOIN Clients c ON f.id_client = c.id ORDER BY f.id DESC LIMIT 5").fetchall()
    stock_alerts = conn.execute("SELECT * FROM Article WHERE stock <= seuil_alerte").fetchall()
    top_clients = conn.execute("SELECT c.raison_sociale, SUM(f.total_ttc) as total FROM Factures f JOIN Clients c ON f.id_client = c.id GROUP BY f.id_client ORDER BY total DESC LIMIT 3").fetchall()
    conn.close()
    return {'ca_total': ca_total, 'unpaid': unpaid, 'nb_clients': nb_clients, 'nb_articles': nb_articles, 
            'total_achats': total_achats, 'total_charges': total_charges, 'profit': profit, 
            'recent_sales': recent_sales, 'stock_alerts': stock_alerts, 'top_clients': top_clients}

def get_caisse_stats():
    conn = connect()
    today = date.today().isoformat()
    last = conn.execute("SELECT counted FROM Caisse ORDER BY day DESC LIMIT 1").fetchone()
    fond = last[0] if last else 0.0
    cash_in = conn.execute("SELECT COALESCE(SUM(total_ttc), 0) FROM Factures WHERE date_facture = ? AND statut = 'Payée'", (today,)).fetchone()[0]
    cash_out = conn.execute("SELECT COALESCE(SUM(amount), 0) FROM Charges WHERE date = ?", (today,)).fetchone()[0]
    expected = fond + cash_in - cash_out
    today_caisse = conn.execute("SELECT counted FROM Caisse WHERE day = ?", (today,)).fetchone()
    counted = today_caisse[0] if today_caisse else None
    ecart = (counted - expected) if counted is not None else None
    conn.close()
    return fond, cash_in, cash_out, expected, counted, ecart

def save_caisse(day, expected, counted, note, session_id):
    conn = connect()
    if conn.execute("SELECT id FROM Caisse WHERE day = ?", (day,)).fetchone():
        conn.execute("UPDATE Caisse SET expected=?, counted=?, note=?, session_id=? WHERE day=?", (expected, counted, note, session_id, day))
    else:
        conn.execute("INSERT INTO Caisse (day, expected, counted, note, session_id) VALUES (?, ?, ?, ?, ?)", (day, expected, counted, note, session_id))
    conn.commit(); conn.close()

def delete_client(cid): conn = connect(); conn.execute("DELETE FROM Clients WHERE id = ?", (cid,)); conn.commit(); conn.close()
def delete_supplier(sid): conn = connect(); conn.execute("DELETE FROM Fournisseur WHERE id = ?", (sid,)); conn.commit(); conn.close()
def delete_article(aid): conn = connect(); conn.execute("DELETE FROM Article WHERE id = ?", (aid,)); conn.commit(); conn.close()
def delete_famille(fid): conn = connect(); conn.execute("DELETE FROM Familles WHERE id = ?", (fid,)); conn.commit(); conn.close()
# --- UPDATE FUNCTIONS (For Edit) ---
def get_client(cid):
    conn = connect(); r = conn.execute("SELECT * FROM Clients WHERE id = ?", (cid,)).fetchone(); conn.close(); return r
def update_client(cid, data):
    conn = connect(); conn.execute("UPDATE Clients SET raison_sociale=?, adresse=?, ville=?, code_postal=?, telephone=?, email=?, ice=? WHERE id=?", (data['raison_sociale'], data['adresse'], data['ville'], data['code_postal'], data['telephone'], data['email'], data['ice'], cid)); conn.commit(); conn.close()

def get_supplier(sid):
    conn = connect(); r = conn.execute("SELECT * FROM Fournisseur WHERE id = ?", (sid,)).fetchone(); conn.close(); return r
def update_supplier(sid, data):
    conn = connect(); conn.execute("UPDATE Fournisseur SET raison_sociale=?, adresse=?, ville=?, code_postal=?, telephone=?, email=?, ice=? WHERE id=?", (data['raison_sociale'], data['adresse'], data['ville'], data['code_postal'], data['telephone'], data['email'], data['ice'], sid)); conn.commit(); conn.close()

def get_article(aid):
    conn = connect(); r = conn.execute("SELECT * FROM Article WHERE id = ?", (aid,)).fetchone(); conn.close(); return r
def update_article(aid, data):
    conn = connect(); conn.execute("UPDATE Article SET reference=?, designation=?, id_famille=?, prix_achat=?, prix_vente=?, tva=?, stock=?, unite=?, seuil_alerte=?, actif=? WHERE id=?", (data['reference'], data['designation'], data['id_famille'], data['prix_achat'], data['prix_vente'], data['tva'], data['stock'], data['unite'], data['seuil_alerte'], data['actif'], aid)); conn.commit(); conn.close()

def get_famille(fid):
    conn = connect(); r = conn.execute("SELECT * FROM Familles WHERE id = ?", (fid,)).fetchone(); conn.close(); return r
def update_famille(fid, data):
    conn = connect(); conn.execute("UPDATE Familles SET libelle=?, description=? WHERE id=?", (data['libelle'], data['description'], fid)); conn.commit(); conn.close()