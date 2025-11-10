# ⚙️ Inventory Management System

## 🧠 Overview
This repository documents the **development process** of an Inventory Management System, a project combining **Oracle APEX data architecture** and a **Python-based RESTful API client**. The system was designed to demonstrate how real-time booking and return workflows can be automated using APIs, database relationships, and computer vision (QR code scanning).

---

## 🧩 System Design

### 🗄️ Oracle APEX Data Architecture
The backend was designed in **Oracle APEX**, modeling relationships between **employees**, **equipment inventory**, and **bookings**.

#### 📊 ERD Diagram

<img width="791" height="503" alt="ERD" src="https://github.com/user-attachments/assets/89f53b91-7eb3-4ebe-9e74-7b82bca79707" />

**Key Tables**
| Table | Description |
|--------|-------------|
| `INVENTORY` | Stores all equipment details and quantities |
| `EMPLOYEES` | Contains employee profiles for login & validation |
| `BOOKINGS` | Records each booking transaction, return dates, and approval info |

Each booking links:
- `ITEM_ID` → `INVENTORY.ITEM_ID`
- `EMPLOYEE_ID` → `EMPLOYEES.EMP_ID`

This relational setup ensures accurate tracking of who booked what, and when.

---

## 🧠 Development Process

### 1️⃣ Data Architecture (Oracle APEX)
The first step was to design the database schema:
- Defined relationships using **foreign keys** (`ITEM_ID`, `EMPLOYEE_ID`)
- Created **RESTful APIs** in Oracle APEX for data retrieval and updates
- Tested endpoints using Postman
- Designed and developed the Oracle Apex application (Administration side functionalities)

### 2️⃣ Python Integration
The **Python script** interacts with the Oracle APEX APIs to:
- Fetch employee and booking data
- Authenticate users by name and ID
- Update booking records when equipment is returned
- Scan QR codes using OpenCV for secure verification

### 3️⃣ API Workflow
All API URLs are stored securely in environment variables (`.env`):


## 🧪 Technologies Used
- Layer	Technology
- Database	Oracle APEX
- Admin Dashboard   Oracle Apex Application Builder
- API Framework	Oracle RESTful Web Services
- Scripting	Python (Requests, OpenCV, dotenv, Pillow)
- Design Tools	Draw.io / Oracle ERD
- Authentication	QR Code Verification
