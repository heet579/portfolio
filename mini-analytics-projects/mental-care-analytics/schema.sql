PRAGMA foreign_keys = ON;

CREATE TABLE patients (
  patient_id TEXT PRIMARY KEY,
  age_band TEXT NOT NULL,
  region TEXT NOT NULL,
  preferred_channel TEXT NOT NULL,
  registered_date DATE NOT NULL
);

CREATE TABLE clinicians (
  clinician_id TEXT PRIMARY KEY,
  specialty TEXT NOT NULL,
  region TEXT NOT NULL,
  weekly_capacity INTEGER NOT NULL CHECK (weekly_capacity > 0)
);

CREATE TABLE referrals (
  referral_id TEXT PRIMARY KEY,
  patient_id TEXT NOT NULL REFERENCES patients(patient_id),
  referral_date DATE NOT NULL,
  urgency TEXT NOT NULL CHECK (urgency IN ('Routine','Priority','Urgent')),
  presenting_need TEXT NOT NULL,
  wait_days INTEGER NOT NULL CHECK (wait_days >= 0),
  status TEXT NOT NULL
);

CREATE TABLE sessions (
  session_id TEXT PRIMARY KEY,
  referral_id TEXT NOT NULL REFERENCES referrals(referral_id),
  clinician_id TEXT NOT NULL REFERENCES clinicians(clinician_id),
  session_date DATE NOT NULL,
  channel TEXT NOT NULL,
  attended INTEGER NOT NULL CHECK (attended IN (0,1)),
  wellbeing_score REAL CHECK (wellbeing_score BETWEEN 0 AND 27)
);

CREATE INDEX idx_referrals_patient ON referrals(patient_id);
CREATE INDEX idx_sessions_referral ON sessions(referral_id);
CREATE INDEX idx_sessions_date ON sessions(session_date);

