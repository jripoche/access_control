import frappe

# Rôles qui voient tout
STRONG_ROLES = {"System Manager", "Administrator", "Responsable metier", "CTO"}

def has_permission(doc, user=None):
    if not user:
        user = frappe.session.user

    # Récupération des rôles
    user_roles = set(r.role for r in frappe.get_all("Has Role", fields=["role"], filters={"parent": user}))

    if user_roles.intersection(STRONG_ROLES):
        return True  # pas de restriction pour les rôles forts

    # Vérifie qu'on a bien un projet parent
    if not getattr(doc, "project", None):
        return False  # sécurité : tâche sans projet = pas d'accès

    # Récupère le projet parent
    try:
        project_doc = frappe.get_doc("Project", doc.project)
    except frappe.DoesNotExistError:
        return False  # projet inexistant

    # On cherche la table enfant qui contient les utilisateurs du projet
    project_meta = frappe.get_meta("Project")
    child_dt = None
    for df in project_meta.fields:
        if df.fieldname == "users" and df.fieldtype == "Table":
            child_dt = df.options
            break

    if not child_dt:
        return False  # sécurité : pas de table child users

    # On cherche le champ Link vers User dans la child table
    user_field = "user"
    ct_meta = frappe.get_meta(child_dt)
    for f in ct_meta.fields:
        if f.fieldtype == "Link" and f.options == "User":
            user_field = f.fieldname
            break

    # Vérifie si l'utilisateur est listé dans la child table du projet
    if frappe.db.exists(child_dt, {user_field: user, "parent": project_doc.name}):
        return True

    # Vérifie si l'utilisateur est le créateur de la tâche
    if doc.owner == user:
        return True

    # Sinon : accès refusé
    return False

