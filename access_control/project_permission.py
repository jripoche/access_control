import frappe

STRONG_ROLES = {"System Manager", "Administrator", "Responsable metier", "CTO"}

def has_permission(doc, user=None):
    if not user:
        user = frappe.session.user

    # Rôles forts : accès total
    roles = {r.role for r in frappe.get_all("Has Role", filters={"parent": user}, fields=["role"])}
    if roles & STRONG_ROLES:
        return True

    # Créateur
    if doc.owner == user:
        return True

    # Membre du projet
    if frappe.db.exists("Project User", {"parent": doc.name, "user": user}):
        return True

    # Sinon : refus
    return False

