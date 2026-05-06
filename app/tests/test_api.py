import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db

# ── Test DB Setup ─────────────────────────────────────────────────────────────

TEST_DATABASE_URL = "sqlite:///./test_hospital.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="module", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    app.dependency_overrides[get_db] = override_get_db
    yield
    Base.metadata.drop_all(bind=engine)
    app.dependency_overrides.clear()


@pytest.fixture(scope="module")
def client():
    return TestClient(app)


# ── Helpers ───────────────────────────────────────────────────────────────────

def register_and_login(client, email, password, role="patient"):
    client.post("/api/auth/register", json={
        "full_name": "Test User",
        "email": email,
        "password": password,
        "role": role
    })
    res = client.post("/api/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200
    return res.json()["data"]["access_token"]


# ── Auth Tests ────────────────────────────────────────────────────────────────

class TestAuth:

    def test_register_success(self, client):
        res = client.post("/api/auth/register", json={
            "full_name": "Alice",
            "email": "alice@test.com",
            "password": "password123",
            "role": "patient"
        })
        assert res.status_code == 200
        assert res.json()["success"] is True

    def test_register_duplicate(self, client):
        client.post("/api/auth/register", json={
            "full_name": "Bob",
            "email": "bob@test.com",
            "password": "password123",
            "role": "patient"
        })
        res = client.post("/api/auth/register", json={
            "full_name": "Bob2",
            "email": "bob@test.com",
            "password": "password123",
            "role": "patient"
        })
        assert res.status_code == 400

    def test_login_success(self, client):
        client.post("/api/auth/register", json={
            "full_name": "Carol",
            "email": "carol@test.com",
            "password": "password123",
            "role": "patient"
        })
        res = client.post("/api/auth/login", json={
            "email": "carol@test.com",
            "password": "password123"
        })
        assert res.status_code == 200
        assert "access_token" in res.json()["data"]

    def test_login_wrong_password(self, client):
        res = client.post("/api/auth/login", json={
            "email": "carol@test.com",
            "password": "wrongpassword"
        })
        assert res.status_code == 401

    def test_register_weak_password(self, client):
        res = client.post("/api/auth/register", json={
            "full_name": "Dan",
            "email": "dan@test.com",
            "password": "123",
            "role": "patient"
        })
        assert res.status_code == 422

    def test_forgot_password(self, client):
        res = client.post("/api/auth/forgot-password", json={"email": "carol@test.com"})
        assert res.status_code == 200
        assert "reset_token" in res.json()["data"]

    def test_reset_password(self, client):
        r = client.post("/api/auth/forgot-password", json={"email": "carol@test.com"})
        token = r.json()["data"]["reset_token"]
        res = client.post("/api/auth/reset-password", json={
            "token": token,
            "new_password": "newpassword123"
        })
        assert res.status_code == 200
        assert res.json()["success"] is True


# ── Doctor Tests ──────────────────────────────────────────────────────────────

class TestDoctors:

    def test_create_profile_as_doctor(self, client):
        token = register_and_login(client, "dr.smith@test.com", "password123", "doctor")
        res = client.post("/api/doctors/profile", json={
            "specialization": "Cardiology",
            "experience_years": 5,
            "consultation_fee": 500.0,
            "available_from": "09:00",
            "available_to": "17:00"
        }, headers={"Authorization": f"Bearer {token}"})
        assert res.status_code == 200

    def test_create_profile_as_patient_fails(self, client):
        token = register_and_login(client, "patient2@test.com", "password123", "patient")
        res = client.post("/api/doctors/profile", json={
            "specialization": "Cardiology",
        }, headers={"Authorization": f"Bearer {token}"})
        assert res.status_code == 403

    def test_list_doctors(self, client):
        res = client.get("/api/doctors/")
        assert res.status_code == 200
        assert "data" in res.json()

    def test_search_doctors(self, client):
        res = client.get("/api/doctors/?search=smith")
        assert res.status_code == 200

    def test_filter_by_specialization(self, client):
        res = client.get("/api/doctors/?specialization=Cardiology")
        assert res.status_code == 200
        for doc in res.json()["data"]:
            assert "cardiology" in doc["specialization"].lower()


# ── Appointment Tests ─────────────────────────────────────────────────────────

class TestAppointments:

    def test_book_appointment(self, client):
        # Create doctor
        doc_token = register_and_login(client, "dr.jones@test.com", "password123", "doctor")
        client.post("/api/doctors/profile", json={
            "specialization": "Neurology",
            "experience_years": 3,
            "consultation_fee": 400.0,
            "available_from": "08:00",
            "available_to": "18:00"
        }, headers={"Authorization": f"Bearer {doc_token}"})

        # Get doctor list
        docs = client.get("/api/doctors/").json()["data"]
        assert len(docs) > 0
        doctor_id = docs[-1]["id"]

        # Book as patient
        pat_token = register_and_login(client, "patient3@test.com", "password123", "patient")
        res = client.post("/api/appointments/", json={
            "doctor_id": doctor_id,
            "appointment_date": "2027-06-15",
            "appointment_time": "10:00",
            "reason": "Headache"
        }, headers={"Authorization": f"Bearer {pat_token}"})
        assert res.status_code == 200

    def test_double_booking_prevented(self, client):
        docs = client.get("/api/doctors/").json()["data"]
        doctor_id = docs[-1]["id"]

        pat_token = register_and_login(client, "patient4@test.com", "password123", "patient")
        # First booking
        client.post("/api/appointments/", json={
            "doctor_id": doctor_id,
            "appointment_date": "2027-07-01",
            "appointment_time": "11:00",
            "reason": "Test"
        }, headers={"Authorization": f"Bearer {pat_token}"})
        # Duplicate booking
        res = client.post("/api/appointments/", json={
            "doctor_id": doctor_id,
            "appointment_date": "2027-07-01",
            "appointment_time": "11:00",
            "reason": "Another"
        }, headers={"Authorization": f"Bearer {pat_token}"})
        assert res.status_code == 409

    def test_list_appointments_with_filter(self, client):
        pat_token = register_and_login(client, "patient5@test.com", "password123", "patient")
        res = client.get("/api/appointments/?status=pending", headers={"Authorization": f"Bearer {pat_token}"})
        assert res.status_code == 200

    def test_past_date_rejected(self, client):
        docs = client.get("/api/doctors/").json()["data"]
        doctor_id = docs[-1]["id"]
        pat_token = register_and_login(client, "patient6@test.com", "password123", "patient")
        res = client.post("/api/appointments/", json={
            "doctor_id": doctor_id,
            "appointment_date": "2020-01-01",
            "appointment_time": "10:00",
        }, headers={"Authorization": f"Bearer {pat_token}"})
        assert res.status_code == 400


# ── Admin Tests ───────────────────────────────────────────────────────────────

class TestAdmin:

    def test_list_users_as_admin(self, client):
        admin_token = register_and_login(client, "admin@test.com", "password123", "admin")
        res = client.get("/api/admin/users", headers={"Authorization": f"Bearer {admin_token}"})
        assert res.status_code == 200

    def test_list_users_as_patient_fails(self, client):
        pat_token = register_and_login(client, "patienta@test.com", "password123", "patient")
        res = client.get("/api/admin/users", headers={"Authorization": f"Bearer {pat_token}"})
        assert res.status_code == 403

    def test_health_endpoint(self, client):
        res = client.get("/health")
        assert res.status_code == 200
        assert res.json()["success"] is True
