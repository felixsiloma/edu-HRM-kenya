from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# Core In-Memory Database
if not hasattr(app, 'db_initialized'):
    app.staff_db = [
        {"id": "STAFF-001", "name": "Prof. Emmanuel Kiprop", "class": "Academic", "dept": "School of Science & Tech", "pin": "A001234567Z", "leave": 35, "salary": 285000.0, "rate": 0.0, "is_adjunct": False},
        {"id": "STAFF-002", "name": "Dr. Beatrice Ndwiga", "class": "Academic", "dept": "Department of Humanities", "pin": "A009876543X", "leave": 14, "salary": 195000.0, "rate": 0.0, "is_adjunct": False},
        {"id": "STAFF-003", "name": "Mr. Joseph Omwamba", "class": "Support", "dept": "Finance & Accounting", "pin": "A004561230Y", "leave": 21, "salary": 115000.0, "rate": 0.0, "is_adjunct": False},
        {"id": "STAFF-004", "name": "Ms. Mercy Mwende", "class": "Academic", "dept": "School of Law (Part-Time)", "pin": "A007418529M", "leave": 0, "salary": 0.0, "rate": 3500.0, "is_adjunct": True}
    ]
    app.db_initialized = True

@app.route('/')
def tab_directory():
    msg = request.args.get('msg', '')
    return render_template('index.html', active_tab='dir', dataset=app.staff_db, msg=msg)

@app.route('/onboard')
def tab_onboard():
    return render_template('index.html', active_tab='onboard')

@app.route('/leave')
def tab_leave():
    return render_template('index.html', active_tab='leave', dataset=app.staff_db)

@app.route('/payroll', methods=['GET'])
def tab_payroll():
    selected_id = request.args.get('selected_id', '')
    selected_staff = None
    calc_gross, calc_nssf, calc_levy, calc_shif, calc_paye, calc_net = 0, 0, 0, 0, 0, 0
    current_hours = 40
    
    if selected_id:
        for staff in app.staff_db:
            if staff['id'] == selected_id:
                selected_staff = staff
                break
                
    if selected_staff:
        if selected_staff['is_adjunct']:
            current_hours = int(request.args.get('hours', 40))
            calc_gross = current_hours * selected_staff['rate']
        else:
            calc_gross = selected_staff['salary']
            
        # Kenyan Statutory Metrics Math
        calc_nssf = 400.0 if calc_gross > 18000 else 0.0
        calc_levy = calc_gross * 0.015
        calc_shif = calc_gross * 0.0275 # 2.75% SHIF deduction
        
        taxable = max(0.0, calc_gross - calc_nssf)
        if taxable > 80000: calc_paye = taxable * 0.30
        elif taxable > 30000: calc_paye = taxable * 0.25
        else: calc_paye = taxable * 0.10
        
        calc_net = calc_gross - (calc_nssf + calc_levy + calc_shif + calc_paye)
        
    return render_template(
        'index.html', active_tab='payroll', dataset=app.staff_db, selected_staff=selected_staff,
        calc_gross=calc_gross, calc_nssf=calc_nssf, calc_levy=calc_levy, calc_shif=calc_shif,
        calc_paye=calc_paye, calc_net=calc_net, current_hours=current_hours
    )

@app.route('/action/onboard', methods=['POST'])
def handle_onboard():
    name = request.form.get('name')
    classification = request.form.get('class')
    dept = request.form.get('dept')
    pin = request.form.get('pin').upper()
    comp = float(request.form.get('compensation', 0))
    is_adjunct = request.form.get('is_adjunct') == 'true'
    
    new_id = f"STAFF-0{len(app.staff_db) + 1}"
    new_hire = {
        "id": new_id, "name": name, "class": classification, "dept": dept, "pin": pin,
        "leave": 21 if classification == "Support" else 30,
        "salary": 0.0 if is_adjunct else comp, "rate": comp if is_adjunct else 0.0, "is_adjunct": is_adjunct
    }
    app.staff_db.append(new_hire)
    return redirect(url_for('tab_directory', msg=f"📣 Administrative Action Success: Profile {new_id} written for {name}."))

@app.route('/action/leave', methods=['POST'])
def handle_leave():
    target_id = request.form.get('id')
    days = int(request.form.get('days', 0))
    
    for staff in app.staff_db:
        if staff['id'] == target_id:
            if staff['is_adjunct']:
                return redirect(url_for('tab_directory', msg=f"⚠️ Operational Rejection: {staff['name']} utilizes hourly profiles. Leave tracks locked."))
            if staff['leave'] < days:
                return redirect(url_for('tab_directory', msg=f"❌ Transaction Terminated: Insufficient leave balance for {staff['name']}."))
            
            staff['leave'] -= days
            return redirect(url_for('tab_directory', msg=f"✅ Balance Modified: Deducted {days} days from operational tracking for {staff['name']}."))
            
    return redirect(url_for('tab_directory'))

if __name__ == '__main__':
    app.run(debug=True, port=8501)
