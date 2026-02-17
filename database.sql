-- GovScheme Portal Database Schema
-- Drop database if exists and create fresh
DROP DATABASE IF EXISTS govscheme_portal;
CREATE DATABASE govscheme_portal;
USE govscheme_portal;

-- Users Table
CREATE TABLE Users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    phone VARCHAR(15) NOT NULL,
    dob DATE NOT NULL,
    gender ENUM('Male', 'Female', 'Other') NOT NULL,
    address TEXT NOT NULL,
    age INT NOT NULL,
    status ENUM('Active', 'Inactive') DEFAULT 'Active',
    last_notification_date DATE DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Admin Table
CREATE TABLE Admins (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    last_login TIMESTAMP DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Schemes Table
CREATE TABLE Schemes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    category VARCHAR(100) NOT NULL,
    eligibility TEXT NOT NULL,
    min_age INT DEFAULT 0,
    max_age INT DEFAULT 150,
    application_deadline DATE DEFAULT NULL,
    api_source VARCHAR(255) DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Applications Table
CREATE TABLE Applications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    scheme_id INT NOT NULL,
    status ENUM('Pending', 'Approved', 'Rejected', 'Under Review') DEFAULT 'Pending',
    applied_on TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES Users(id) ON DELETE CASCADE,
    FOREIGN KEY (scheme_id) REFERENCES Schemes(id) ON DELETE CASCADE
);

-- Create indexes for better performance
CREATE INDEX idx_user_email ON Users(email);
CREATE INDEX idx_user_age ON Users(age);
CREATE INDEX idx_user_dob ON Users(dob);
CREATE INDEX idx_scheme_category ON Schemes(category);
CREATE INDEX idx_scheme_age_range ON Schemes(min_age, max_age);
CREATE INDEX idx_application_user ON Applications(user_id);
CREATE INDEX idx_application_scheme ON Applications(scheme_id);
CREATE INDEX idx_application_status ON Applications(status);

-- Insert sample schemes data
INSERT INTO Schemes (name, description, category, eligibility, min_age, max_age, application_deadline) VALUES
('Pradhan Mantri Awas Yojana', 'Housing scheme for economically weaker sections', 'Housing', 'Indian citizen with annual income below 6 lakhs', 18, 70, '2026-12-31'),
('Ayushman Bharat', 'Health insurance scheme for poor and vulnerable families', 'Healthcare', 'Below poverty line families', 0, 150, NULL),
('Sukanya Samriddhi Yojana', 'Savings scheme for girl child', 'Education', 'Girl child below 10 years', 0, 10, NULL),
('PM-KISAN', 'Income support to farmers', 'Agriculture', 'Small and marginal farmers', 18, 150, NULL),
('National Scholarship Portal', 'Scholarship for students from economically backward sections', 'Education', 'Students with family income below 8 lakhs', 10, 35, '2026-06-30'),
('PMEGP', 'Micro enterprises development scheme', 'Employment', 'Indian citizen above 18 years', 18, 150, NULL),
('Atal Pension Yojana', 'Pension scheme for unorganized sector', 'Pension', 'Indian citizen aged 18-40', 18, 40, NULL),
('Beti Bachao Beti Padhao', 'Scheme for girl child welfare and education', 'Women Welfare', 'Girl child and women', 0, 25, NULL);
