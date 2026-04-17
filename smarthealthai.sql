-- PostgreSQL schema for SmartHealthAI
-- Run with: psql -U postgres -d SmartHealthAI -f smarthealthai.sql

CREATE TABLE doctor (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    position VARCHAR(100),
    department VARCHAR(100),
    email VARCHAR(100),
    phone_number VARCHAR(20),
    address VARCHAR(255),
    date_of_birth DATE,
    gender VARCHAR(10),
    password VARCHAR(255) NOT NULL DEFAULT '456'
);

INSERT INTO doctor (id, name, position, department, email, phone_number, address, date_of_birth, gender, password) VALUES
(1, 'Dr. John Doe', 'Cardiologist', 'Cardiology', 'johndoe@example.com', '123-456-7890', '123 Health St, Cityville', '1980-05-15', 'Male', '456'),
(2, 'Dr. Jane Smith', 'Psychiatrist', 'Psychiatric', 'janesmith@example.com', '234-567-8901', '123 Health St, Cityville', '1975-08-22', 'Female', '456'),
(3, 'Dr. Alice Brown', 'Otolaryngologist', 'ENT', 'alicebrown@example.com', '345-678-9012', '123 Health St, Cityville', '1982-11-30', 'Female', '456'),
(4, 'Dr. Robert Wilson', 'General Practitioner', 'Primary Health Care', 'robertwilson@example.com', '456-789-0123', '123 Health St, Cityville', '1978-03-10', 'Male', '456'),
(5, 'Dr. Emily Davis', 'General Practitioner', 'Primary Health Care', 'emilydavis@example.com', '567-890-1234', '123 Health St, Cityville', '1990-07-25', 'Female', '456');

SELECT setval('doctor_id_seq', 6);

-- --------------------------------------------------------

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    bruhims VARCHAR(50) NOT NULL,
    ic VARCHAR(50) NOT NULL,
    password VARCHAR(255) NOT NULL DEFAULT '123'
);

INSERT INTO users (id, username, bruhims, ic, password) VALUES
(1, 'user_1', '143', '404', '123'),
(2, 'user_2', '541', '101', '123'),
(3, 'user_3', '486', '707', '123');

SELECT setval('users_id_seq', 4);

-- --------------------------------------------------------

CREATE TABLE appointment (
    id SERIAL PRIMARY KEY,
    doctor_id INT REFERENCES doctor(id) ON DELETE CASCADE,
    user_id INT REFERENCES users(id) ON DELETE CASCADE,
    date DATE,
    time TIME,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) DEFAULT 'Pending'
);

INSERT INTO appointment (id, doctor_id, user_id, date, time, created_at, status) VALUES
(1,  1, 1, '2025-09-20', '09:00:00', '2025-09-18 02:24:48', 'Pending'),
(2,  2, 2, '2025-09-20', '10:30:00', '2025-09-18 02:24:48', 'Approved'),
(3,  3, 3, '2025-09-21', '11:00:00', '2025-09-18 02:24:48', 'Pending'),
(4,  4, 1, '2025-09-22', '14:00:00', '2025-09-18 02:24:48', 'Pending'),
(5,  5, 2, '2025-09-22', '15:30:00', '2025-09-18 02:24:48', 'Pending'),
(6,  1, 3, '2025-09-23', '09:30:00', '2025-09-18 02:24:48', 'Pending'),
(7,  2, 1, '2025-09-23', '13:00:00', '2025-09-18 02:24:48', 'Pending'),
(8,  3, 2, '2025-09-24', '10:00:00', '2025-09-18 02:24:48', 'Pending'),
(9,  4, 3, '2025-09-24', '16:00:00', '2025-09-18 02:24:48', 'Pending'),
(10, 5, 1, '2025-09-25', '11:30:00', '2025-09-18 02:24:48', 'Pending');

SELECT setval('appointment_id_seq', 11);

-- --------------------------------------------------------

CREATE TABLE medications (
    id SERIAL PRIMARY KEY,
    medicine_name VARCHAR(100) NOT NULL,
    typical_dose VARCHAR(100) NOT NULL,
    disease_use VARCHAR(150) NOT NULL,
    times_per_day INT DEFAULT 1,
    reminder_times JSON DEFAULT '[]'
);

INSERT INTO medications (id, medicine_name, typical_dose, disease_use, times_per_day, reminder_times) VALUES
(1, 'Paracetamol',     '500 mg',   'Pain, fever',          4, '["08:00", "12:00", "18:00", "22:00"]'),
(2, 'Amoxicillin',     '250 mg',   'Bacterial infections', 3, '["08:00", "14:00", "20:00"]'),
(3, 'Vitamin B complex','1 tablet','Supplementation',      1, '["08:00"]'),
(4, 'Antacid',         '10 ml',    'Gastric issues',       3, '["08:00", "14:00", "20:00"]'),
(5, 'Ibuprofen',       '200 mg',   'Pain, inflammation',   3, '["08:00", "14:00", "20:00"]');

SELECT setval('medications_id_seq', 6);

-- --------------------------------------------------------

CREATE TABLE user_medications (
    id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(id) ON DELETE CASCADE,
    username VARCHAR(100) NOT NULL,
    medicine_name VARCHAR(100) NOT NULL,
    typical_dose VARCHAR(100) NOT NULL,
    times_per_day INT DEFAULT 1,
    reminder_times JSON DEFAULT '[]'
);

INSERT INTO user_medications (id, user_id, username, medicine_name, typical_dose, times_per_day, reminder_times) VALUES
(1, 1, 'user_1', 'Amoxicillin', '250 mg', 3, '["08:00", "14:00", "20:00"]'),
(2, 1, 'user_1', 'Diazepam',    '5 mg',   1, '["22:00"]'),
(3, 2, 'user_2', 'Paracetamol', '500 mg', 4, '["08:00", "12:00", "18:00", "22:00"]'),
(4, 3, 'user_3', 'Metformin',   '500 mg', 3, '["08:00", "14:00", "20:00"]');

SELECT setval('user_medications_id_seq', 5);
