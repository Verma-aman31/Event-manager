Event Manager (Django)

Setup
1) . .venv/Scripts/Activate.ps1
2) pip install -r requirements.txt
3) python manage.py migrate
4) python manage.py createsuperuser
5) python manage.py runserver

Default flows
- Admin can add/update memberships at `/memberships/...`
- Users can view reports `/reports` and transactions `/transactions`
- Chart link placeholder is shown in the base template
