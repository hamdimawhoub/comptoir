from flask import Flask, render_template, request, redirect, url_for, session, flash
import models
from datetime import date

import os
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'change-me-in-production')

SESSIONS = {
    "session1": {"name": "Session 1", "password": "Session1231"},
    "session2": {"name": "Session 2", "password": "Session1232"},
    "session3": {"name": "Session 3", "password": "Session1233"},
}

@app.route('/', methods=['GET', 'POST'])
def login():
    session.clear()
    error = None
    if request.method == 'POST':
        sid = request.form.get('session_id')
        pwd = request.form.get('password')
        if sid in SESSIONS and SESSIONS[sid]['password'] == pwd:
            session['session_id'] = sid
            session['session_name'] = SESSIONS[sid]['name']
            return redirect(url_for('dashboard'))
        else: error = "Mot de passe incorrect."
    return render_template('login.html', sessions=SESSIONS, error=error)

@app.route('/logout')
def logout(): session.clear(); return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'session_id' not in session: return redirect(url_for('login'))
    data = models.get_full_dashboard_data()
    return render_template('dashboard.html', **data)

# --- CLIENTS ---
@app.route('/clients')
def clients():
    if 'session_id' not in session: return redirect(url_for('login'))
    return render_template('clients.html', clients=models.get_all_clients())

@app.route('/clients/add', methods=['POST'])
def add_client():
    data = request.form.to_dict()
    data['session_id'] = session['session_id']
    models.add_client(data)
    flash("Client ajouté.", "success")
    return redirect(url_for('clients'))

@app.route('/clients/delete/<int:cid>')
def delete_client(cid):
    models.delete_client(cid)
    flash("Client supprimé.", "success")
    return redirect(url_for('clients'))

# --- FOURNISSEURS ---
@app.route('/suppliers')
def suppliers():
    if 'session_id' not in session: return redirect(url_for('login'))
    return render_template('suppliers.html', suppliers=models.get_all_suppliers())

@app.route('/suppliers/add', methods=['POST'])
def add_supplier():
    data = request.form.to_dict()
    data['session_id'] = session['session_id']
    models.add_supplier(data)
    flash("Fournisseur ajouté.", "success")
    return redirect(url_for('suppliers'))

@app.route('/suppliers/delete/<int:sid>')
def delete_supplier(sid):
    models.delete_supplier(sid)
    flash("Fournisseur supprimé.", "success")
    return redirect(url_for('suppliers'))

# --- ARTICLES ---
@app.route('/articles')
def articles():
    if 'session_id' not in session: return redirect(url_for('login'))
    return render_template('articles.html', articles=models.get_all_articles(), familles=models.get_all_familles())

@app.route('/articles/add', methods=['POST'])
def add_article():
    data = request.form.to_dict()
    data['session_id'] = session['session_id']
    models.add_article(data)
    flash("Article ajouté.", "success")
    return redirect(url_for('articles'))

@app.route('/articles/delete/<int:aid>')
def delete_article(aid):
    models.delete_article(aid)
    flash("Article supprimé.", "success")
    return redirect(url_for('articles'))

# --- FAMILLES ---
@app.route('/familles')
def familles():
    if 'session_id' not in session: return redirect(url_for('login'))
    return render_template('familles.html', familles=models.get_all_familles())

@app.route('/familles/add', methods=['POST'])
def add_famille():
    data = request.form.to_dict()
    data['session_id'] = session['session_id']
    models.add_famille(data)
    flash("Famille ajoutée.", "success")
    return redirect(url_for('familles'))

@app.route('/familles/delete/<int:fid>')
def delete_famille(fid):
    models.delete_famille(fid)
    flash("Famille supprimée.", "success")
    return redirect(url_for('familles'))

# --- SALES & HISTORY ---
@app.route('/sales', methods=['GET', 'POST'])
def sales():
    if 'session_id' not in session: return redirect(url_for('login'))
    if request.method == 'POST':
        id_client = request.form.get('id_client')
        article_id = int(request.form.get('article_id'))
        qty = int(request.form.get('qty'))
        price = float(request.form.get('price'))
        
        article = models.connect().execute("SELECT stock FROM Article WHERE id=?", (article_id,)).fetchone()
        if article['stock'] < qty:
            flash("Stock insuffisant.", "error")
            return redirect(url_for('sales'))

        lines = [{'id_article': article_id, 'qte': qty, 'prix': price}]
        models.add_sale(id_client, lines, session['session_id'])
        flash("Vente enregistrée.", "success")
        return redirect(url_for('history'))
    return render_template('sales.html', clients=models.get_all_clients(), articles=models.get_all_articles())

@app.route('/history')
def history():
    if 'session_id' not in session: return redirect(url_for('login'))
    return render_template('history.html', sales=models.get_all_sales())

# --- FACTURES ---
@app.route('/factures')
def factures_list():
    if 'session_id' not in session: return redirect(url_for('login'))
    return render_template('factures.html', factures=models.get_all_sales())

# --- COMMANDES ---
@app.route('/commandes', methods=['GET', 'POST'])
def commandes():
    if 'session_id' not in session: return redirect(url_for('login'))
    if request.method == 'POST':
        id_client = request.form.get('id_client')
        article_id = int(request.form.get('article_id'))
        qty = int(request.form.get('qty'))
        price = float(request.form.get('price'))
        remarques = request.form.get('remarques', '')
        
        lines = [{'id_article': article_id, 'qte': qty, 'prix': price}]
        models.add_commande({'id_client': id_client, 'remarques': remarques}, lines, session['session_id'])
        flash("Commande enregistrée.", "success")
        return redirect(url_for('commandes'))
    return render_template('commandes.html', commandes=models.get_all_commandes(), clients=models.get_all_clients(), articles=models.get_all_articles())

# --- REGLEMENTS ---
@app.route('/reglements', methods=['GET', 'POST'])
def reglements():
    if 'session_id' not in session: return redirect(url_for('login'))
    if request.method == 'POST':
        data = request.form.to_dict()
        data['session_id'] = session['session_id']
        models.add_reglement(data)
        flash("Règlement enregistré.", "success")
        return redirect(url_for('reglements'))
    return render_template('reglements.html', reglements=models.get_all_reglements(), factures=models.get_all_sales())

# --- ACHATS ---
@app.route('/achats', methods=['GET', 'POST'])
def achats():
    if 'session_id' not in session: return redirect(url_for('login'))
    if request.method == 'POST':
        id_fournisseur = request.form.get('id_fournisseur')
        article_id = int(request.form.get('article_id'))
        qty = int(request.form.get('qty'))
        prix_achat = float(request.form.get('prix_achat'))
        reference = request.form.get('reference', '')
        remarques = request.form.get('remarques', '')
        
        lines = [{'id_article': article_id, 'qte': qty, 'prix_achat': prix_achat}]
        models.add_achat({'id_fournisseur': id_fournisseur, 'reference': reference, 'remarques': remarques}, lines, session['session_id'])
        flash("Achat enregistré.", "success")
        return redirect(url_for('achats'))
    return render_template('achats.html', achats=models.get_all_achats(), fournisseurs=models.get_all_suppliers(), articles=models.get_all_articles())

# --- CHARGES ---
@app.route('/charges', methods=['GET', 'POST'])
def charges():
    if 'session_id' not in session: return redirect(url_for('login'))
    if request.method == 'POST':
        cat = request.form.get('category')
        amt = float(request.form.get('amount'))
        note = request.form.get('note', '')
        models.add_charge(cat, amt, note, session['session_id'])
        flash("Charge ajoutée.", "success")
        return redirect(url_for('charges'))
    return render_template('charges.html', charges=models.get_all_charges())

# --- CAISSE ---
@app.route('/caisse', methods=['GET', 'POST'])
def caisse():
    if 'session_id' not in session: return redirect(url_for('login'))
    if request.method == 'POST':
        counted = float(request.form.get('counted', 0))
        note = request.form.get('note', '')
        _, _, _, expected, _, _ = models.get_caisse_stats()
        models.save_caisse(date.today().isoformat(), expected, counted, note, session['session_id'])
        flash("Caisse enregistrée.", "success")
        return redirect(url_for('caisse'))
    fond, cash_in, cash_out, expected, counted, ecart = models.get_caisse_stats()
    return render_template('caisse.html', fond=fond, cash_in=cash_in, cash_out=cash_out, expected=expected, counted=counted, ecart=ecart)

# --- DOCUMENTS (BL & AVOIRS) ---
@app.route('/generate/<int:facture_id>/<string:doc_type>')
def generate(facture_id, doc_type):
    if 'session_id' not in session: return redirect(url_for('login'))
    if doc_type == 'bl':
        models.create_bl(facture_id, session['session_id'])
        flash("BL généré.", "success")
        return redirect(url_for('bl_list'))
    elif doc_type == 'avoir':
        models.create_avoir(facture_id, session['session_id'])
        flash("Avoir généré, stock retourné.", "success")
        return redirect(url_for('avoir_list'))
    return redirect(url_for('history'))

@app.route('/bl')
def bl_list():
    if 'session_id' not in session: return redirect(url_for('login'))
    return render_template('bl.html', docs=models.get_all_bl())

@app.route('/avoirs')
def avoir_list():
    if 'session_id' not in session: return redirect(url_for('login'))
    return render_template('avoirs.html', docs=models.get_all_avoirs())

@app.route('/print/<string:doc_type>/<int:facture_id>')
def print_doc(doc_type, facture_id):
    if 'session_id' not in session: return redirect(url_for('login'))
    facture, lignes = models.get_sale_details(facture_id)
    return render_template('print.html', facture=facture, lignes=lignes, doc_type=doc_type.upper())

# --- REPORTS ---
@app.route('/reports')
def reports():
    if 'session_id' not in session: return redirect(url_for('login'))
    conn = models.connect()
    clients = conn.execute("SELECT id, raison_sociale, ville FROM Clients").fetchall()
    ca_clients = conn.execute("SELECT c.raison_sociale, SUM(f.total_ttc) as total FROM Factures f JOIN Clients c ON f.id_client = c.id GROUP BY f.id_client ORDER BY total DESC").fetchall()
    ventes_articles = conn.execute("SELECT a.designation, SUM(lf.qte) as total_qte FROM Lignes_Facture lf JOIN Article a ON lf.id_article = a.id GROUP BY lf.id_article ORDER BY total_qte DESC").fetchall()
    stocks = conn.execute("SELECT reference, designation, stock, seuil_alerte FROM Article ORDER BY stock ASC").fetchall()
    achats_fournisseurs = conn.execute("SELECT f.raison_sociale, SUM(la.qte * la.prix_achat) as total FROM Achats a JOIN Fournisseur f ON a.id_fournisseur = f.id LEFT JOIN Lignes_Achat la ON a.id = la.id_achat GROUP BY a.id_fournisseur ORDER BY total DESC").fetchall()
    reglements = conn.execute("SELECT r.date_reglement, r.montant, r.mode, f.n_facture FROM Reglements r JOIN Factures f ON r.id_facture = f.id ORDER BY r.date_reglement DESC").fetchall()
    ventes_mois = conn.execute("SELECT date_facture, n_facture, total_ttc, session_id FROM Factures WHERE strftime('%Y-%m', date_facture) = strftime('%Y-%m', 'now') ORDER BY date_facture DESC").fetchall()
    conn.close()
    return render_template('reports.html', clients=clients, ca_clients=ca_clients, ventes_articles=ventes_articles, stocks=stocks, achats_fournisseurs=achats_fournisseurs, reglements=reglements, ventes_mois=ventes_mois)
# --- CLIENTS EDIT ---
@app.route('/clients/edit/<int:cid>', methods=['GET', 'POST'])
def edit_client(cid):
    if 'session_id' not in session: return redirect(url_for('login'))
    if request.method == 'POST':
        models.update_client(cid, request.form)
        flash("Client modifié.", "success")
        return redirect(url_for('clients'))
    return render_template('client_form.html', client=models.get_client(cid))

# --- SUPPLIERS EDIT ---
@app.route('/suppliers/edit/<int:sid>', methods=['GET', 'POST'])
def edit_supplier(sid):
    if 'session_id' not in session: return redirect(url_for('login'))
    if request.method == 'POST':
        models.update_supplier(sid, request.form)
        flash("Fournisseur modifié.", "success")
        return redirect(url_for('suppliers'))
    return render_template('supplier_form.html', supplier=models.get_supplier(sid))

# --- ARTICLES EDIT ---
@app.route('/articles/edit/<int:aid>', methods=['GET', 'POST'])
def edit_article(aid):
    if 'session_id' not in session: return redirect(url_for('login'))
    if request.method == 'POST':
        models.update_article(aid, request.form)
        flash("Article modifié.", "success")
        return redirect(url_for('articles'))
    return render_template('article_form.html', article=models.get_article(aid), familles=models.get_all_familles())

# --- FAMILLES EDIT ---
@app.route('/familles/edit/<int:fid>', methods=['GET', 'POST'])
def edit_famille(fid):
    if 'session_id' not in session: return redirect(url_for('login'))
    if request.method == 'POST':
        models.update_famille(fid, request.form)
        flash("Famille modifiée.", "success")
        return redirect(url_for('familles'))
    return render_template('famille_form.html', famille=models.get_famille(fid))
if __name__ == '__main__':
    models.init_db()
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, host='0.0.0.0', port=port)